# 🍽️ PlatePal — AI Food & Nutrition Assistant

PlatePal is an AI-powered food and nutrition project that combines food image recognition, nutritional analysis, machine learning data processing, exploratory data analysis, and interactive dashboards.

The project uses Google Gemini to provide food-related insights and includes data fusion, dataset analysis, and visualization components.

## Project Objectives

- Identify food items from uploaded images using AI.
- Provide food-related information and nutritional insights.
- Support text and voice-based interaction.
- Combine food and nutrition datasets for machine learning analysis.
- Perform Exploratory Data Analysis (EDA) and generate visualizations.
- Present dataset insights through an interactive dashboard.

## Project Modules

### 1. PlatePal Food Recognition LLM

An AI-powered application built using Google Gemini and Streamlit.

**Key features:**
- Food image recognition.
- AI-based food and nutrition assistance.
- Conversation history.
- Speech input and text-to-speech.
- Multilingual responses.
- Retrieval-Augmented Generation (RAG).
- CSV and Excel data export.
- FastAPI backend.

**Run the application:**

```bash
cd PlatePal_Food_Recognition_LLM
pip install -r requirements.txt
streamlit run app.py
```

Configure the required API credentials in a `.env` file using `.env.example` as a template.

**Run the API separately:**

```bash
uvicorn api:app --reload
```

API documentation is available at `/docs` while the API server is running.

Refer to `PlatePal_Food_Recognition_LLM/README.md` for detailed instructions.

### 2. Data Fusion

Contains the Python script used to combine and process the project datasets.

**Main file:**
- `Data_Fusion/PlatePal_Data_Fusion_Code.py`

The processed machine learning dataset is stored in:

- `Dataset/PlatePal_ML_Fused_Dataset.csv`

### 3. Dataset

Contains the datasets used in the project:

| File | Description |
|---|---|
| `fused_dataset.csv` | Combined food and nutrition dataset |
| `PlatePal_ML_Fused_Dataset.csv` | Processed dataset for machine learning analysis |

### 4. Exploratory Data Analysis (EDA)

The EDA module examines dataset characteristics, distributions, missing values, duplicates, and numerical and categorical features.

**Contents:**
- `EDA/EDA_Report.md` — EDA findings and observations.
- `EDA/Scripts/EDA_Analysis.py` — Python analysis script.
- `EDA/Visualizations/` — Generated charts and graphs.

**Run EDA:**

From the project root:

```bash
pip install -r EDA/requirements.txt
python EDA/Scripts/EDA_Analysis.py
```

### 5. Dashboard

Contains an interactive dashboard for exploring food and nutrition data.

**Main file:**
- `Dashboard/dashboard.py`

**Run the dashboard:**

From the project root:

```bash
pip install -r Dashboard/requirements.txt
streamlit run Dashboard/dashboard.py
```

### 6. Project Reports

The `Reports/` folder contains the project documentation:

- `PlatePal_Phase1_Report.docx`
- `PlatePal_Phase2_Report.docx`

## Project Structure

```text
MC2516_Sanika_Deshmukh/
│
├── PlatePal_Food_Recognition_LLM/
│   ├── RAG/
│   ├── utils/
│   ├── app.py
│   ├── api.py
│   ├── chat_history.json
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
│
├── Dashboard/
│   ├── dashboard.py
│   └── requirements.txt
│
├── Dataset/
│   ├── fused_dataset.csv
│   └── PlatePal_ML_Fused_Dataset.csv
│
├── Data_Fusion/
│   └── PlatePal_Data_Fusion_Code.py
│
├── EDA/
│   ├── Scripts/
│   ├── Visualizations/
│   ├── EDA_Report.md
│   └── requirements.txt
│
├── Reports/
│   ├── PlatePal_Phase1_Report.docx
│   └── PlatePal_Phase2_Report.docx
│
└── README.md
```

## Technologies Used

- Python
- Google Gemini API
- Streamlit
- FastAPI
- Pandas
- NumPy
- Matplotlib
- Plotly
- gTTS
- Scikit-learn and data processing libraries where applicable

## Security and Configuration

- API credentials must be stored locally in `.env`.
- Do not upload `.env` or expose API keys.
- `.env.example` contains placeholder configuration values.
- `chat_history.json` is included as an empty starter file. Personal conversation history should not be committed.

## Conclusion

PlatePal brings together AI-based food recognition, nutrition assistance, data processing, exploratory analysis, and interactive visualization in one project. Its modular structure separates the application, datasets, analysis scripts, dashboard, and documentation for easier maintenance and further development.