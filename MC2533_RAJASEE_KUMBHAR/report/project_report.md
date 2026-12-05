# NoticeSenseAI · Technical report

## 1. Introduction

NoticeSenseAI answers questions about higher-education circulars. This study integrates the existing notice corpus with archived geocoding, weather, air quality and university-registry data and evaluates whether those fields improve grounded question answering.

## 2. Original Dataset & Existing LLM

Original reviewed notice dataset: 35 PDFs and 31 attributes from SNDT Women’s University, VJTI and IIT Bombay. The source manifest preserves each PDF path and official institution URL where available. The initial SNDT admission checklist is a local departmental source.

Key fields include Notice_ID, institution, category, title, campus, issue or scheduled publication date, event dates, application opening, deadline and purpose, certificate validity, fee applicability, page count and provenance. Metadata dates are preserved as metadata and never used as issue dates. Reviewed source notes explain individual decisions.

Category counts are Admission 14, Fee Payment 14, Academic Circular 3, Interview Schedule 2, Scholarship 2. Figure 2 shows the original category and institution distributions. The original uploaded-PDF assistant extracts and chunks selectable text, embeds with MiniLM, retrieves through ChromaDB and answers document-grounded questions via Groq. It handles topics such as required documents, fees and contact details.

![Original uploaded-PDF assistant answering an admissions question.](../SCREENSHOTS/14_original_llm.png)

![Original-data EDA. Counts reflect this curated sample of local source PDFs.](../SCREENSHOTS/06_eda_original_dataset.png)

## 3. API Data Collection

All contributing clients used HTTP GET and JSON without an API key in the recorded academic collection. Nominatim received an identifying User-Agent and rate-limited requests. Archived payloads are reused by campus-date. The older REST Countries experiment produced no usable fields and is excluded from the analytical dataset.

| Provider/API | Purpose | Important fields |
| --- | --- | --- |
| Nominatim (OpenStreetMap) | Campus geocoding | Coordinates and display address, WGS84 decimal degrees |
| Open-Meteo historical weather | Weather model context | Daily max/min temperature (°C), precipitation (mm), weather code and maximum wind (km/h) |
| Open-Meteo Air Quality | Historical modeled air quality | Mean of available hourly PM2.5/PM10 (µg/m³) and US AQI values |
| Hipo Universities | University registry comparison | Published institution name, domain and first portal URL |

| Source | Complete rows | Status counts in API CSV |
| --- | --- | --- |
| Nominatim | 17 | ok 17; not_found 2 |
| Weather | 17 | ok 17; skipped_no_verified_coordinates 2 |
| AQ | 17 | ok 17; skipped_no_verified_coordinates 2 |
| Hipo | 14 | ok 14; not_found_previous_collection 5 |

The API dataset contains 19 requested campus-dates and 26 attributes. A concrete request is GET https://archive-api.open-meteo.com/v1/archive?latitude=18.5086596&longitude=73.8275846&start_date=2025-07-21&end_date=2025-07-21&timezone=auto&daily=temperature_2m_max%2Ctemperature_2m_min%2Cprecipitation_sum%2Cweather_code%2Cwind_speed_10m_max. The HTTP 200 JSON response was parsed by the daily date array, checked against the reviewed key, standardized and stored as API_SNDT_JDBIMSR_PUNE_2025-07-21, max temperature 27.2 °C and rain 30.6 mm. The full request and response are in report/api_request_response.json. Collection and cleaning code are in src/api_collection.py and src/data_cleaning.py.

![Successful public request showing its URL, status and actual JSON response.](../SCREENSHOTS/15_api_request_response.png)

## 4. Data Fusion Methodology

Common attributes are canonical Campus and reviewed Analysis_Date on the original side, matched to Campus and Date on the API side. Campus determines coordinates, while time-varying data are keyed to the exact date. Analysis_Date uses issue or scheduled publication dates where appropriate, and the first in-person event date for two specifically reviewed notices whose issue date is unknown.

