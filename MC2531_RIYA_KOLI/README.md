# Developer Intelligence and AI-Powered Research Assistant

## 1. Project Overview

This project combines developer data collection, API-based data integration, exploratory data analysis (EDA), business intelligence visualization, and a local AI-powered research assistant.

The system collects publicly available developer information from GitHub and LeetCode, combines the datasets using username mapping, analyzes developer activity, and presents insights through a Power BI dashboard.

It also includes a Streamlit application with AI-powered research assistance, document-based question answering, image analysis, and developer data consent management.

## 2. Project Objectives

- Collect developer information using GitHub and LeetCode APIs.
- Integrate data from multiple sources into a unified dataset.
- Perform exploratory data analysis.
- Identify patterns in programming languages and developer activity.
- Visualize findings through an interactive Power BI dashboard.
- Develop an AI-powered research assistant using local language models.
- Implement a consent-based workflow for collecting additional developer data.

## 3. Technologies Used

| Component | Technologies |
|---|---|
| Programming | Python |
| Data Collection | GitHub API, LeetCode GraphQL |
| Data Processing | Pandas, NumPy |
| Data Visualization | Matplotlib, Seaborn |
| Business Intelligence | Microsoft Power BI |
| Application | Streamlit |
| AI Models | Ollama, Qwen 2.5 3B |
| Vision Model | Qwen 2.5 VL 3B |
| Document Processing | PyMuPDF, FAISS, document processing and retrieval components |
| Database | SQLite |
| Version Control | Git, GitHub |

## 4. Project Architecture and Workflow

1. Developer usernames are maintained in `mapping.csv`.
2. GitHub data is extracted using the GitHub API.
3. LeetCode data is extracted using its GraphQL interface.
4. Extracted datasets are cleaned and normalized.
5. GitHub and LeetCode datasets are combined using username mapping.
6. Exploratory data analysis is performed on the fused dataset.
7. Visualizations are generated using Python.
8. The final dataset is used in the Power BI dashboard.
9. A Streamlit application provides AI-powered research and related features.

## 5. Dataset Information

### Final Fused Dataset

**File:** `fused_dataset.csv`

- Total developer records: 124
- Total columns: 16
- Unique GitHub usernames: 124
- LeetCode profiles available: 122
- LeetCode profiles unavailable: 2

The two unavailable LeetCode profiles are retained as missing data rather than being assigned zero values.

### Main Dataset Files

| File | Description |
|---|---|
| `mapping.csv` | GitHub and LeetCode username mapping |
| `github_users.csv` | Extracted GitHub developer information |
| `leetcode_users_new.csv` | Extracted LeetCode developer information |
| `fused_dataset.csv` | Final integrated dataset |
| `github_extraction_errors.csv` | GitHub extraction error records |
| `leetcode_extraction_errors.csv` | LeetCode extraction error records |

## 6. Data Fusion Methodology

The GitHub and LeetCode datasets are integrated using developer usernames.

The fusion process includes:

1. Loading the mapping and extracted datasets.
2. Normalizing usernames by removing unnecessary spaces and converting them to lowercase.
3. Matching GitHub and LeetCode usernames.
4. Performing a one-to-one merge.
5. Identifying available and unavailable LeetCode profiles.
6. Exporting the final fused dataset.

The fusion process is implemented in `data_fusion.py`.

## 7. Exploratory Data Analysis

EDA is performed using `eda.py` and `eda_visualizations.py`.

The analysis includes:

- Dataset structure and summary statistics.
- Missing-value analysis.
- Programming language distribution.
- LeetCode problem-solving statistics.
- Easy, Medium and Hard problem distribution.
- GitHub repository activity.
- Correlation analysis.

The `EDA/` directory contains generated analysis outputs and visualizations.

## 8. Power BI Dashboard

**File:** `POWER_BI_OP.pbix`

The Power BI dashboard contains six visualizations:

1. Programming Language Distribution.
2. Number of Developers by Programming Language.
3. Average LeetCode Problems Solved by Difficulty.
4. Top 10 Developers by LeetCode Problems Solved.
5. GitHub Repositories vs LeetCode Problems Solved.
6. Top 10 GitHub Developers by Repository Stars.

Interactive slicers are provided for programming language and LeetCode data availability.

### How to Open the Dashboard

1. Download `POWER_BI_OP.pbix` from the repository.
2. Install Microsoft Power BI Desktop.
3. Open the downloaded PBIX file.
4. If prompted, update the data source path to the downloaded `fused_dataset.csv`.

