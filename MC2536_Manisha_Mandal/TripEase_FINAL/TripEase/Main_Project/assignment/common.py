from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
PROJECT = ROOT.parent
REPORTS = PROJECT / "EDA" / "Exploratory_Analysis" / "results"
VISUALIZATIONS = PROJECT / "Dashboard"
ARTIFACTS = ROOT / "artifacts"
ORIGINAL_FILE = DATA / "Top Indian Places to Visit.csv"
GEO_FUSED_FILE = DATA / "fused_dataset_geoapify.csv"
FINAL_FILE = DATA / "final_dataset.csv"
API_FILE = DATA / "api_data.csv"
WEATHER_FUSED_FILE = DATA / "fused_weather_dataset.csv"


def ensure_dirs() -> None:
    for path in (DATA, REPORTS, VISUALIZATIONS, ARTIFACTS):
        path.mkdir(parents=True, exist_ok=True)


def read_csv_safely(path: Path) -> pd.DataFrame:
    """Read CSVs from the original project, which includes cp1252-encoded files."""
    errors: list[str] = []
    for encoding in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return pd.read_csv(path, encoding=encoding)
        except (UnicodeDecodeError, pd.errors.ParserError) as exc:
            errors.append(f"{encoding}: {exc}")
    raise RuntimeError(f"Could not read {path}. " + " | ".join(errors))


def normalize_key(value: object) -> str:
    if pd.isna(value):
        return ""
    value = str(value).strip().casefold()
    value = value.replace("&", " and ")
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def clean_frame(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out = out.loc[:, ~out.columns.astype(str).str.match(r"^Unnamed:")]
    out.columns = [str(c).strip() for c in out.columns]
    for col in out.select_dtypes(include="object").columns:
        out[col] = out[col].map(lambda x: x.strip() if isinstance(x, str) else x)
        out[col] = out[col].replace({"": pd.NA, "None": pd.NA, "nan": pd.NA})
    return out


def first_existing(columns: Iterable[str], candidates: Iterable[str]) -> str | None:
    lookup = {str(c).casefold(): str(c) for c in columns}
    for candidate in candidates:
        if candidate.casefold() in lookup:
            return lookup[candidate.casefold()]
    return None
