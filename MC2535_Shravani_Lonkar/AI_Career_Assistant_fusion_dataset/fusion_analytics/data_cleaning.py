
import pandas as pd

def clean_data(df):
    df = df.copy()

    df.drop_duplicates(inplace=True)

    numerical = df.select_dtypes(include="number").columns
    categorical = df.select_dtypes(
        include=["object", "category"]
    ).columns

    for col in numerical:
        df[col] = df[col].fillna(df[col].median())

    for col in categorical:
        if df[col].isnull().any():
            df[col] = df[col].fillna(
                df[col].mode().iloc[0]
            )

    return df.reset_index(drop=True)
