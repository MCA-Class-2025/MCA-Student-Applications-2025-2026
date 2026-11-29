# FundFlow – DocuMind AI

FundFlow is a loan intelligence and document question-answering application. It combines loan dataset analysis, financial-risk insights, document processing, and external financial data integrations in a Streamlit interface.

## Key Features

- Loan approval and risk assessment with an explainable eligibility score.
- Positive and risk factors for individual assessments.
- Financial Health Score covering credit, debt burden, income stability, and asset backing.
- Interactive risk dashboard with CIBIL score vs. loan amount, risk distribution, and observed approval rates.
- Dataset fusion and validation, including fused row count, unique fusion keys, null keys, and duplicate rows.
- PDF document processing and question answering using a retrieval-augmented generation (RAG) workflow.
- External financial data integrations: FRED, Exchange Rate API, NewsAPI, Alpha Vantage, and World Bank.
- Optional local LLM support using Qwen 2.5 1.5B through Ollama. The application can also run without Ollama.

## Project Visualizations

The following screenshots are captured from the project's dashboards.

### Loan Dataset Overview

**Loan status distribution and annual income distribution**

![Loan status and annual income distribution](Screenshots/loan-status-and-income-distribution.png)

**CIBIL score and education distribution**

![CIBIL score and education distribution](Screenshots/cibil-score-and-education-distribution.png)

**Loan amount distribution**

![Loan amount distribution](Screenshots/loan-amount-distribution.png)

### Interactive Risk Dashboard

The risk dashboard summarizes 4,269 records, displays the risk-segment counts, and visualizes the relationship between CIBIL score and loan amount.

![Interactive risk dashboard](Screenshots/interactive-risk-dashboard.png)

**Observed approval rate by analytical risk**

![Observed approval rate by analytical risk](Screenshots/approval-rate-by-analytical-risk.png)

## Organized Project Structure

- `Dashboard/` – Streamlit application and dataset dashboard
- `APIs/` – External API integrations
- `LLM/` – RAG engine, document processing, entity extraction, and local LLM modules
- `EDA/` – Dataset analysis and configuration
- `dataset/` – Project datasets and FAISS index files
- `Documents/` – Reference documents
- `Screenshots/` – Dashboard and project visualization screenshots

## Run the Application

From the project root:

```bash
pip install -r requirements.txt
python -m streamlit run Dashboard/app.py
```
