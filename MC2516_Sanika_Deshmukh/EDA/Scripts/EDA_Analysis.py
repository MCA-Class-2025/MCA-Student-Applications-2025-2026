import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Locate project folders
PROJECT_ROOT = Path(__file__).resolve().parents[2]
EDA_FOLDER = PROJECT_ROOT / "EDA"
OUTPUT_FOLDER = EDA_FOLDER / "Visualizations"

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

DATASETS = [
    "fused_dataset.csv",
    "PlatePal_ML_Fused_Dataset.csv"
]

def analyze_dataset(filename):
    file_path = PROJECT_ROOT / filename

    if not file_path.exists():
        print(f"Dataset not found: {filename}")
        return

    df = pd.read_csv(file_path)
    dataset_name = Path(filename).stem

    print("\n" + "=" * 60)
    print("DATASET:", filename)
    print("=" * 60)

    # 1. Dataset overview
    print("\nDataset Shape:", df.shape)
    print("\nColumn Names:")
    print(df.columns.tolist())

    print("\nData Types:")
    print(df.dtypes)

    print("\nStatistical Summary:")
    print(df.describe(include="all").to_string())

    # 2. Missing values
    missing = df.isnull().sum()
    missing = missing[missing > 0]

    print("\nMissing Values:")
    print(missing if not missing.empty else "No missing values found.")

    if not missing.empty:
        plt.figure(figsize=(10, 5))
        missing.sort_values(ascending=False).plot(kind="bar")
        plt.title(f"Missing Values - {dataset_name}")
        plt.xlabel("Columns")
        plt.ylabel("Missing Count")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        plt.savefig(OUTPUT_FOLDER / f"{dataset_name}_missing_values.png")
        plt.close()

    # 3. Duplicate records
    duplicates = df.duplicated().sum()
    print("\nDuplicate Records:", duplicates)

    # 4. Numerical analysis
    numeric_df = df.select_dtypes(include="number")

    if not numeric_df.empty:
        print("\nNumerical Data Summary:")
        print(numeric_df.describe().to_string())

        # Histograms
        for column in numeric_df.columns:
            plt.figure(figsize=(7, 4))
            numeric_df[column].dropna().hist(bins=30)
            plt.title(f"Distribution of {column}")
            plt.xlabel(column)
            plt.ylabel("Frequency")
            plt.tight_layout()
            plt.savefig(
                OUTPUT_FOLDER / f"{dataset_name}_{column}_distribution.png"
            )
            plt.close()

        # Correlation heatmap
        if len(numeric_df.columns) >= 2:
            correlation = numeric_df.corr()

            plt.figure(figsize=(14, 10))
            plt.imshow(correlation, cmap="coolwarm", aspect="auto")
            plt.colorbar(label="Correlation")
            plt.xticks(
                range(len(correlation.columns)),
                correlation.columns,
                rotation=90
            )
            plt.yticks(
                range(len(correlation.columns)),
                correlation.columns
            )
            plt.title(f"Correlation Heatmap - {dataset_name}")
            plt.tight_layout()
            plt.savefig(OUTPUT_FOLDER / f"{dataset_name}_correlation.png")
            plt.close()

    # 5. Categorical analysis
    categorical_columns = df.select_dtypes(
        include=["object", "category"]
    ).columns

    for column in categorical_columns:
        counts = df[column].value_counts().head(10)

        if not counts.empty:
            print(f"\nTop Values in {column}:")
            print(counts.to_string())

            plt.figure(figsize=(9, 5))
            counts.plot(kind="bar")
            plt.title(f"Top 10 {column} Values - {dataset_name}")
            plt.xlabel(column)
            plt.ylabel("Count")
            plt.xticks(rotation=45, ha="right")
            plt.tight_layout()
            plt.savefig(
                OUTPUT_FOLDER / f"{dataset_name}_{column}_distribution.png"
            )
            plt.close()

    print("\nAnalysis completed for:", filename)


if __name__ == "__main__":
    for dataset in DATASETS:
        analyze_dataset(dataset)

    print("\nAll EDA analyses completed.")
    print("Visualizations saved in:", OUTPUT_FOLDER)
