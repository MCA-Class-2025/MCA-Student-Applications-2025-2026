
def perform_statistics(df):
    print("\n========== DESCRIPTIVE STATISTICS ==========")
    print(df.describe().T)

    print("\n========== DATASET INFORMATION ==========")
    print("Total Records:", len(df))
    print("Total Columns:", len(df.columns))
    print("Missing Values:", df.isnull().sum().sum())
    print("Duplicate Records:", df.duplicated().sum())

    print("\n========== NUMERICAL ANALYSIS ==========")

    numerical = df.select_dtypes(include="number")

    print("Mean:\n", numerical.mean())
    print("\nMedian:\n", numerical.median())
    print("\nStandard Deviation:\n", numerical.std())

    return numerical.describe()
