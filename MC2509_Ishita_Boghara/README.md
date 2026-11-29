# 📚 BookMuse 2.0 — AI-Powered Book Companion

An AI-powered book companion built using **Python and Streamlit**, combining LLM-based conversations, book APIs, data fusion, machine learning, EDA, and an interactive DSAA dashboard.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-App-red)
![AI](https://img.shields.io/badge/AI-Groq%20LLaMA-green)

---

## 🌟 Project Overview

BookMuse 2.0 provides an interactive reading experience through AI conversations, book discovery, personalized recommendations, scene visualization, book-cover analysis, voice interaction, and book-versus-movie comparisons.

The project also includes a Data Science and Analytics workflow for preparing, combining, analysing, and visualizing book datasets.

## ✨ Key Features

- **AI Book Companion:** Discuss books, characters, plots, themes, and story meanings.
- **LLM and RAG:** Generate context-aware responses using an LLM and retrieval-based information.
- **Book Discovery:** Retrieve book metadata through external APIs.
- **Multimodal AI:** Voice interaction, OCR-based cover analysis, and AI scene visualization.
- **Recommendations:** Discover books based on genres and reading preferences.
- **Book vs Movie:** Compare books with their film adaptations.
- **DSAA Dashboard:** Explore ratings, categories, authors, publication trends, API enrichment, and book records.

## 📸 Application Screenshots

### AI-Powered Book Features

| AI Companion | Scene Visualizer |
|---|---|
| ![AI Chat](screenshots/01-homepage.png) | ![Scene Visualizer](screenshots/02-scene-visualizer.png) |

| Recommendations | Book vs Movie |
|---|---|
| ![Recommendations](screenshots/03-book-recommendations.png) | ![Book vs Movie](screenshots/04-book-vs-movie.png) |

| Genres and Flashcards | Dynamic Book Search |
|---|---|
| ![Genres](screenshots/05-genres-flashcards.png) | ![Book Search](screenshots/06-dynamic-book-search.png) |

| API Architecture | Book Cover Analysis |
|---|---|
| ![API Architecture](screenshots/07-api-architecture-settings.png) | ![Cover Analysis](screenshots/08-ai-book-cover-analysis.png) |

### 📊 DSAA Interactive Dashboard

The dashboard provides interactive visualizations, filters, dataset exploration, and analytical insights.

| Overview | Ratings and Trends |
|---|---|
| ![Overview](screenshots/dashboard/01-overview.png) | ![Ratings](screenshots/dashboard/02-ratings-trends.png) |

| Author Insights | API Fusion |
|---|---|
| ![Authors](screenshots/dashboard/03-author-insights.png) | ![API Fusion](screenshots/dashboard/04-api-fusion.png) |

| Data Explorer | Dataset Details |
|---|---|
| ![Explorer](screenshots/dashboard/05-data-explorer.png) | ![Dataset Details](screenshots/dashboard/06-dataset-details.png) |

## 🧪 Data Science and Analytics

### 1. Dataset Preparation and Data Fusion

The original book dataset is enriched using information retrieved from external book-information APIs.

The fusion process uses normalized book titles for matching and a left join to retain the original records.

The fused dataset contains available metadata such as:

- Book summaries and authors
- Publication years and dates
- ISBN and language information
- Subjects and download counts
- API source information and source count
- API availability status

**Dataset files:**
- `final_fused_dataset.csv`
- `Task2_Prepared_Dataset.csv`

### 2. Exploratory Data Analysis (EDA)

EDA was performed to understand the dataset's structure, distributions, relationships, and data quality.

Analysis includes:
- Missing values and data quality
- Book category and author distribution
- Rating and page-count distributions
- Publication-year trends
- Correlation analysis
- API enrichment and source information
- Original versus fused dataset comparison

### EDA Visualizations

![Missing Values](screenshots/eda_outputs/01_missing_values.png)

![Top Categories](screenshots/eda_outputs/02_top_categories.png)

![Average Rating](screenshots/eda_outputs/03_average_rating_distribution.png)

![Publication Trends](screenshots/eda_outputs/05_published_year_distribution.png)

![Correlation Matrix](screenshots/eda_outputs/07_correlation_matrix.png)

![API Source Distribution](screenshots/eda_outputs/08_api_source_distribution.png)

![Dataset Comparison](screenshots/eda_outputs/09_before_after_comparison.png)

## 🤖 Machine Learning Algorithms

The project includes the following algorithm implementations and experiments:

| Algorithm | Category |
|---|---|
| Naive Bayes | Classification |
| Support Vector Machine (SVM) | Classification |
| Decision Tree | Classification |
| Random Forest | Classification |
| Logistic Regression | Classification |
| Linear Regression | Regression |
| Multiple Linear Regression | Regression |
| Polynomial Regression | Regression |

Implementations are maintained in the `algorithms/` directory.

## 🧠 AI, LLM and API Integration

| Component | Purpose |
|---|---|
| Groq LLaMA | AI-powered book conversations |
| RAG | Retrieval of relevant book information |
| FAISS | Vector similarity search |
| Embeddings | Semantic text representation |
| Wikipedia API | Book summaries and information |
| Open Library API | Bibliographic metadata |
| Google Books API | Book information |
| Wikidata API | Structured book-related information |
| Custom Fusion API | Combining information from multiple sources |
| OCR and Speech | Cover text extraction and voice interaction |

## 🛠️ Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Application | Streamlit |
| Data Processing | Pandas, NumPy |
| Visualization | Plotly, Matplotlib, Seaborn |
| Machine Learning | Scikit-learn |
| Generative AI | Groq, LLaMA |
| Retrieval | RAG, FAISS, Embeddings |
| Image and Voice | OCR, Speech Input, gTTS |
| Data Formats | CSV, JSON, XLSX |

## 📁 Project Structure

```text
MC2509_Ishita_Boghara/
│
├── algorithms/              # ML algorithms
├── data/                    # Original and fused datasets
├── eda_outputs/             # EDA charts
├── screenshots/             # Application screenshots
│   └── dashboard/           # Dashboard screenshots
├── dashboard/               # DSAA dashboard
│   └── dashboard_app.py
├── app.py                   # Main Streamlit application
├── requirements.txt
└── README.md
```

Other application modules, API integrations, and processing components are maintained in their respective directories.

## ⚙️ Installation and Execution

### 1. Clone the College Repository

```bash
git clone https://github.com/MCA-Class-2025/MCA-Student-Applications-2025-2026.git
cd MCA-Student-Applications-2025-2026/MC2509_Ishita_Boghara
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Keys

Add the required credentials to a local `.env` file or the appropriate secrets configuration.

**Never commit API keys or `.env` files to GitHub.**

### 5. Run the Main Application

```bash
streamlit run app.py
```

### 6. Run the DSAA Dashboard Separately

```bash
streamlit run dashboard/dashboard_app.py
```

The dashboard runs independently from the main application.

## 👩‍💻 Author

**Ishita Boghara**  
MCA Student, SNDT Women's University

## 📌 College Repository

[BookMuse 2.0 — MCA Student Applications](https://github.com/MCA-Class-2025/MCA-Student-Applications-2025-2026/tree/main/MC2509_Ishita_Boghara)

---

⭐ **BookMuse 2.0 — Bringing AI-powered reading assistance and Data Science together.**