## 9. Streamlit Application

The project includes a Streamlit application with the following features.

### AI Research Assistant

Uses the local Qwen 2.5 3B model through Ollama to generate responses using the configured research dataset context.

### Document-Based Question Answering

Uses document processing, indexing and retrieval components to answer questions from uploaded documents.

Users can upload their own documents for processing and question answering. The local knowledge-base PDFs and generated retrieval indexes used during development are not included in the public repository.

### Image Analysis

Uses Qwen 2.5 VL 3B through Ollama to analyze uploaded images, programming screenshots, source code, errors, diagrams and handwritten notes.

### Developer Intelligence

Provides a consent management workflow for GitHub and LeetCode data collection.

Features include:

- Separate permissions for GitHub and LeetCode.
- Permission withdrawal.
- Consent record management.
- Administrator-only access to consent records and collected datasets.

The application records the application account email but does not independently verify ownership of submitted GitHub or LeetCode profiles.

## 10. Project Structure

```text
MCA_LLM_Project/
|
+-- app.py
+-- auth.py
+-- database.py
+-- init.py
+-- .gitignore
+-- README.md
+-- requirements.txt
|
+-- data_fusion.py
+-- github_dataset_builder.py
+-- leetcode_extractor.py
+-- eda.py
+-- eda_visualizations.py
|
+-- mapping.csv
+-- github_users.csv
+-- leetcode_users_new.csv
+-- fused_dataset.csv
+-- github_extraction_errors.csv
+-- leetcode_extraction_errors.csv
|
+-- POWER_BI_OP.pbix
|
+-- EDA/
+-- pages/
+-- components/
+-- rag/
+-- utils/
+-- vision/
+-- assets/
+-- data/
```

**Note:** The `data/` directory is used for local application data and generated files. Local databases, private consent records and generated RAG indexes are excluded from public version control.

The local `knowledge_base/pdf/` directory contains development documents and is also excluded. Users can upload their own documents through the application.

## 11. Installation and Execution

### Prerequisites

- Python 3.12.10 (tested development environment).
- Git.
- Ollama.
- Microsoft Power BI Desktop (for the PBIX dashboard).

### Step 1: Clone the Repository

```bash
git clone <REPOSITORY_URL>
cd MCA_LLM_Project
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Install the Required Ollama Models

```bash
ollama pull qwen2.5:3b
ollama pull qwen2.5vl:3b
```

Make sure Ollama is installed and running before starting the application.

### Step 5: Configure Administrator Access

Create a `.streamlit` directory in the project root if it does not already exist.

Inside it, create a file named `secrets.toml` and configure the administrator email addresses:

```toml
ADMIN_EMAILS = [
    "your-admin-email@example.com"
]
```

Replace the example address with the authorized administrator email address.

Do not upload this file to GitHub.

### Step 6: Run the Application

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal.

## 12. Data Extraction and Reproduction

### GitHub Extraction

```bash
python github_dataset_builder.py
```

The GitHub extraction script requires a GitHub personal access token configured in the `GITHUB_TOKEN` environment variable.

For Windows PowerShell:

```powershell
$env:GITHUB_TOKEN = "YOUR_GITHUB_TOKEN"
```

Do not share or upload your actual token.

### LeetCode Extraction

```bash
python leetcode_extractor.py
```

### Dataset Fusion

```bash
python data_fusion.py
```

### Exploratory Data Analysis

```bash
python eda.py
python eda_visualizations.py
```

The extraction scripts require internet connectivity and access to the respective APIs. API availability, rate limits and profile availability can affect extraction results.

## 13. Privacy and Data Limitations

- The research dataset contains publicly available developer profile information.
- Two LeetCode profiles were unavailable during extraction.
- Unavailable values are retained as missing values.
- Application consent records and collected participant data are maintained separately from the public research dataset.
- Email addresses are not treated as independent proof of profile ownership.
- Administrator credentials and local databases must not be published.
- Local knowledge-base documents and generated RAG indexes are excluded from public version control.
- Public profile information may change over time.
- API availability and rate limits may affect future data extraction results.

## 14. Conclusion

This project demonstrates the integration of API-based data extraction, multi-source data fusion, exploratory data analysis, business intelligence visualization and local AI models.

It provides a unified workflow for studying developer activity and presenting research insights through both a Power BI dashboard and a Streamlit-based AI application.

---

**Academic Project:** MCA  
**Project Domain:** Data Integration, Business Intelligence and Artificial Intelligence