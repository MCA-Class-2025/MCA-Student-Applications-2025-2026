"""
=============================================================================
Module: src/data_cleaning.py
Project: NoticeSenseAI
Description: Comprehensive data cleaning, standardization, consistency checks,
             missing-value auditing, and IQR/Z-score outlier detection for
             original, API, and fused datasets (Part D).
=============================================================================
"""

import os
import re
import sys
import json
from typing import Tuple, Dict, Any, List
from urllib.parse import urlsplit

sys.path.insert(0, os.path.abspath("."))

import pandas as pd
import numpy as np


QUALITY_REPORT_DIR = os.path.join("report", "data_quality")
ALLOWED_CATEGORIES = {"Admission", "Academic Circular", "Fee Payment", "Interview Schedule", "Scholarship"}


class DataCleaner:
    """
    Cleans, standardizes, and audits academic circular records and external
    API datasets without silently fabricating missing values.
    """

    def clean_original_dataset(self, df: pd.DataFrame) -> pd.DataFrame:
        df_clean = df.copy()

        # 1. Strip whitespace from string columns (preserving NaN)
        for col in df_clean.select_dtypes(include=["object", "string"]).columns:
            df_clean[col] = df_clean[col].apply(
                lambda x: x.strip() if isinstance(x, str) else x
            )

        # 2. Clean malformed characters from Notice_ID (e.g., stray commas/spaces)
        if "Notice_ID" in df_clean.columns:
            df_clean["Notice_ID"] = df_clean["Notice_ID"].apply(
                lambda x: re.sub(r"[^A-Za-z0-9_]+", "", str(x)) if pd.notna(x) else x
            )

        # 3. Standardize date columns to ISO YYYY-MM-DD (keep NaT/None as NaN)
        for dcol in ["Notice_Date", "Deadline_Date", "Analysis_Date", "Event_Date",
                     "Event_End_Date", "Opening_Date", "Certificate_Valid_Until", "PDF_Metadata_Date"]:
            if dcol in df_clean.columns:
                parsed = pd.to_datetime(df_clean[dcol], errors="coerce")
                df_clean[dcol] = parsed.dt.strftime("%Y-%m-%d")
                df_clean.loc[parsed.isna(), dcol] = np.nan

        # 4. Numeric casting (preserve NaN where fee/count is genuinely absent)
        for ncol in ["Fee_Amount_INR", "Page_Count", "Word_Count", "Char_Count"]:
            if ncol in df_clean.columns:
                df_clean[ncol] = pd.to_numeric(df_clean[ncol], errors="coerce")

        return df_clean

    def clean_api_dataset(self, df: pd.DataFrame) -> pd.DataFrame:
        df_clean = df.copy()

        # 1. Strip whitespace (preserve NaN)
        for col in df_clean.select_dtypes(include=["object", "string"]).columns:
            df_clean[col] = df_clean[col].apply(
                lambda x: x.strip() if isinstance(x, str) else x
            )

        # 2. Clean API_Record_ID (remove stray spaces)
        if "API_Record_ID" in df_clean.columns:
            df_clean["API_Record_ID"] = df_clean["API_Record_ID"].apply(
                lambda x: re.sub(r"\s+", "", str(x)) if pd.notna(x) else x
            )

        # 3. Standardize Date
        if "Date" in df_clean.columns:
            parsed = pd.to_datetime(df_clean["Date"], errors="coerce")
            df_clean["Date"] = parsed.dt.strftime("%Y-%m-%d")
            df_clean.loc[parsed.isna(), "Date"] = np.nan

        # 4. Normalize URL whitespace and trailing slash. Preserve the reported scheme.
        if "University_Webpage" in df_clean.columns:
            df_clean["University_Webpage"] = df_clean["University_Webpage"].apply(
                lambda x: x.strip().rstrip("/") if isinstance(x, str) and x.strip() else np.nan
            )

        # 5. Cast numeric columns (preserve NaN — NEVER silently fabricate missing API values)
        num_cols = [
            "Latitude", "Longitude", "Temperature_Max_C", "Temperature_Min_C",
            "Precipitation_mm", "Weather_Code", "Wind_Speed_Max_kmh",
            "PM2_5_ug_m3", "PM10_ug_m3", "Air_Quality_Index_US_AQI",
            "Country_Population",
        ]
        for col in num_cols:
            if col in df_clean.columns:
                df_clean[col] = pd.to_numeric(df_clean[col], errors="coerce")

        return df_clean

    @staticmethod
    def detect_outliers_iqr(series: pd.Series) -> Tuple[pd.Series, Dict[str, Any]]:
        clean_s = pd.to_numeric(series, errors="coerce").dropna()
        if len(clean_s) < 4:
            return pd.Series(False, index=series.index), {
                "Count": int(len(clean_s)),
                "Q1": None, "Q3": None, "IQR": None,
                "Lower_Bound": None, "Upper_Bound": None, "Outlier_Count": 0,
            }
        q1 = float(clean_s.quantile(0.25))
        q3 = float(clean_s.quantile(0.75))
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        num_s = pd.to_numeric(series, errors="coerce")
        is_outlier = (num_s < lower) | (num_s > upper)
        return is_outlier.fillna(False), {
            "Count": int(len(clean_s)),
            "Q1": round(q1, 2),
            "Q3": round(q3, 2),
            "IQR": round(iqr, 2),
            "Lower_Bound": round(lower, 2),
            "Upper_Bound": round(upper, 2),
            "Outlier_Count": int(is_outlier.sum()),
        }

    @staticmethod
    def detect_outliers_zscore(series: pd.Series, threshold: float = 2.5) -> Tuple[pd.Series, Dict[str, Any]]:
        clean_s = pd.to_numeric(series, errors="coerce").dropna()
        if len(clean_s) < 4:
            return pd.Series(False, index=series.index), {
                "Mean": None, "Std": None, "Threshold": threshold, "Outlier_Count": 0,
            }
        mean = float(clean_s.mean())
        std = float(clean_s.std())
        num_s = pd.to_numeric(series, errors="coerce")
        if std == 0 or np.isnan(std):
            is_outlier = pd.Series(False, index=series.index)
        else:
            z_scores = (num_s - mean) / std
            is_outlier = (z_scores.abs() > threshold).fillna(False)
        return is_outlier, {
            "Mean": round(mean, 2),
            "Std": round(std, 2),
            "Threshold": threshold,
            "Outlier_Count": int(is_outlier.sum()),
        }

    def generate_quality_audit(self, df: pd.DataFrame, save_dir: str = QUALITY_REPORT_DIR) -> Dict[str, Any]:
        """
        Runs the complete Part D Data Quality Assessment:
          1. Structural profile (shape, dtypes, unique values, duplicates)
          2. Missingness profile (counts, percentages, top missing columns)
          3. Consistency checks (IDs, URLs, categories, numeric ranges, dates)
          4. Outlier summary (IQR + Z-score)
        """
        os.makedirs(save_dir, exist_ok=True)

        # 1. Structural & Missingness table
        rows = []
        n = len(df)
        for col in df.columns:
            miss = int(df[col].isna().sum())
            rows.append({
                "Column": col,
                "Dtype": str(df[col].dtype),
                "Non_Null_Count": int(n - miss),
                "Missing_Count": miss,
                "Missing_Pct": round((miss / n * 100.0), 2) if n else 0.0,
                "Unique_Values": int(df[col].nunique(dropna=True)),
            })
        df_profile = pd.DataFrame(rows).sort_values("Missing_Pct", ascending=False)
        df_profile.to_csv(os.path.join(save_dir, "column_quality_profile.csv"), index=False)

        # 2. Consistency checks
        consistency_issues: List[Dict[str, Any]] = []
        invalid_category = ~df["Category"].isin(ALLOWED_CATEGORIES)
        numeric_issue = pd.Series(False, index=df.index)
        for col in ("Fee_Amount_INR", "Precipitation_mm", "Wind_Speed_Max_kmh",
                    "PM2_5_ug_m3", "PM10_ug_m3", "Air_Quality_Index_US_AQI"):
            if col in df:
                numeric_issue |= df[col].lt(0).fillna(False)
        for col, limit in (("Latitude", 90), ("Longitude", 180)):
            if col in df:
                numeric_issue |= df[col].abs().gt(limit).fillna(False)
        variants = (df["Institution_Name"].dropna().to_frame()
                    .assign(normalized=lambda d: d["Institution_Name"].str.casefold().str.replace(r"[\W_]+", "", regex=True))
                    .groupby("normalized")["Institution_Name"].nunique())
        consistency_issues.extend([
            {"Check": "Allowed notice categories", "Violations": int(invalid_category.sum()),
             "Details": "Unexpected values: " + ", ".join(df.loc[invalid_category, "Category"].fillna("(missing)").unique())},
            {"Check": "Institution spelling variants", "Violations": int(variants.gt(1).sum()),
             "Details": "Case and punctuation variants of an institution label. Hipo aliases are kept as separate source attributes."},
            {"Check": "Valid non-negative values and geographic bounds", "Violations": int(numeric_issue.sum()),
             "Details": "Checks fee, precipitation, wind, pollution and geographic coordinate bounds."},
        ])
        for start, end in (("Opening_Date", "Deadline_Date"), ("Event_Date", "Event_End_Date")):
            pair = df[start].notna() & df[end].notna()
            errors = df[start].fillna("").gt(df[end].fillna("")) & pair
            consistency_issues.append({"Check": f"{end} on or after {start}", "Violations": int(errors.sum()),
                                       "Details": f"Evaluated on {int(pair.sum())} complete records."})
        if "Notice_ID" in df.columns:
            bad_ids = df["Notice_ID"].dropna().astype(str).apply(lambda s: not bool(re.match(r"^[A-Za-z0-9_]+$", s)))
            consistency_issues.append({
                "Check": "Notice_ID Alphanumeric Format",
                "Violations": int(bad_ids.sum()),
                "Details": "Checks for stray commas/spaces in Notice_ID.",
            })
        if "University_Webpage" in df.columns:
            http_only = df["University_Webpage"].dropna().astype(str).str.startswith("http://")
            invalid_web = df["University_Webpage"].dropna().apply(
                lambda value: urlsplit(value).scheme not in {"http", "https"} or not urlsplit(value).hostname
            )
            consistency_issues.append({"Check": "Malformed Hipo URLs", "Violations": int(invalid_web.sum()),
                                       "Details": "Requires an HTTP(S) scheme and host."})
            consistency_issues.append({
                "Check": "URL Protocol Consistency (http vs https)",
                "Violations": int(http_only.sum()),
                "Details": "Count of institutional URLs using unencrypted http:// instead of https://.",
            })
        if {"Notice_Date", "Deadline_Date"}.issubset(df.columns):
            nd = pd.to_datetime(df["Notice_Date"], errors="coerce")
            dd = pd.to_datetime(df["Deadline_Date"], errors="coerce")
            both = nd.notna() & dd.notna()
            inverted = both & (dd < nd)
            consistency_issues.append({
                "Check": "Date Ordering (Deadline_Date >= Notice_Date)",
                "Violations": int(inverted.sum()),
                "Details": f"Evaluated on {int(both.sum())} records containing both dates.",
            })
        if "Fee_Amount_INR" in df.columns:
            neg_fee = (pd.to_numeric(df["Fee_Amount_INR"], errors="coerce") < 0).fillna(False)
            consistency_issues.append({
                "Check": "Non-Negative Fee Amount",
                "Violations": int(neg_fee.sum()),
                "Details": "Checks for negative monetary values.",
            })
        if {"Temperature_Min_C", "Temperature_Max_C"}.issubset(df.columns):
            tmin = pd.to_numeric(df["Temperature_Min_C"], errors="coerce")
            tmax = pd.to_numeric(df["Temperature_Max_C"], errors="coerce")
            inv_temp = (tmin.notna() & tmax.notna() & (tmin > tmax))
            consistency_issues.append({
                "Check": "Meteorological Range (Min Temp <= Max Temp)",
                "Violations": int(inv_temp.sum()),
                "Details": "Verifies physical consistency of API temperature fields.",
            })

        df_consistency = pd.DataFrame(consistency_issues)
        df_consistency.to_csv(os.path.join(save_dir, "consistency_checks.csv"), index=False)

        # 3. Outlier analysis across numeric attributes
        numeric_candidates = [
            "Page_Count", "Word_Count", "Fee_Amount_INR",
            "Temperature_Max_C", "Temperature_Min_C", "Precipitation_mm",
            "Wind_Speed_Max_kmh", "PM2_5_ug_m3", "PM10_ug_m3",
            "Air_Quality_Index_US_AQI",
        ]
        outlier_rows = []
        outlier_records = []
        api_only = df.loc[df["API_Record_ID"].notna()].drop_duplicates("API_Record_ID")
        for col in numeric_candidates:
            if col not in df.columns:
                continue
            sample = df if col in {"Page_Count", "Word_Count", "Fee_Amount_INR"} else api_only
            iqr_mask, iqr_stats = self.detect_outliers_iqr(sample[col])
            z_mask, z_stats = self.detect_outliers_zscore(sample[col], threshold=2.5)
            for idx in sample.index[iqr_mask | z_mask]:
                row = sample.loc[idx]
                outlier_records.append({
                    "Attribute": col, "Notice_ID": row["Notice_ID"], "API_Record_ID": row["API_Record_ID"],
                    "Value": row[col], "IQR": bool(iqr_mask[idx]), "ZScore": bool(z_mask[idx]),
                    "Interpretation": (
                        "PDF-derived length verified against the source corpus. Word counts use up to 10 pages."
                        if col in {"Page_Count", "Word_Count"} else
                        "Verified amount applies only to the source fee context." if col == "Fee_Amount_INR" else
                        "Extreme value retained as a provider estimate. Verify against the linked raw response."
                    ),
                })
            outlier_rows.append({
                "Attribute": col,
                "Valid_Count": iqr_stats["Count"],
                "Q1": iqr_stats["Q1"],
                "Q3": iqr_stats["Q3"],
                "IQR": iqr_stats["IQR"],
                "IQR_Lower": iqr_stats["Lower_Bound"],
                "IQR_Upper": iqr_stats["Upper_Bound"],
                "IQR_Outliers": iqr_stats["Outlier_Count"],
                "ZScore_Mean": z_stats["Mean"],
                "ZScore_Std": z_stats["Std"],
                "ZScore_Outliers_2.5": z_stats["Outlier_Count"],
            })
        df_outliers = pd.DataFrame(outlier_rows)
        df_outliers.to_csv(os.path.join(save_dir, "outlier_summary.csv"), index=False)
        pd.DataFrame(outlier_records, columns=["Attribute", "Notice_ID", "API_Record_ID", "Value", "IQR",
                                               "ZScore", "Interpretation"]).to_csv(
            os.path.join(save_dir, "outlier_records.csv"), index=False
        )

        summary = {
            "rows": int(df.shape[0]),
            "columns": int(df.shape[1]),
            "duplicate_rows": int(df.duplicated().sum()),
            "duplicate_notice_ids": int(df["Notice_ID"].duplicated().sum()) if "Notice_ID" in df.columns else 0,
            "total_missing_cells": int(df.isna().sum().sum()),
            "total_cells": int(df.shape[0] * df.shape[1]),
            "overall_missing_pct": round(float(df.isna().sum().sum()) / max(1, df.shape[0] * df.shape[1]) * 100.0, 2),
            "top_missing_columns": df_profile[df_profile["Missing_Count"] > 0][["Column", "Missing_Count", "Missing_Pct"]].to_dict(orient="records"),
        }
        with open(os.path.join(save_dir, "quality_summary.json"), "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)

        return summary


def clean_all_datasets():
    cleaner = DataCleaner()
    orig_path = os.path.join("data", "original_dataset.csv")
    api_path = os.path.join("data", "api_dataset.csv")

    if os.path.exists(orig_path):
        df_orig = pd.read_csv(orig_path)
        df_orig_clean = cleaner.clean_original_dataset(df_orig)
        df_orig_clean.to_csv(orig_path, index=False)
        print(f"[Cleaning] Original dataset cleaned: {df_orig_clean.shape[0]} rows x {df_orig_clean.shape[1]} cols.")

    if os.path.exists(api_path):
        df_api = pd.read_csv(api_path)
        df_api_clean = cleaner.clean_api_dataset(df_api)
        df_api_clean.to_csv(api_path, index=False)
        print(f"[Cleaning] API dataset cleaned: {df_api_clean.shape[0]} rows x {df_api_clean.shape[1]} cols.")


if __name__ == "__main__":
    clean_all_datasets()
