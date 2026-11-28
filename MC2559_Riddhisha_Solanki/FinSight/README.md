# FinSight – AI-Powered Financial Market Intelligence & Predictive Analytics

FinSight is an AI-powered financial market intelligence platform developed using Python, Machine Learning, and Streamlit. It collects financial data from multiple APIs, performs data preprocessing and feature engineering, trains machine learning models, and presents interactive market analytics through a dashboard.

## Key Features

- Multi-stock market data collection for AAPL, MSFT, NVDA, AMZN, and GOOGL.
- Financial company information and live quote snapshots.
- Economic indicators and foreign exchange data integration.
- Financial news collection and sentiment analysis.
- Data cleaning, preprocessing, and feature engineering.
- Interactive charts and financial analytics.
- Machine learning-based stock analysis and experimental predictions.
- AI-powered financial assistant using Gemini.
- Model performance comparison and report generation.

## Data Sources and APIs

1. Alpha Vantage – Historical stock market data.
2. Finnhub – Company profiles and market quotes.
3. FRED – Economic indicators.
4. NewsAPI – Financial news articles.
5. Frankfurter – Foreign exchange rates.

Gemini API is used separately for the AI assistant.

## Machine Learning Models

- Random Forest Classifier – Stock price direction classification.
- XGBoost Regressor – Return prediction.
- Linear Regression – Regression baseline.
- K-Means – Financial data clustering.

Model performance is evaluated using classification and regression metrics. Predictions are experimental and should not be treated as financial or investment advice.

## Technology Stack

- Python
- Pandas and NumPy
- Scikit-learn
- XGBoost
- Streamlit
- Plotly
- NLTK / VADER
- Google Gemini API
- SQLAlchemy
- Joblib
- REST APIs

## Project Structure

```text
FinSight/
├── apis/
├── dashboard/
├── data/
│   ├── raw/
│   └── processed/
├── features/
├── llm/
├── models/
├── preprocessing/
├── reports/
├── visualization/
├── .streamlit/
├── .gitignore
├── requirements.txt
└── README.md