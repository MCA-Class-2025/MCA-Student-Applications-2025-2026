# Fusion – API Integration Module

## Overview
The Fusion module integrates five external APIs into the **Atlas – Travel Destination Intelligence System** to enrich attraction and destination records with additional information.

## APIs Integrated
____________________________________________________________________________________________
| API                | Purpose                                                              |
|--------------------|----------------------------------------------------------------------|
| Open-Meteo         | Retrieves weather forecast information using geographic coordinates. |
| Wikipedia REST API | Fetches descriptive summaries about attractions and destinations.    |
| Wikidata           | Retrieves structured information and entity descriptions.            |
| Frankfurter API    | Provides currency exchange rates for currency conversion.            |
| Nager.Date API     | Retrieves public holiday information for supported countries.        |
|___________________________________________________________________________________________|

## How It Works

1. The module reads attraction and destination information from the project dataset.
2. It prepares the required parameters for each API.
3. API requests are sent to the respective external services.
4. Responses are processed and mapped to relevant dataset fields.
5. Valid enrichment information is saved for use by the application.
6. API activity can be recorded in the project's API log.

## Data Storage

The project maintains the following workbook sheets:

- **Attractions:** Stores attraction records and enrichment information.
- **API_Log:** Maintains API activity records.
- **API_Reference:** Contains API reference information.

## Technologies Used

- Python
- REST APIs
- Requests
- JSON
- Pandas
- Excel / CSV

## Error Handling

- Handles unsuccessful API requests and unavailable services.
- Accounts for missing or unmatched information.
- Preserves existing valid enrichment data when a request fails.
- Handles incomplete API responses.

## Important Notes

- API responses depend on external service availability.
- Weather information represents forecasts, not long-term climate data.
- Currency rates are informational and may differ from actual transaction rates.
- Not every attraction will have information available from all five APIs.

## Role in Atlas

The Fusion module enriches the existing attraction dataset with supplementary information, making it more useful for destination exploration, dashboard analytics, trip planning and the AI Copilot.