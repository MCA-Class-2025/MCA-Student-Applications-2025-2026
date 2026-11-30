# TripEase – Data Insights

These findings are calculated from the CSV files bundled in this project. Weather-specific findings appear after `api_data.csv` has been collected and fused.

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
