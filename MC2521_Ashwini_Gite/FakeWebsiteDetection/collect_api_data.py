
import pandas as pd
import requests
from pathlib import Path
from io import StringIO
from datetime import datetime, timezone

API_URL = "https://urlhaus.abuse.ch/downloads/csv_recent/"

project_dir = Path(__file__).resolve().parent
data_dir = project_dir / "data"
data_dir.mkdir(exist_ok=True)

output_file = data_dir / "api_dataset.csv"

try:
    response = requests.get(API_URL, timeout=30)
    response.raise_for_status()

    lines = [
        line for line in response.text.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]

    if not lines:
        raise ValueError("No CSV records returned by URLhaus.")

    df = pd.read_csv(
        StringIO("\n".join(lines)),
        header=None,
        names=[
            "api_date_added",
            "api_url",
            "api_status",
            "api_threat",
            "api_tags",
            "api_urlhaus_link",
            "api_reporter",
        ],
        on_bad_lines="warn",
    )

    df["api_url"] = df["api_url"].astype("string").str.strip()
    df = df.dropna(subset=["api_url"])
    df = df[df["api_url"] != ""]
    df = df.drop_duplicates(subset=["api_url"])

    df["api_source"] = "URLhaus"
    df["collected_at_utc"] = datetime.now(
        timezone.utc
    ).isoformat()

    df.to_csv(output_file, index=False)

    print("API dataset saved:", output_file)
    print("Rows:", len(df))
    print("Columns:", df.columns.tolist())
    print(df.head(3).to_string(index=False))

except Exception as exc:
    print("Collection failed:", exc)