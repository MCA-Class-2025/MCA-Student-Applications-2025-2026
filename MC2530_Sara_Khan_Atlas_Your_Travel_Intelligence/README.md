# MC2530 – Sara Khan
# Atlas – Your Travel Intelligence

**Atlas** is an AI-powered Travel Destination Intelligence System developed using Python and Streamlit. It brings together travel attraction data, interactive visual analytics, external API integrations, trip planning and AI-based information retrieval in one application.

The project aims to make destination exploration more organized and informative by combining structured attraction records with supplementary information from external data sources.

---

## 1. Project Overview

Travel information is often distributed across multiple platforms. Finding attraction details, comparing destinations, checking weather conditions and exploring travel-related information can require several separate searches.

Atlas provides a unified platform where users can:

- Explore travel attractions and destinations.
- Analyze destination data through interactive dashboards.
- Discover attraction categories and geographical distributions.
- Plan trips using available destination information.
- Retrieve supplementary information through external APIs.
- Ask natural-language questions using the AI Copilot.

## 2. Main Features

### Dashboard
An interactive analytical dashboard containing KPI cards, maps and visualizations to understand the attraction dataset.

Key visualizations include:

- Destination Footprint – Treemap
- Category Composition – Sunburst
- Country × Category Fingerprint – Heatmap
- Geographic Distribution – Map
- City Concentration – Bubble Chart
- Destination Metadata Landscape – Scatter Plot
- Metadata Profile by Category – Parallel Coordinates
- Forecast Climate Explorer
- PageRank Distribution – Box Plot
- Sitelink Spread – Violin Plot

### Plan a Trip
Provides a trip-planning interface using available attraction and destination information.

### Fusion – API Integration
Integrates five external APIs to enrich the attraction dataset:

| API | Purpose |
|---|---|
| Open-Meteo | Weather forecast information |
| Wikipedia REST API | Attraction and destination summaries |
| Wikidata | Structured entity information |
| Frankfurter | Currency exchange rates |
| Nager.Date | Public holiday information |

### EDA – Exploratory Data Analysis
Examines the attraction dataset through:

- Dataset structure and data types
- Missing-value analysis
- Category distribution
- Country and city distribution
- Geographic analysis
- Numerical summaries and relationships

### AI Copilot – LLM and RAG
Provides a conversational interface for asking questions about the attraction dataset.

The retrieval workflow uses:

- Sentence Transformers: `all-MiniLM-L6-v2`
- FAISS for vector similarity search
- Ollama for local language model execution
- Qwen2.5:3b for response generation

The system retrieves relevant attraction records and uses the available context to generate answers.

### Destination Explorer
Allows users to browse and explore available destination and attraction records.

### Data & API Health
Provides information about the project's data and API enrichment status.

---

## 3. Dataset Overview

The project uses a curated travel attraction dataset containing approximately:

- **1,500 attraction records**
- **53 columns** in the enriched CSV dataset.

Important fields include:

- Attraction name
- City and country
- Attraction category
- Latitude and longitude
- Wikipedia summary
- Wikidata description
- Weather information
- Currency information
- Public holiday information

The enriched dataset contains supplementary information retrieved through the integrated APIs.

*Note: Attraction record counts represent catalogue coverage and should not be interpreted as actual tourist arrivals or visitor popularity.*

---

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application development |
| Pandas | Data processing and analysis |
| NumPy | Numerical operations |
| Plotly | Interactive visualizations |
| Matplotlib | Data visualization |
| Sentence Transformers | Text embeddings |
| FAISS | Similarity-based retrieval |
| Ollama | Local LLM execution |
| Qwen2.5:3b | AI response generation |
| REST APIs | External data enrichment |
| Excel / CSV | Dataset storage |

---

## 5. Project Structure

```text
MC2530_Sara_Khan_Atlas_Your_Travel_Intelligence/
│
├── Dashboard/
├── Plan_a_Trip/
├── Fusion/
├── EDA/
│   └── visualizations/
├── data/
├── LLM/
├── Reports/
│
├── app.py
├── requirements.txt
└── README.md
```

---

## 6. Installation and Setup

### Step 1: Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
```

Navigate into the project folder:

```bash
cd MC2530_Sara_Khan_Atlas_Your_Travel_Intelligence
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Set Up Ollama

Install Ollama and download the configured model:

```bash
ollama pull qwen2.5:3b
```

Make sure Ollama is running before using the AI Copilot.

### Step 5: Generate the FAISS Index

If the FAISS index files are not already available, generate them using:

```bash
python -c "from LLM.rag_engine import build_index; build_index()"
```

This generates the retrieval index and its associated metadata from the attraction dataset.

### Step 6: Run the Application

```bash
python -m streamlit run app.py
```

Open the local URL displayed in your terminal.

---

## 7. Reports and Documentation

The `Reports` folder contains:

- Complete Project Report
- Dataset Analysis Report
- API Integration Report
- Testing and Results Report

Individual project modules also contain their respective documentation and README files.

---

## 8. Key Objectives and Outcomes

- Combine travel attraction information into one platform.
- Improve destination exploration through interactive visualizations.
- Enrich attraction records using external APIs.
- Apply exploratory data analysis to understand dataset patterns.
- Implement retrieval-augmented generation for dataset-based questions.
- Provide an integrated travel intelligence experience.

---

## 9. Future Enhancements

- Improve AI Copilot retrieval and response quality.
- Expand destination and attraction data coverage.
- Enhance trip-planning capabilities.
- Add persistent chat-history functionality.
- Improve API monitoring and data-refresh workflows.

---

## 10. Conclusion

Atlas – Your Travel Intelligence demonstrates the integration of data analytics, API-based enrichment, interactive web development and retrieval-augmented AI.

By bringing these capabilities together, the project provides a unified environment for exploring travel destinations and understanding attraction-related information.

---

**Project:** MC2530 – Atlas: Your Travel Intelligence  
**Developed by:** Sara Khan  
**Technology:** Python, Streamlit, Data Analytics, APIs and AI/RAG
