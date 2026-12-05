"""Join reviewed notices to archived campus-date data and write Parts C–D evidence."""
import json
from pathlib import Path
from urllib.parse import urlsplit

import pandas as pd

if __package__ in (None, ""):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data_cleaning import DataCleaner, QUALITY_REPORT_DIR


class DataFusionEngine:
    def __init__(self):
        self.cleaner = DataCleaner()

    def fuse_datasets(self, original_csv_path="data/original_dataset.csv",
                      api_csv_path="data/api_dataset.csv", save_reports=True):
        original_raw = pd.read_csv(original_csv_path)
        api_raw = pd.read_csv(api_csv_path)
        keys = ["Campus", "Date"]
        raw_key_columns = {
            "Duplicate_Original_IDs": original_raw["Notice_ID"],
            "Duplicate_API_IDs": api_raw["API_Record_ID"],
        }
        duplicates = {name: int(series.duplicated().sum()) for name, series in raw_key_columns.items()}
        duplicates["Duplicate_API_Composite_Keys"] = int(api_raw.duplicated(keys).sum())
        if any(duplicates.values()) or original_raw["Notice_ID"].isna().any() or api_raw[keys + ["API_Record_ID"]].isna().any().any():
            raise ValueError(f"Invalid raw identifiers or API keys: {duplicates}")

        original = self.cleaner.clean_original_dataset(original_raw)
        api = self.cleaner.clean_api_dataset(api_raw)
        if not original["Notice_ID"].is_unique or not api["API_Record_ID"].is_unique or api[keys].isna().any().any():
            raise ValueError("Cleaning produced invalid or duplicate identifiers or API keys.")
        match_keys = original[["Campus", "Analysis_Date"]].dropna().rename(columns={"Analysis_Date": "Date"})
        references = match_keys.merge(api[keys], how="outer", on=keys, indicator=True).drop_duplicates(keys)
        fused = original.merge(
            api.drop(columns="Institution_Name"), how="left",
            left_on=["Campus", "Analysis_Date"], right_on=keys, validate="many_to_one", indicator=True,
        )
        allocated = fused.pop("_merge").eq("both")
        issue = pd.to_datetime(fused["Notice_Date"], errors="coerce")
        deadline = pd.to_datetime(fused["Deadline_Date"], errors="coerce")
        fused["Notice_Duration_Days"] = (deadline - issue).dt.days.where(deadline.ge(issue)).astype("Int64")
        status_counts = {
            col: {k: int(v) for k, v in fused[col].fillna("unmatched").value_counts().items()}
            for col in ("Nominatim_API_Status", "Weather_API_Status", "AQ_API_Status", "Hipo_API_Status")
        }

        conflicts = []
        for row in fused.itertuples(index=False):
            if pd.notna(row.University_Domain) and isinstance(row.Source_URL, str):
                source_host = urlsplit(row.Source_URL).hostname
                registry_domain = row.University_Domain.lower()
                if source_host and source_host != registry_domain and not source_host.endswith(f".{registry_domain}"):
                    conflicts.append((row.Notice_ID, "Source URL vs Hipo domain", source_host, registry_domain,
                                      "Retained both with their provenance. A registry domain may be an alias or stale."))
            if isinstance(row.Evidence, str) and "Deadline unresolved." in row.Evidence:
                conflicts.append((row.Notice_ID, "Source date contradiction", str(row.Notice_Date), None, row.Evidence))
        conflict_df = pd.DataFrame(conflicts, columns=["Notice_ID", "Conflict_Type", "Original_Value", "API_Value", "Resolution"])
        original_ids = set(original["Notice_ID"])
        fused_ids = set(fused["Notice_ID"])
        metrics = {
            "Join_Key": "(Campus, Analysis_Date) -> (Campus, Date)",
            "Fusion_Method": "Left Join, many-to-one",
            "Original_Records_Count": len(original),
            "API_Records_Count": len(api),
            "Fused_Records_Count": len(fused),
            "Original_Attributes_Count": len(original.columns),
            "API_Attributes_Count": len(api.columns),
            "Fused_Attributes_Count": len(fused.columns),
            "New_Attributes_Introduced": len(fused.columns) - len(original.columns),
            "Matching_Records": int(allocated.sum()),
            "Unmatched_Original_Records": int((~allocated).sum()),
            "Matching_Unique_Key_Pairs": int(references["_merge"].eq("both").sum()),
            "Unmatched_Original_Key_Pairs": int(references["_merge"].eq("left_only").sum()),
            "Unmatched_API_Key_Pairs": int(references["_merge"].eq("right_only").sum()),
            "Unmatched_Missing_Campus_Or_Date": int(original[["Campus", "Analysis_Date"]].isna().any(axis=1).sum()),
            "Repeated_Original_Complete_Keys": int(match_keys.duplicated(keys).sum()),
            **duplicates,
            "Records_Lost_During_Fusion": len(original_ids - fused_ids),
            "Records_Added_Through_API": len(fused_ids - original_ids),
            "Fused_Row_Multiplication": len(fused) - len(original),
            "Notices_With_Weather_Data": int(fused["Temperature_Max_C"].notna().sum()),
            "Notices_With_Air_Quality_Data": int(fused["Air_Quality_Index_US_AQI"].notna().sum()),
            "Conflicting_Values_Detected": len(conflict_df),
            "Missing_Values_Original_Cells": int(original.isna().sum().sum()),
            "Missing_Values_API_Cells": int(api.isna().sum().sum()),
            "Missing_Values_Fused_Cells": int(fused.isna().sum().sum()),
            "API_Status_Summary": status_counts,
        }
        comparison = []
        for label, function in [
            ("Number of Records", len),
            ("Number of Attributes", lambda df: len(df.columns)),
            ("Unique Identifiers", lambda df: df["Notice_ID" if "Notice_ID" in df else "API_Record_ID"].nunique()),
            ("Missing Values (Total Cells)", lambda df: df.isna().sum().sum()),
            ("Duplicate Records", lambda df: df.duplicated().sum()),
        ]:
            comparison.append(dict(zip(["Parameter", "Original Dataset", "API Dataset", "Fused Dataset"],
                                       [label, *[int(function(df)) for df in (original, api, fused)]])))
        comparison = pd.DataFrame(comparison)
        if save_reports:
            report = Path(QUALITY_REPORT_DIR)
            report.mkdir(parents=True, exist_ok=True)
            comparison.to_csv(report / "fusion_comparison.csv", index=False)
            conflict_df.to_csv(report / "fusion_conflicts.csv", index=False)
            (report / "fusion_validation.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
            self.cleaner.generate_quality_audit(fused, save_dir=str(report))
        return fused, metrics, comparison, conflict_df


def run_fusion():
    fused, metrics, comparison, conflicts = DataFusionEngine().fuse_datasets()
    fused.to_csv("data/fused_dataset.csv", index=False)
    print(comparison.to_string(index=False))
    return fused, metrics, comparison, conflicts


if __name__ == "__main__":
    run_fusion()
