
## New Loan Intelligence features
- Loan approval/risk assessment with an explainable 0-100 eligibility score.
- Explainable positive/risk factors for each assessment.
- Financial Health Score with credit, debt-burden, income-stability and asset-backing components.
- Interactive risk dashboard with CIBIL vs loan amount, risk distribution and observed approval rates.
- Fusion Validation panel showing the actual fused row count, unique fusion keys, null keys and duplicate rows.
- Live ExchangeRate converter: enter an amount and convert it in either direction (INR/USD/EUR/GBP/AED/JPY) using the live API rate.

## Local LLM
Optional local model: **Qwen 2.5 1.5B via Ollama**. FundFlow remains usable without Ollama and falls back to local deterministic logic.


// max 8 ML algo. min 6 algo. (include matrices for sure like confusion matrix and all)


## Organized Project Structure

- Dashboard/: Streamlit application and dataset dashboard
- APIs/: External API integration
- LLM/: RAG engine, document processing and LLM modules
- EDA/: Dataset analysis and configuration
- dataset/: Project datasets and FAISS index files
- Documents/: Reference documents and temporary documents
- Screenshots/: Application screenshots

## Run the Application

From the project root, run:

```bash
pip install -r requirements.txt
python -m streamlit run Dashboard/app.py
```
