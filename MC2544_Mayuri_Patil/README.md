# MC2544 - Mayuri Patil

## Heart Failure Risk Assessment System with Multi-Source Data Fusion

---

## Project Folder Structure

```
MC2544_Mayuri_Patil/
│
├── LLM/                          # LLM & RAG (Retrieval-Augmented Generation)
│   ├── llm_service.py            # LLM integration service (Gemini/OpenAI)
│   ├── fused_rag_service.py      # Fused RAG pipeline service
│   ├── fused_knowledge_base.joblib  # Prebuilt RAG knowledge base
│   └── phase2_llm_test_results.csv  # LLM evaluation test results
│
├── Dashboard/                    # Frontend Web Dashboard (React + Vite)
│   └── frontend/                 # Full React application
│       ├── src/
│       │   ├── components/       # UI components (AssessmentForm, DataFusion, etc.)
│       │   ├── services/api.js   # API calls to backend
│       │   └── App.jsx           # Main application entry
│       ├── public/               # Static assets
│       └── package.json          # Node dependencies
│
├── Documents/                    # Reports & Documentation
│   ├── README.md                 # Main project README
│   ├── phase1_report_parts_A_to_E.md   # Phase 1 EDA & Fusion Report
│   └── phase2_report_parts_F_to_K.md   # Phase 2 RAG & LLM Report
│
├── EDA/                          # Exploratory Data Analysis
│   ├── scripts/
│   │   ├── phase1_fusion_eda.py  # Phase 1: Fusion EDA script
│   │   └── phase2_rag_eda.py    # Phase 2: RAG EDA script
│   ├── charts/                   # All generated EDA charts (PNG)
│   │   ├── 00_original_outcome_distribution.png
│   │   ├── 01_lab_distributions.png
│   │   ├── 02_lab_boxplots.png
│   │   ├── 03_lab_outcome_relationships.png
│   │   ├── 04_correlation_heatmap.png
│   │   ├── 05_api_fusion_coverage.png
│   │   ├── 06_before_after_attribute_gain.png
│   │   ├── 07_fused_lab_outcome_insight.png
│   │   └── 08_loinc_metadata_coverage.png
│   └── data/                     # Processed EDA data files (CSV/JSON)
│       ├── phase1_fused_heart_failure_loinc.csv
│       ├── phase1_api_loinc_metadata.csv
│       ├── phase1_iqr_outliers.csv
│       ├── api_request_response_samples.json
│       ├── before_after_attributes.csv
│       ├── phase2_insights.csv
│       └── phase2_lab_outcome_summary.csv
│
├── fusion/                       # Data Fusion & External API Integration
│   ├── datasets/                 # Raw and fused datasets
│   │   ├── heart_failure_source/ # Original heart failure clinical dataset
│   │   ├── cardio_train.csv
│   │   ├── fused_assessments.csv
│   │   ├── huggingface_recommendations.csv
│   │   ├── openfda_drug_labels.csv
│   │   ├── openfoodfacts_packaged_foods.csv
│   │   ├── openstreetmap_nearby_care.csv
│   │   └── usda_foods.csv
│   └── api_services/             # External API fetch services
│       ├── external_api_service.py  # LOINC, OpenFDA, USDA, OSM API calls
│       └── csv_store.py          # CSV storage utility
│
├── algorithm/                    # ML Algorithm & Model
│   ├── ml/
│   │   ├── train.py              # Model training script
│   │   ├── features.py           # Feature engineering
│   │   ├── model.joblib          # Trained ML model (serialized)
│   │   └── model_metrics.json    # Model evaluation metrics
│   └── models/
│       └── schemas.py            # Pydantic data schemas / API models
│
├── backend/                      # FastAPI Backend Server
│   ├── main.py                   # FastAPI app entry point
│   └── requirements.txt          # Python dependencies
│
├── .env                          # Environment variables (API keys)
├── .env.example                  # Example env file for setup
└── .gitignore                    # Git ignore rules
```

---

## Quick Start

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend (Dashboard)
```bash
cd Dashboard/frontend
npm install
npm run dev
```

---

## Folder Overview

| Folder | Purpose |
|---|---|
| **LLM** | LLM service, RAG pipeline, knowledge base |
| **Dashboard** | React frontend with all UI components |
| **Documents** | Phase 1 & Phase 2 written reports |
| **EDA** | Python analysis scripts, charts, and processed data |
| **fusion** | Multi-source datasets and external API fetch services |
| **algorithm** | ML model training, features, trained model files |
| **backend** | FastAPI server (main entry point) |

---

*MC2544 - Mayuri Patil | Heart Failure Risk Assessment System*