The many-to-one left join preserves all original IDs, including notices without a usable date or location. Rows without valid coordinates retain their provider status and null environmental values. A structural matched key is distinct from successful environmental coverage.

| Parameter | Original Dataset | API Dataset | Fused Dataset |
| --- | --- | --- | --- |
| Number of Records | 35 | 19 | 35 |
| Number of Attributes | 31 | 26 | 56 |
| Unique Identifiers | 35 | 19 | 35 |
| Missing Values (Total Cells) | 313 | 48 | 765 |
| Duplicate Records | 0 | 0 | 0 |

## 5. Fusion Validation

| Validation check | Result |
| --- | --- |
| Matching and unmatched notices | 19 matched rows, 16 unmatched |
| Unique matched campus-dates | 19 |
| Unmatched keys | 0 complete original keys, 0 API keys |
| Raw duplicate API keys and IDs | 0 and 0 |
| Repeated complete original keys | 0 |
| Notices lost and added | 0 lost, 0 added |
| Row multiplication | 0 |
| Source conflict flags | 5 |
| Weather and AQ coverage | 17 and 17 notices respectively |

The unmatched notices have incomplete or ambiguous campus-date information. The Churchgate issuing campus was identified in the PDFs, but the geocoder returned no result for its exact lookup. Those two API rows retain registry and status evidence and no weather or AQ values. The conflict log preserves observed disagreements including Hipo/source-domain differences and the contradictory dates printed on one SNDT circular.

| Notice_ID | Conflict_Type | Original_Value | API_Value |
| --- | --- | --- | --- |
| NOT_SNDT_002 | Source URL vs Hipo domain | sndt.ac.in | sndt.edu |
| NOT_SNDT_003 | Source URL vs Hipo domain | sndt.ac.in | sndt.edu |
| NOT_SNDT_005 | Source date contradiction | 2026-02-27 |  |
| NOT_SNDT_007 | Source URL vs Hipo domain | sndt.ac.in | sndt.edu |
| NOT_SNDT_010 | Source URL vs Hipo domain | sndt.ac.in | sndt.edu |

## 6. Data Quality Assessment

The fused dataset has 35 rows, 56 columns, 0 identical rows and 0 duplicated notice IDs. There are 765 missing cells out of 1960 (39.03%). The full profile lists types, unique counts and null percentages. Unresolved source or API values remain blank. Each EDA calculation states its population.

| Column | Dtype | Unique_Values | Missing_Count | Missing_Pct |
| --- | --- | --- | --- | --- |
| Fee_Amount_INR | float64 | 1 | 34 | 97.14 |
| Fee_Context | str | 1 | 34 | 97.14 |
| Certificate_Valid_Until | str | 1 | 34 | 97.14 |
| Event_End_Date | str | 4 | 31 | 88.57 |
| Event_Date | str | 6 | 29 | 82.86 |
| Opening_Date | str | 11 | 23 | 65.71 |
| University_Domain | str | 2 | 21 | 60.0 |
| Hipo_Source | str | 2 | 21 | 60.0 |

| Check | Violations | Details |
| --- | --- | --- |
| Allowed notice categories | 0 | Unexpected values:  |
| Institution spelling variants | 0 | Case and punctuation variants of an institution label. Hipo aliases are kept as separate source attributes. |
| Valid non-negative values and geographic bounds | 0 | Checks fee, precipitation, wind, pollution and geographic coordinate bounds. |
| Deadline_Date on or after Opening_Date | 0 | Evaluated on 12 complete records. |
| Event_End_Date on or after Event_Date | 0 | Evaluated on 4 complete records. |
| Notice_ID Alphanumeric Format | 0 | Checks for stray commas/spaces in Notice_ID. |
| Malformed Hipo URLs | 0 | Requires an HTTP(S) scheme and host. |
| URL Protocol Consistency (http vs https) | 14 | Count of institutional URLs using unencrypted http:// instead of https://. |
| Date Ordering (Deadline_Date >= Notice_Date) | 0 | Evaluated on 15 records containing both dates. |
| Non-Negative Fee Amount | 0 | Checks for negative monetary values. |
| Meteorological Range (Min Temp <= Max Temp) | 0 | Verifies physical consistency of API temperature fields. |

