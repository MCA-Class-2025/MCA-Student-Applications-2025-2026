# Country Intelligence System

**Project Title:** Country Intelligence System

**Submitted By:** Krupali Prajapati

**Roll No.:** MC2550

**Course:** Master of Computer Applications (MCA)

**University:** SNDT Women's University

---

## 1. Project Overview

The Country Intelligence System is an LLM-based application that combines World Bank World Development Indicators (WDI) data with information collected from five external APIs.

The purpose of this project is to enhance country-level analysis by integrating economic, demographic, geographical, weather, currency, air-quality, and public-holiday information.

The application uses Streamlit for its interface and Google Gemini with Retrieval-Augmented Generation (RAG) to answer questions using the fused country dataset.

## 2. Original Dataset

The original dataset is based on the World Bank World Development Indicators (WDI).

Six indicators are used:

- Population
- GDP
- GDP per capita
- Life expectancy
- Unemployment
- Internet usage

The project retains historical observations from the available WDI release. The six-indicator complete-case analytical coverage extends through 2017.

## 3. External APIs Used

Five external APIs are integrated into the project.

| API | Information collected |
|---|---|
| REST Countries API | Country details, capital, region, currency, languages and geographical information |
| Open-Meteo API | Temperature, humidity, precipitation and weather information |
| Frankfurter API | Currency exchange-rate information |
| OpenAQ API | Air-quality measurements such as PM2.5, PM10, NO2 and O3 |
| Nager.Date API | Public holidays and holiday dates |

## 4. Important Project Datasets

The datasets used and generated in this project are available in the `data/` folder.

| Dataset | File Name | Description |
|---|---|---|
| Original Dataset | `data/original_dataset.csv` | Original World Bank World Development Indicators (WDI) dataset |
| API Dataset | `data/api_dataset.csv` | Data collected from five external APIs |
| Fused Dataset | `data/fused_dataset.csv` | Integrated dataset combining WDI data with API data |
| Final Fused Dataset | `data/fused_country_intelligence.csv` | Final country intelligence dataset used by the application |

**Direct Dataset Links:**

- [View Original Dataset](data/original_dataset.csv)
- [View API Dataset](data/api_dataset.csv)
- [View Fused Dataset](data/fused_dataset.csv)
- [View Final Fused Dataset](data/fused_country_intelligence.csv)

## 5. Project Screenshots

### 1. Application Dashboard

![Dashboard](Dashboard/dashboard.png)

### 2. Country Explorer

![Country Explorer](Dashboard/countyexplorer1.png)

![Country Explorer - View 2](Dashboard/countryexplorer2.png)

![Country Explorer - View 3](Dashboard/countryexplorer3.png)

### 3. Compare Countries

![Compare Countries](Dashboard/comparecountries.png)

![Compare Countries - View 2](Dashboard/cpmparecountries1.png)

### 4. Data and Insights

![Data and Insights](Dashboard/dataandinsights.png)

![Data and Insights - View 2](Dashboard/dataandinsights1.png)

![Data and Insights - View 3](Dashboard/dataandinsights2.png)

![Data and Insights - View 4](Dashboard/dataandinsights3.png)

### 5. Fused Dataset

![Fused Dataset](Dashboard/fused_dataset.png)

### 6. RAG Knowledge Base

![RAG Knowledge Base](Dashboard/rag_knowledge_base.png)

### 7. AI Country Assistant

![AI Country Assistant](Dashboard/AIcountryassistant.png)

## 6. Data Fusion Process

The project follows this workflow:

1. Load the original WDI dataset.
2. Collect country information from five external APIs.
3. Validate the collected API datasets.
4. Standardize country identifiers.
5. Merge the API information with the WDI data.
6. Generate the final fused country dataset.
7. Perform data-quality assessment and exploratory data analysis.
8. Use the fused dataset in the LLM-based RAG application.

The final fused dataset contains 215 country records and 46 columns.

**Final Dataset:** `data/fused_country_intelligence.csv`

## 7. Exploratory Data Analysis

Exploratory Data Analysis (EDA) is performed to understand the fused dataset and identify useful patterns.

The analysis includes:

- Distribution analysis
- Boxplot analysis
- Relationship analysis using scatter plots
- Correlation heatmap
- Fusion-related visualizations
- Missing-value analysis

## 8. LLM and RAG Implementation

The application uses Google Gemini and ChromaDB to implement Retrieval-Augmented Generation.

**Workflow:**

WDI and API Data → Fused Dataset → Data Preparation → Document Creation → Embedding Generation → ChromaDB Vector Database → Retriever → Gemini LLM → Answer

Each country record is converted into a document and stored in the ChromaDB knowledge base.

- **Embedding Model:** `gemini-embedding-001`
- **Generation Model:** `gemini-3.1-flash-lite`

The knowledge base contains 215 country records and is stored locally.

## 9. Project Structure

The project is organized into six main folders to keep the application modules structured and easy to maintain.

```text
MC2550_Krup