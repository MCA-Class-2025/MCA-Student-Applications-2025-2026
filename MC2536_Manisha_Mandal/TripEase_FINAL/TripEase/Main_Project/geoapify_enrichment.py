import os
import time
import requests
import pandas as pd
from dotenv import load_dotenv


# ============================================================
# 1. LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()

GEOAPIFY_API_KEY = os.getenv("GEOAPIFY_API_KEY")

if not GEOAPIFY_API_KEY:
    raise ValueError(
        "GEOAPIFY_API_KEY not found in .env file."
    )


# ============================================================
# 2. FILE PATHS
# ============================================================

unmatched_path = "data/unmatched_places.csv"
fused_path = "data/fused_dataset.csv"

output_path = "data/fused_dataset_geoapify.csv"


# ============================================================
# 3. LOAD DATA
# ============================================================

print("\n========== LOADING DATA ==========")

unmatched_df = pd.read_csv(
    unmatched_path,
    encoding="utf-8"
)

fused_df = pd.read_csv(
    fused_path,
    encoding="utf-8"
)

print(
    "Unmatched places:",
    len(unmatched_df)
)

print(
    "Fused dataset rows:",
    len(fused_df)
)


# ============================================================
# 4. GEOAPIFY SEARCH FUNCTION
# ============================================================

def search_place(name, city, state):

    query = f"{name}, {city}, {state}, India"

    url = "https://api.geoapify.com/v1/geocode/search"

    params = {
        "text": query,
        "apiKey": GEOAPIFY_API_KEY,
        "limit": 1
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=15
        )

        if response.status_code != 200:

            print(
                f"Geoapify error for {name}: "
                f"{response.status_code}"
            )

            return None

        data = response.json()

        features = data.get(
            "features",
            []
        )

        if not features:

            print(
                f"Not found: {name}, {city}"
            )

            return None

        properties = features[0].get(
            "properties",
            {}
        )

        return {
            "lat": properties.get("lat"),
            "lon": properties.get("lon"),
            "address": properties.get("formatted")
        }

    except Exception as e:

        print(
            f"Error searching {name}: {e}"
        )

        return None


# ============================================================
# 5. ENRICH UNMATCHED PLACES
# ============================================================

print("\n========== GEOAPIFY ENRICHMENT ==========")

results = []

total = len(unmatched_df)

for count, (_, row) in enumerate(
    unmatched_df.iterrows(),
    start=1
):

    name = row["Name"]
    city = row["City"]
    state = row["State"]

    print(
        f"[{count}/{total}] "
        f"Searching: {name}, {city}, {state}"
    )

    result = search_place(
        name,
        city,
        state
    )

    if result:

        results.append({
            "State": state,
            "City": city,
            "Name": name,
            "lat": result["lat"],
            "lon": result["lon"],
            "address": result["address"]
        })

        print(
            f"   Found: "
            f"{result['lat']}, "
            f"{result['lon']}"
        )

    else:

        results.append({
            "State": state,
            "City": city,
            "Name": name,
            "lat": None,
            "lon": None,
            "address": None
        })

    # Small delay between API requests
    time.sleep(0.5)


# ============================================================
# 6. CREATE GEOAPIFY RESULTS DATAFRAME
# ============================================================

geo_df = pd.DataFrame(results)


# ============================================================
# 7. UPDATE FUSED DATASET
# ============================================================

print("\n========== UPDATING FUSED DATASET ==========")

for _, geo_row in geo_df.iterrows():

    mask = (
        (fused_df["State"] == geo_row["State"]) &
        (fused_df["City"] == geo_row["City"]) &
        (fused_df["Name"] == geo_row["Name"])
    )

    # Only fill missing values
    if mask.any():

        if pd.notna(geo_row["lat"]):

            fused_df.loc[
                mask,
                "lat"
            ] = geo_row["lat"]

        if pd.notna(geo_row["lon"]):

            fused_df.loc[
                mask,
                "lon"
            ] = geo_row["lon"]


# ============================================================
# 8. ADD ADDRESS COLUMN
# ============================================================

if "address" not in fused_df.columns:

    fused_df["address"] = None


for _, geo_row in geo_df.iterrows():

    mask = (
        (fused_df["State"] == geo_row["State"]) &
        (fused_df["City"] == geo_row["City"]) &
        (fused_df["Name"] == geo_row["Name"])
    )

    if mask.any() and pd.notna(
        geo_row["address"]
    ):

        fused_df.loc[
            mask,
            "address"
        ] = geo_row["address"]


# ============================================================
# 9. SAVE UPDATED DATASET
# ============================================================

fused_df.to_csv(
    output_path,
    index=False
)


# ============================================================
# 10. FINAL RESULTS
# ============================================================

geo_success = geo_df["lat"].notna().sum()

geo_failed = geo_df["lat"].isna().sum()

print("\n========== FINAL RESULT ==========")

print(
    "Total places sent to Geoapify:",
    total
)

print(
    "Successfully found:",
    geo_success
)

print(
    "Not found:",
    geo_failed
)

print(
    "\nUpdated dataset saved at:"
)

print(
    output_path
)

print(
    "\n========== DONE =========="
)