IQR and Z-score checks were run independently for document fields and unique campus-dates. PDF length flags reflect the documented file extent. Archived provider extremes are retained as estimates and linked to their raw records. Fees with ambiguous applicability are blank; the confirmed MCA demand-draft amount has an explicit context. Negative or ambiguous notice durations are omitted.

| Attribute | Notice_ID | Value | IQR | ZScore |
| --- | --- | --- | --- | --- |
| Page_Count | NOT_SNDT_006 | 22.0 | True | True |
| Page_Count | NOT_VJTI_023 | 19.0 | True | True |
| Word_Count | NOT_IIT_025 | 3945.0 | True | True |
| Word_Count | NOT_IIT_031 | 3674.0 | True | True |
| Temperature_Min_C | NOT_IIT_030 | 29.7 | True | True |
| Precipitation_mm | NOT_IIT_035 | 50.1 | True | True |
| Wind_Speed_Max_kmh | NOT_VJTI_017 | 25.7 | True | True |
| PM2_5_ug_m3 | NOT_SNDT_002 | 36.35 | True | False |
| PM2_5_ug_m3 | NOT_VJTI_018 | 87.34 | True | True |
| PM10_ug_m3 | NOT_VJTI_018 | 88.28 | True | True |

![Fields with the highest missing percentages.](../SCREENSHOTS/13_data_quality_missingness.png)

## 7. EDA

The first two figures describe univariate distributions. The two relationship charts examine rainfall with temperature and with notice category. The Pearson matrix gives pairwise sample sizes. The dedicated fusion figure combines the original notice category with an AQI threshold. Weather and AQ outputs are gridded model estimates and are not campus instrument measurements.

| Attribute | count | mean | std | min | 25% | median | 75% | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Page_Count | 35.0 | 4.89 | 5.13 | 1.0 | 1.5 | 2.0 | 8.0 | 22.0 |
| Word_Count | 35.0 | 956.57 | 1055.19 | 56.0 | 256.0 | 313.0 | 1506.5 | 3945.0 |
| Temperature_Max_C | 17.0 | 30.73 | 2.97 | 27.2 | 28.4 | 29.7 | 33.0 | 36.0 |
| Temperature_Min_C | 17.0 | 25.03 | 1.8 | 22.2 | 24.0 | 25.0 | 25.7 | 29.7 |
| Precipitation_mm | 17.0 | 10.49 | 13.95 | 0.0 | 0.4 | 5.2 | 12.9 | 50.1 |
| Wind_Speed_Max_kmh | 17.0 | 14.44 | 3.87 | 7.8 | 12.7 | 14.1 | 16.0 | 25.7 |
| PM2_5_ug_m3 | 17.0 | 23.82 | 17.94 | 5.39 | 15.85 | 20.3 | 23.9 | 87.34 |
| PM10_ug_m3 | 17.0 | 39.49 | 19.18 | 7.7 | 28.15 | 36.52 | 46.83 | 88.28 |
| Air_Quality_Index_US_AQI | 17.0 | 77.89 | 30.61 | 34.3 | 62.5 | 67.5 | 83.1 | 174.8 |

![Distribution of maximum daily temperature and original document word counts.](../SCREENSHOTS/07_eda_univariate_distribution.png)

![Modeled US AQI by campus. Group sizes are shown.](../SCREENSHOTS/08_eda_univariate_boxplot.png)

![Rainfall and maximum temperature by unique campus-date.](../SCREENSHOTS/09_eda_bivariate_rainfall_temperature.png)

