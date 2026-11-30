
def analyze_categories(df):
    print("\n========== CATEGORY ANALYSIS ==========")

    categorical_columns = df.select_dtypes(
        include=["object", "category"]
    ).columns

    for column in categorical_columns:
        print(f"\nAnalysis of {column}")
        print(df[column].value_counts())

    print("\n========== PLACEMENT ANALYSIS ==========")

    placement = df.groupby(
        "Placement_Status"
    )["Overall_Score"].mean()

    print(placement)

    print("\n========== SKILL ANALYSIS ==========")

    skill_analysis = df.groupby(
        "Primary_Skill"
    ).agg({
        "Overall_Score": "mean",
        "Expected_Salary_LPA": "mean",
        "Candidate_ID": "count"
    })

    skill_analysis.rename(
        columns={"Candidate_ID": "Candidate_Count"},
        inplace=True
    )

    print(skill_analysis)

    return skill_analysis
