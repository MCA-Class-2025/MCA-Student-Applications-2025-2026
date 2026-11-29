# AI Smart Expense Tracker | DSAA Project

**Student Name:** Bhumi Gawandi  
**Roll Number:** MC2519  
**Course:** MCA  
**Subject:** Data Science and Analytics Applications (DSAA)

## Project Overview

This submission combines an AI Smart Expense Tracker with exploratory data analysis, data fusion, and two independent analytics dashboards. The project demonstrates the application of data science, machine learning, large language models and interactive data visualization.

## Project Navigation

| Section | Description |
|---|---|
| [DashBoards](DashBoards/) | Geospatial and time-series analytics applications |
| [Dataset](Dataset/) | Original and processed datasets |
| [Documentation](Documentation/) | Phase 1 and Phase 2 assignment reports |
| [EDA](EDA/) | Exploratory data analysis, statistical results and visualizations |
| [LLM_AI_SMART_EXPENSE](LLM_AI_SMART_EXPENSE/) | AI Smart Expense Tracker application and implementation |

## 1. AI Smart Expense Tracker

The main project focuses on personal expense management and financial data analysis. Its scope includes expense tracking, receipt processing, spending analysis, data fusion and AI-assisted financial insights. The application source code is available in the LLM folder.

[View AI Smart Expense Tracker source code](LLM_AI_SMART_EXPENSE/)

## 2. Geospatial Dashboard — GeoWorld Insights

The dashboard uses the Gapminder dataset to explore population, life expectancy and GDP per capita across 142 countries from 1952 to 2007. It includes geographical filters, KPI cards, an interactive choropleth map, country rankings, donut chart, historical trends, sunburst chart, box plot, bubble scatter plot and correlation heatmap.

[View Geospatial Dashboard](DashBoards/GeoWorld_Analytics/) | [Dataset reference](https://jennybc.github.io/gapminder/)

## 3. Time-Series Dashboard — BikePulse Insights

The dashboard uses the UCI Bike Sharing dataset to analyze hourly bike rental demand during 2011–2012. It explores historical trends, rolling averages, monthly rentals, user distribution, seasonal patterns, weather relationships and peak rental hours. Visualizations include line, stacked bar, donut, heatmap, box, scatter, histogram, correlation, area and violin charts, with analytical explanations.

[View Time-Series Dashboard](DashBoards/BikePulse_Insights/) | [Original dataset](https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset)

## 4. Exploratory Data Analysis and Data Fusion

The EDA section contains available analytical scripts, summaries and results. The assignment documents describe dataset collection, preprocessing, data quality assessment, fusion, statistical analysis, insight generation and LLM integration.

[View EDA](EDA/) | [View Documentation](Documentation/)

## 5. Dataset Sources

- Personal Finance Dataset: https://www.kaggle.com/datasets/bukolafatunde/personal-finance
- Gapminder: https://jennybc.github.io/gapminder/
- Bike Sharing: https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset

Large optional datasets may be excluded from GitHub because of file size limits. Consult the application documentation for any additional dataset requirements.

## Technologies Used

Python, Pandas, NumPy, Plotly, Streamlit, machine learning, large language models, Git, GitHub and Visual Studio Code.

## Running the Analytics Dashboards

Use Python 3.11 on Windows. Open a terminal inside the selected dashboard folder, then run:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open http://localhost:8501 in your browser. Run each dashboard separately, or choose a different port for the second dashboard. The BikePulse application requires its original dataset or an internet connection for initial data collection.

## Running the LLM — AI Smart Expense Tracker

From the student submission folder, open the application directory in PowerShell:

```powershell
cd LLM_AI_SMART_EXPENSE\AI_SMART_EXPENSE_TRACKER
```

Create a Python 3.11 environment:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Locate the application's dependency files and entry points:

```powershell
Get-ChildItem -Recurse -File -Include requirements.txt,app.py,main.py,package.json | Where-Object { $_.FullName -notmatch '\\(\.venv|node_modules)\\' } | Select-Object FullName
```

Install dependencies from the actual requirements file. For example, if it is located in the application root:

```powershell
python -m pip install -r requirements.txt
```

If the Streamlit entry point is `frontend/app.py`, launch it from the application root with:

```powershell
python -m streamlit run frontend/app.py --server.port 8503
```

If the entry point is instead `app.py` in the application root, use:

```powershell
python -m streamlit run app.py --server.port 8503
```

Open http://localhost:8503 after a successful launch. If the frontend requires a separate backend service, start that service first using the application's own backend setup instructions. The exact entry point, backend startup command and configuration have not been verified against the source code; use the matching command only. Keep API keys in local environment configuration and do not commit them to GitHub.

## Conclusion

This project demonstrates the use of data science and analytics for financial management, geographical analysis and time-series analysis. The submission organizes the application, datasets, dashboards, EDA results and documentation into separate sections for convenient review.