![Rainfall in millimetres by original notice category.](../SCREENSHOTS/10_eda_bivariate_rainfall_by_category.png)

![Correlation matrix with pairwise sample sizes.](../SCREENSHOTS/11_eda_multivariate_correlation_heatmap.png)

![Fusion result. Each bar gives the share of linked notices in that category with modeled US AQI above 100.](../SCREENSHOTS/12_eda_fusion_aqi_by_category.png)

## 8. Before vs After Fusion Analysis

| Question | Result |
| --- | --- |
| New attributes | 25 additional fields including provider values, status and evidence fields, and derived notice duration. |
| New usable information | Venue_Address (17/19), Latitude (17/19), Longitude (17/19), Temperature_Max_C (17/19), Temperature_Min_C (17/19), Precipitation_mm (17/19), Weather_Code (17/19), Wind_Speed_Max_kmh (17/19), PM2_5_ug_m3 (17/19), PM10_ug_m3 (17/19), Air_Quality_Index_US_AQI (17/19), University_Official_Name (14/19), University_Domain (14/19), University_Webpage (14/19) |
| New analysis | Compare source category to AQI and examine environmental context across 17 verified campus-dates. |
| New quality problems | 5 API rows lack a Hipo entry and 2 lack a verified geocode. REST Countries returned no usable values in the earlier experiment. |
| New relationships | Rain vs temperature r=-0.67, PM2.5 vs AQI r=0.97. Chart 12 supports a notice-category comparison. |
| More useful original variables | Campus selects the provider location. The date role tells readers whether the environment refers to issue or event time. Category makes coverage comparable by notice type. |

| Field | Populated requested rows |
| --- | --- |
| Venue_Address | 17 |
| Latitude | 17 |
| Longitude | 17 |
| Temperature_Max_C | 17 |
| Temperature_Min_C | 17 |
| Precipitation_mm | 17 |
| Weather_Code | 17 |
| Wind_Speed_Max_kmh | 17 |
| PM2_5_ug_m3 | 17 |
| PM10_ug_m3 | 17 |
| Air_Quality_Index_US_AQI | 17 |
| University_Official_Name | 14 |
| University_Domain | 14 |
| University_Webpage | 14 |

## 9. Insights

Finding — The join provides environmental coverage for a subset of source notices.
Evidence — 17/35 notices have both weather measures. By institution: IIT Bombay, Mumbai: 10/11, SNDT Women's University, Mumbai: 2/12, VJTI, Mumbai: 5/12.
Interpretation — Compare the matched subset with the source corpus before making broad claims about all circulars.

Finding — Wetter campus-dates tended to have lower daily maximum temperatures in this sample.
Evidence — Across 17 unique campus-dates, rainfall and maximum temperature have Pearson r=-0.67.
Interpretation — These are archived environmental conditions on selected dates; the association does not establish a causal or seasonal mechanism.

Finding — Higher modeled PM2.5 accompanies higher modeled air-quality index values in this sample.
Evidence — Across 17 unique campus-dates, daily mean PM2.5 and US AQI have Pearson r=0.97.
Interpretation — The two API metrics provide related environmental context. AQI itself incorporates pollutant-based indices.

Finding — Linking notice categories to AQI reveals uneven counts of higher-AQI days.
Evidence — Interview Schedule has 1/2 matched notices above US AQI 100. Matched counts by category: Admission 1/6, Fee Payment 1/9, Interview Schedule 1/2.
Interpretation — The figure identifies which notice groups coincide with elevated model values. Small and selected samples do not establish an institutional ranking.

Finding — The enrichment can describe a verified event day as well as source issue dates.
Evidence — Weather-linked date types: issue 14, in-person event 2, scheduled advertisement 1. The Pune test on 2025-07-21 links to 27.2 °C maximum temperature.
Interpretation — The original event venue and day make the model output interpretable. Issuing-office dates describe a different kind of context.

