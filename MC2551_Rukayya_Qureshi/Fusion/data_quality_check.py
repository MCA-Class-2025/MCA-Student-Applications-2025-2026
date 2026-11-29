"""Reproducible data-quality assessment for data/new_fused_dataset.csv."""
from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR=Path(__file__).resolve().parent
DATA_PATH=BASE_DIR/"data"/"new_fused_dataset.csv"
REPORT_DIR=BASE_DIR/"reports"


def main():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")
    df=pd.read_csv(DATA_PATH,low_memory=False)
    REPORT_DIR.mkdir(exist_ok=True)

    print("="*72)
    print("INGREDIENTCHECK AI – DATA QUALITY ASSESSMENT")
    print("="*72)
    print(f"Dimensions: {len(df):,} rows × {len(df.columns):,} columns")
    print("\nData types:")
    print(df.dtypes.astype(str).value_counts().to_string())
    print(f"\nDuplicate complete rows: {int(df.duplicated().sum()):,}")

    for key in ["product_key","product_name","data_source"]:
        if key in df.columns:
            print(f"Unique {key}: {df[key].nunique(dropna=True):,}")
            if key in ["product_key"]:
                print(f"Duplicate non-null {key}: {int(df[key].dropna().duplicated().sum()):,}")

    missing=pd.DataFrame({"missing_count":df.isna().sum(),"missing_percent":(df.isna().mean()*100).round(2)})
    unknown={}
    for col in df.select_dtypes(include=["object","string"]).columns:
        unknown[col]=int(df[col].astype(str).str.strip().str.lower().eq("unknown").sum())
    missing["unknown_count"]=pd.Series(unknown)
    missing=missing.sort_values(["missing_percent","missing_count"],ascending=False)
    missing.to_csv(REPORT_DIR/"missing_values_report.csv")
    print("\nColumns with most missing values:")
    print(missing.head(20).to_string())

    if "data_source" in df.columns:
        source=df["data_source"].fillna("Missing").value_counts().rename_axis("data_source").reset_index(name="records")
        source.to_csv(REPORT_DIR/"source_counts.csv",index=False)
        print("\nRecords by source:")
        print(source.to_string(index=False))

    numeric=df.select_dtypes(include=[np.number])
    outlier_rows=[]
    for col in numeric.columns:
        values=numeric[col].dropna()
        if len(values)<4:
            continue
        q1,q3=values.quantile([.25,.75])
        iqr=q3-q1
        lower=q1-1.5*iqr
        upper=q3+1.5*iqr
        count=int(((values<lower)|(values>upper)).sum())
        outlier_rows.append({"column":col,"valid_values":len(values),"q1":q1,"q3":q3,"iqr":iqr,"lower_bound":lower,"upper_bound":upper,"outlier_count":count,"outlier_percent":round(count/len(values)*100,2)})
    outliers=pd.DataFrame(outlier_rows).sort_values("outlier_count",ascending=False)
    outliers.to_csv(REPORT_DIR/"iqr_outlier_report.csv",index=False)
    print("\nIQR outlier summary (screening only; not automatic deletion):")
    print(outliers.head(20).to_string(index=False))

    # Basic plausibility checks; values are flagged for review, not silently modified.
    bounds={"energy_kcal":(0,1000),"fat_100g":(0,100),"sugars_100g":(0,100),"proteins_100g":(0,100),"price_inr":(0,None),"serving_size_g":(0,None)}
    plausibility=[]
    for col,(low,high) in bounds.items():
        if col not in df.columns: continue
        vals=pd.to_numeric(df[col],errors="coerce")
        mask=vals<low
        if high is not None: mask=mask|(vals>high)
        plausibility.append({"column":col,"values_outside_review_bounds":int(mask.sum())})
    pd.DataFrame(plausibility).to_csv(REPORT_DIR/"plausibility_checks.csv",index=False)
    print(f"\nReports saved under: {REPORT_DIR}")

if __name__=="__main__":
    main()
