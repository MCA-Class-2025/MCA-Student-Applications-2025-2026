import pandas as pd
import os

DATA_FOLDER = "data"


# --------------------------------------------------
# LOAD DATASETS
# --------------------------------------------------

clothing = pd.read_csv(
    os.path.join(DATA_FOLDER, "clothing_dataset.csv")
)

color = pd.read_csv(
    os.path.join(DATA_FOLDER, "color_matching_dataset.csv")
)

weather = pd.read_csv(
    os.path.join(DATA_FOLDER, "weather_fashion_dataset.csv")
)

outfit = pd.read_csv(
    os.path.join(DATA_FOLDER, "outfit_dataset.csv")
)

footwear = pd.read_csv(
    os.path.join(DATA_FOLDER, "footwear_dataset.csv")
)

accessories = pd.read_csv(
    os.path.join(DATA_FOLDER, "accessories_dataset.csv")
)


# --------------------------------------------------
# DATA CLEANING
# --------------------------------------------------

datasets = [
    clothing,
    color,
    weather,
    outfit,
    footwear,
    accessories
]

for df in datasets:

    # Remove duplicate rows
    df.drop_duplicates(inplace=True)

    # Remove extra spaces from column names
    df.columns = df.columns.str.strip()

    # Remove extra spaces from text values
    for column in df.select_dtypes(include="object").columns:
        df[column] = df[column].astype(str).str.strip()


# --------------------------------------------------
# CREATE TEXT REPRESENTATION
# --------------------------------------------------

fused_records = []


# Clothing dataset
for _, row in clothing.iterrows():

    text = f"""
Clothing Type: {row.get('clothing_type', '')}
Color: {row.get('color', '')}
Pattern: {row.get('pattern', '')}
Material: {row.get('material', '')}
Style: {row.get('style', '')}
Season: {row.get('season', '')}
Occasion: {row.get('occasion', '')}
"""

    fused_records.append({
        "source": "clothing_dataset",
        "category": "clothing",
        "text": text.strip()
    })


# Color matching dataset
for _, row in color.iterrows():

    text = f"""
Color: {row.get('color', '')}
Matching Color: {row.get('matching_color', '')}
Matching Bottom: {row.get('matching_bottom', '')}
Matching Shoes: {row.get('matching_shoes', '')}
Matching Accessories: {row.get('matching_accessories', '')}
"""

    fused_records.append({
        "source": "color_matching_dataset",
        "category": "color_matching",
        "text": text.strip()
    })


# Weather dataset
for _, row in weather.iterrows():

    text = f"""
Season: {row.get('season', '')}
Weather: {row.get('weather', '')}
Temperature Range: {row.get('temperature_range', '')}
Suitable Fabric: {row.get('suitable_fabric', '')}
Recommended Layer: {row.get('recommended_layer', '')}
Recommended Footwear: {row.get('recommended_footwear', '')}
"""

    fused_records.append({
        "source": "weather_fashion_dataset",
        "category": "weather",
        "text": text.strip()
    })


# Outfit dataset
for _, row in outfit.iterrows():

    text = f"""
Outfit Style: {row.get('outfit_style', '')}
Top: {row.get('top', '')}
Bottom: {row.get('bottom', '')}
Shoes: {row.get('shoes', '')}
Season: {row.get('season', '')}
Occasion: {row.get('occasion', '')}
"""

    fused_records.append({
        "source": "outfit_dataset",
        "category": "outfit",
        "text": text.strip()
    })


# Footwear dataset
for _, row in footwear.iterrows():

    text = f"""
Shoe Type: {row.get('shoe_type', '')}
Color: {row.get('color', '')}
Style: {row.get('style', '')}
Suitable Outfit: {row.get('suitable_outfit', '')}
Season: {row.get('season', '')}
Occasion: {row.get('occasion', '')}
"""

    fused_records.append({
        "source": "footwear_dataset",
        "category": "footwear",
        "text": text.strip()
    })


# Accessories dataset
for _, row in accessories.iterrows():

    text = f"""
Accessory: {row.get('accessory', '')}
Color: {row.get('color', '')}
Style: {row.get('style', '')}
Suitable Outfit: {row.get('suitable_outfit', '')}
Season: {row.get('season', '')}
Occasion: {row.get('occasion', '')}
"""

    fused_records.append({
        "source": "accessories_dataset",
        "category": "accessories",
        "text": text.strip()
    })


# --------------------------------------------------
# CREATE FUSED DATASET
# --------------------------------------------------

fused_df = pd.DataFrame(fused_records)

output_path = os.path.join(
    DATA_FOLDER,
    "fused_fashion_dataset.csv"
)

fused_df.to_csv(
    output_path,
    index=False
)


# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

print("=" * 60)
print("DATASET FUSION COMPLETED")
print("=" * 60)

print()

print("Original datasets:")

print("Clothing records   :", len(clothing))
print("Color records      :", len(color))
print("Weather records    :", len(weather))
print("Outfit records     :", len(outfit))
print("Footwear records   :", len(footwear))
print("Accessories records:", len(accessories))

print()

print("Total fused records:", len(fused_df))

print()

print("Fused dataset saved at:")
print(output_path)

print()

print("Categories:")
print(fused_df["category"].value_counts())

print("=" * 60)