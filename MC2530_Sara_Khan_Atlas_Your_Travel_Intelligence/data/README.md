# Data – Atlas Travel Destination Intelligence System

## Overview

This folder contains the datasets and supporting data files used by the Atlas application.

## Files
____________________________________________________________________________________________________________________________
| File                            | Description                                                                             |
|---------------------------------|-----------------------------------------------------------------------------------------|
| travel_attractions_1500.csv     | Original curated attraction dataset containing approximately 1,500 records.             |
| travel_attractions_enriched.csv | Enriched attraction dataset has additional information retrieved through external APIs. |
| travel_attractions_master.xlsx  | Master Excel workbook containing Attractions, API_Log and API_Reference sheets.         |
| faiss_attractions.index         | FAISS vector index used for similarity-based retrieval in the AI Copilot.               |
| rag_documents.json              | Stores attraction text and metadata associated with the FAISS index.                    |
|___________________________________________________________________________________________________________________________|

## Data Usage

The datasets are used by:

- Dashboard and data visualizations
- Exploratory Data Analysis (EDA)
- Destination Explorer
- Plan a Trip
- API enrichment workflows
- AI Copilot and RAG retrieval

## Important Notes

- The enriched dataset contains supplementary information from external API integrations.
- The FAISS index and its metadata file should be generated from the same dataset version.
- Keep the original dataset unchanged when performing enrichment or data preparation.
- Update the FAISS index whenever the underlying attraction records used for retrieval change.