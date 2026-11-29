import pandas as pd

df = pd.read_csv("data/hour.csv")

df.to_excel("data/Bike_Sharing_Dataset.xlsx", index=False)

print("Excel dataset created successfully!")
print("Dataset shape:", df.shape)