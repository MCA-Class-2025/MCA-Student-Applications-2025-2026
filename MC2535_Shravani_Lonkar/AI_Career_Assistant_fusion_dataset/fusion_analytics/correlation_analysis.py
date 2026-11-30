
import matplotlib.pyplot as plt
import seaborn as sns

def perform_correlation(df):
    numerical = df.select_dtypes(include="number")

    correlation = numerical.corr()

    print("\n========== CORRELATION MATRIX ==========")
    print(correlation)

    plt.figure(figsize=(10, 7))

    sns.heatmap(
        correlation,
        annot=True,
        cmap="coolwarm",
        fmt=".2f"
    )

    plt.title("Career Dataset Correlation Heatmap")
    plt.tight_layout()
    plt.savefig("graphs/correlation_heatmap.png")
    plt.close()

    return correlation
