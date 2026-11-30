# TripEase Assignment – Project Results and Completion Notes

> This file is an evidence-based project report draft generated from the datasets currently in the ZIP. Sections that depend on a private API key are explicitly marked pending and must be refreshed after running the collection script.

## Part A – Original dataset and existing LLM/RAG

**Dataset:** `Top Indian Places to Visit.csv` (source file in `data/`). It contains 325 attraction records, 214 distinct raw City labels and 33 states. After case/punctuation normalization, there are 213 distinct city keys because `Dalhousie` and `dalhousie` are separate raw spellings for the same normalized key. The uploaded CSV has one extra index column; after dropping this non-analytical `Unnamed: 0` column, there are 15 meaningful attributes. They include Zone, State, City, Name, Type, Establishment Year, visit duration, Google review rating, entrance fee in INR, airport availability, weekly closure day, significance, DSLR permission, Google review count and best time to visit.

**Source note:** A matching public copy with the same filename and schema is available at [this GitHub repository](https://github.com/koushik006/Places-to-visit-in-India/blob/main/Top%20Indian%20Places%20to%20Visit.csv). This establishes a public matching copy, but does not prove that the repository is the original upstream publisher. Preserve the original source citation from the place where the dataset was downloaded, if available.

**Existing LLM:** Gemini (`gemini-2.5-flash` is the project default) is used as the response generator. The existing `rag/` package connects a LangGraph retrieve/respond flow to Gemini and a Chroma vector store. Its purpose is to answer travel-planning questions from retrieved TripEase records and support constrained itinerary actions, rather than inventing unsupported attractions or prices. The existing app also uses the `data/final_dataset.csv` normalized app schema.

**Examples of original-dataset questions:** How many attractions are listed? Which cities and states are covered? Which attraction has the highest Google review rating? What is the average entrance fee? Which attraction type appears most frequently? What is the best time to visit a selected attraction?

## Part B – API information and collection

**API:** OpenWeatherMap Current Weather API. Provider: OpenWeather. Purpose: enrich destination records with current weather conditions. API style: REST over HTTPS; request method: GET. Endpoint: `https://api.openweathermap.org/data/2.5/weather`. Required inputs: latitude (`lat`), longitude (`lon`) and API key (`appid`). This project requests `units=metric`, so temperatures are saved in Celsius and wind speed in metres per second. Authentication is supplied as the `appid` query parameter. The official response documentation describes temperature, feels-like temperature, min/max temperature, pressure, humidity, weather condition, visibility, wind, clouds, rain/snow and observation timestamp ([official documentation](https://openweathermap.org/api/current)).

**Collection workflow:** the script obtains one representative coordinate pair per city from the existing Geoapify-enriched `final_dataset.csv`, calls the current-weather endpoint once per normalized city key (up to 213 city requests for this source file), flattens the relevant JSON fields and saves the responses as `data/api_data.csv`. A resumable log is written to `reports/weather_collection_log.csv`.

**Current API data status:** 213 weather rows for 213 distinct cities have been saved in `data/api_data.csv`. This is the number actually present in the file, not a guaranteed 214-city completion.

The packaged script does not contain an API key and does not fake or pre-fill API results. After collection, include the actual record count and a redacted response screenshot in the final submission. Do not show the `appid` value in screenshots.

## Part C – Dataset fusion

**Common key:** `City`. The attraction dataset has multiple attractions per city; it has 214 distinct raw City labels but 213 normalized city keys because of one case-only variant. The weather API collector stores one current observation per normalized city. Therefore the appropriate relationship is many-to-one and the script enforces one API row per normalized city key. **Join method:** left join from the original attraction table to the weather table so all original attraction rows remain present.

| Dataset | Records | Meaningful attributes | Unique cities | Exact duplicate rows |
|---|---:|---:|---:|---:|
| Original attraction dataset | 325 | 15 | 214 | 0 |
| Existing Geoapify-enriched dataset | 325 | 21 | 214 | 0 |
| OpenWeatherMap API data | 213 | 22 | 213 | 0 |
| Weather-fused dataset | 325 | 37 | 214 | 0 |

Weather matched 325 attraction records in the latest `fused_weather_dataset.csv`. See `reports/fusion_validation.json` for matched/unmatched cities, duplicate API city keys, lost rows and added rows.

## Part D – Data quality

- The original dataset contains 293 missing cells out of 4875 meaningful cells (6.01%).
- The column with the most missing data is **Weekly Off**: 293 missing values (90.15%). `Weekly Off` is the main missingness issue (293/325 rows, 90.15%). Treat missing closure days as unknown; do not infer that the attraction is open every day.
- Exact duplicate attraction rows in the original file: 0. A repeated City is expected because each row is an attraction, not a city-level record.
- Entrance fee maximum: ₹7,500; IQR upper fence: ₹100.00; values above this fence: 37. IQR outliers should be reviewed, not automatically deleted, because high-priced attractions can be genuine.
- The `reports/` folder also contains numeric range validation, possible spelling/encoding checks, per-column missing-value percentages, IQR outlier details and conflicts between original values and existing Geoapify enrichment fields.

## Part E – Exploratory Data Analysis

Numeric descriptive statistics for the original attraction dataset:

|       |   time needed to visit in hrs |   Google review rating |   Entrance Fee in INR |   Number of google review in lakhs |
|:------|------------------------------:|-----------------------:|----------------------:|-----------------------------------:|
| count |                       325     |                325     |               325     |                            325     |
| mean  |                         1.808 |                  4.486 |               115.809 |                              0.408 |
| std   |                         0.971 |                  0.275 |               530.86  |                              0.647 |
| min   |                         0.5   |                  1.4   |                 0     |                              0.01  |
| 25%   |                         1     |                  4.4   |                 0     |                              0.059 |
| 50%   |                         1.5   |                  4.5   |                 0     |                              0.17  |
| 75%   |                         2     |                  4.6   |                40     |                              0.5   |
| max   |                         7     |                  4.9   |              7500     |                              7.4   |

Bivariate Pearson correlations:

- Entrance Fee in INR vs Google review rating: Pearson r = -0.049
- time needed to visit in hrs vs Google review rating: Pearson r = -0.196
- Number of google review in lakhs vs Google review rating: Pearson r = 0.067

The EDA script creates: entrance-fee distribution, entrance-fee boxplot, entrance fee vs rating, visit duration vs rating, numeric correlation heatmap and a Geoapify fusion-coverage chart. After weather collection it also creates temperature vs rating and a weather/attraction correlation heatmap. All plots are generated in Python (Matplotlib/Seaborn); no Power BI is used. The statistics are exported under `reports/`.

## Part F – Before vs after fusion

The existing Geoapify-enriched file adds or enriches geographic and classification attributes such as latitude, longitude, interest/category, a second rating/price source and address. It has 324/325 rows with both coordinates (99.7% where the file exists). These fields support mapping and location-aware travel planning.

The new weather-based fusion adds city-level temperature, feels-like temperature, min/max temperature, humidity, pressure, condition description, wind, cloudiness, rain/snow, visibility and observation time. These weather attributes become available only after the API collector runs. A city-level weather snapshot is shared by every attraction row in that city; it is not an observation made at the individual attraction.

## Part G – Data insights (Finding → Evidence → Interpretation)

See `reports/insights.md` for the generated evidence-backed findings. Current source-data insights include:

## 1. Dataset coverage
**Evidence:** 325 attraction records cover 214 distinct raw City labels and 33 states; normalizing case and punctuation gives 213 city keys.
**Interpretation:** The City field repeats because each row is an attraction. One case-only variant (Dalhousie/dalhousie) collapses to the same normalized key, so the API collector requests one observation for the normalized location.
## 2. City labels need normalization
**Evidence:** There are 214 exact City labels but 213 normalized City keys. The difference is caused by case-only spelling variants.
**Interpretation:** Normalize City values before an API join to avoid duplicate weather requests for the same location and accidental many-to-many joins.
## 3. Visitor ratings
**Evidence:** Mean rating 4.49/5; median 4.50; 314 of 325 rated attractions are at least 4.0.
**Interpretation:** Ratings are generally concentrated in the higher part of the 5-point scale; use rating as a popularity proxy, not as a verified measure of visitor volume.
## 4. Entrance fees are uneven
**Evidence:** Median fee ₹0; mean ₹116; maximum ₹7,500; IQR upper fence ₹100; 37 rows lie above the IQR fence.
**Interpretation:** A small number of high-fee attractions may pull the mean upward. IQR flags candidates for inspection; an expensive ticket is not automatically an error.
## 5. Free-entry attractions
**Evidence:** 183 records have an entrance fee of ₹0 among 325 non-missing fee records.
**Interpretation:** Cost-aware itinerary planning should distinguish free attractions from paid attractions instead of treating all entrance fees as positive prices.
## 6. Attractions are not evenly distributed by city
**Evidence:** Delhi has the largest number of listed attractions (16); average is 1.53 records per normalized city key.
**Interpretation:** The attraction catalogue is unevenly sampled across cities; comparisons of city totals should account for dataset coverage.
## 7. Most common attraction type
**Evidence:** Temple is the most common type (59 records; 18.2% of rows).
**Interpretation:** Recommendations based only on frequency may over-represent this attraction type; use the user's interests and ratings alongside counts.
## 8. Preferred visit-time category
**Evidence:** All is the most frequent 'Best Time to visit' label (164 records).
**Interpretation:** The time label can support rough itinerary scheduling, but it is a category from the source dataset rather than live crowd or opening-hour information.
## 9. Rating sources disagree on some attractions
**Evidence:** 51 of 206 comparable rating pairs differ by more than 0.01 in the existing Geoapify-enriched file.
**Interpretation:** Keep both source values or document a preferred source; do not silently overwrite one rating with the other.
## 10. Entrance-fee sources disagree on some attractions
**Evidence:** 31 of 206 comparable fee pairs differ by more than 0.01 in the existing Geoapify-enriched file.
**Interpretation:** Fees may differ by date, ticket category or source. Preserve provenance and verify large discrepancies before itinerary cost calculations.
## 11. Geoapify added geographic coverage
**Evidence:** 324 of 325 attraction rows have both latitude and longitude (99.7%).
**Interpretation:** Coordinates enable map display, distance calculations and weather lookup; one or more rows may remain without coordinates and should be kept visible in the quality report.
## 12. Weather API match coverage
**Evidence:** 325 of 325 attraction rows matched a city-level weather record (100.0%).
**Interpretation:** Weather can enrich attraction analysis at city level, but each city's current weather snapshot is shared across that city's listed attractions and is not attraction-specific.
## 13. Weather variation across cities
**Evidence:** Highest captured temperature was 29.0°C in Mangalore at collection time.
**Interpretation:** Weather-aware itinerary suggestions can avoid assuming that all Indian destinations have the same conditions; the observation is a time-specific snapshot, not a forecast.

Weather-specific insights are added by rerunning `assignment.insights` after weather collection.

## Part H – Enhanced RAG workflow

1. Load the original dataset and the weather-fused CSV.
2. Convert every row into a text document containing field names and values; preserve attraction name/city as source metadata.
3. Retrieve relevant rows for a user query. The assignment evaluation uses Gemini embeddings + ChromaDB when configured, with local TF-IDF fallback so retrieval can be checked without cloud access.
4. Pass retrieved rows to Gemini (`gemini-2.5-flash`) when `GEMINI_API_KEY` is set. The prompt requires answers to stay within retrieved evidence and admit when a field is absent.
5. Save responses, expected-answer reference values, retrieved source labels and measured response times to `reports/rag_evaluation_results.csv`.

The existing Streamlit app's RAG flow is in `rag/agent.py`, `rag/provider.py` and `rag/vector_store.py` (LangGraph + Gemini + ChromaDB). The assignment comparison runner uses separate `rag_original` and `rag_enhanced` indexes so the two systems can be compared.

## Part I – RAG evaluation questions

`reports/rag_test_questions.csv` defines five original-data questions and five API-dependent questions. `reports/rag_evaluation_results.csv` contains the response/evidence/expected-answer fields for both RAG systems. If weather data has not been collected, API-dependent rows are explicitly marked unavailable. Review the `correctness` field manually before submitting; the script does not automatically claim a generated answer is correct.

## Part J – Before/after comparison

`reports/rag_before_after_comparison.csv` summarises the number of tests, response time and manual-review/unavailable counts. Response times from a run with `--no-llm` measure local retrieval/evidence formatting only, not Gemini generation. Once Gemini is enabled, the script records the local time for retrieval and answer generation. A final correctness/hallucination comparison requires manual review of the generated response against the expected answer and retrieved source rows.

## Part K – Deliverables included

- Original, Geoapify-enriched and normalized app datasets in `data/`.
- OpenWeatherMap collector and resumable collection log support in `assignment/collect_weather.py`.
- Cleaning and City-key fusion in `assignment/prepare_fusion.py`.
- Data quality checks in `assignment/data_quality.py`.
- Python EDA and charts in `assignment/eda.py` and `visualizations/`.
- Evidence-based findings in `assignment/insights.py` and `reports/insights.md`.
- Comparative RAG test runner in `assignment/run_rag_evaluation.py`.
- Combined runner `run_assignment.py` and setup instructions in `README_ASSIGNMENT.md`.

## Before final submission

1. Add your own OpenWeatherMap key to `.env` and collect the API data.
2. Run `python run_assignment.py` again to refresh fusion, quality checks, EDA, insights and RAG evaluation.
3. Capture one redacted API request/response screenshot and screenshots of the generated graphs.
4. Mark each RAG response `Correct` or `Incorrect` only after reviewing the evidence, and update your conclusion in Part J.
5. Keep `.env` out of your final ZIP.