## 10. LLM/RAG Integration

Workflow: reviewed original/fused CSV → preparation and provenance → one text document per notice → MiniLM embedding → versioned ChromaDB collection → exact ID or date/institution and semantic retrieval → Groq response and citations. Uploaded PDFs are separately chunked. Tabular records are short enough to index whole. A content fingerprint isolates revised datasets; reopening the app with revised data uses the corresponding collection.

The enhanced record includes provider fields, units, API ID and raw archive names. The original-only index contains the same notice IDs without API fields. The shared prompt directs the LLM to use only context, cite a literal notice and API record where appropriate, and abstain when required information is missing.

![Enhanced assistant answering an API-dependent question about the verified Pune test date.](../SCREENSHOTS/16_enhanced_llm.png)

## 11. LLM Evaluation

All ten questions were asked of both systems using the same corpus, model, prompt instructions, retrieval limit and paired question order. Original-only uses the original attributes and the fused system adds provider context. The historical upload interface remains available as the independent original-app demonstration.

Model openai/gpt-oss-20b. The first query in the preserved run was recorded at 2026-12-05T14:42:51+00:00. Exact dates, page counts, numeric values with units, and complete URLs were checked by source. Correctness also requires the absence of unsupported assertions. Factual completeness measures the share of requested facts supplied. Appropriate abstentions were relevant but have zero factual completeness for absent API facts.

| Evaluation Parameter | Original-only | Enhanced fused |
| --- | --- | --- |
| Questions tested | 10 | 10 |
| Correct answers | 4 | 10 |
| Incorrect answers | 0 | 0 |
| Partial answers | 1 | 0 |
| Appropriate abstentions | 5 | 0 |
| Set 1 original correct | 4/5 | 5/5 |
| Set 2 API correct | 0/5 | 5/5 |
| Mean factual completeness | 50% | 100% |
| Relevant answers | 10 | 10 |
| Answers with unsupported claims | 1 | 0 |
| Mean response time (ms) | 1884.5 | 2956.3 |

![Reviewed outcomes for the two systems on the same ten questions.](../SCREENSHOTS/18_llm_evaluation_outcomes.png)

![Current Streamlit evaluation view.](../SCREENSHOTS/17_llm_evaluation_ui.png)

Original-only answered 0/5 API-dependent questions correctly and the fused index answered 5/5. The five original-only abstentions accurately reflected missing provider context. One original-only response gave the correct fee but invented an API ID, so it was rated partial. The evaluation demonstrates API coverage in this fixed benchmark of ten questions.

See [the full reviewed response log](llm_evaluation_results.csv).

## 12. Conclusion

The reviewed pipeline preserves all 35 originals and contributes usable historical weather context to 17 notices. The paired benchmark observed an API-dependent improvement from 0/5 to 5/5. The result applies to these questions and source records. Lookups without verified location/date are explicitly incomplete.

The local submission is organized under data, src, utils, notebooks, screenshots and report. The repository publication and historical course submission dates are separate from implementation verification.

## 13. References

Institutional source URLs and PDF paths: data/official_notice_manifest.csv and data/notice_source_review.csv.

OpenStreetMap Nominatim: https://nominatim.org/release-docs/latest/api/Search/ and https://operations.osmfoundation.org/policies/nominatim/. © OpenStreetMap contributors.

Open-Meteo historical weather: https://open-meteo.com/en/docs/historical-weather-api. Open-Meteo air quality and CAMS data sources: https://open-meteo.com/en/docs/air-quality-api.

Hipo University Domains: https://github.com/Hipo/university-domains-list-api. REST Countries legacy API status: https://github.com/restcountries/restcountries/blob/master/README.md.

Groq: https://console.groq.com/docs. ChromaDB: https://docs.trychroma.com/. LangChain: https://docs.langchain.com/.
