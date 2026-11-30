# AI Career Assistant 🤖
**AI-Powered Career Guidance and Resume Analysis System | MCA Project Submission**

**Student:** Shravani Dilip Lonkar  
**Roll Number:** MC2535  
**Course:** Master of Computer Applications (MCA)  
**University:** SNDT Women's University  
**Academic Year:** 2026–2027  
**Project:** AI Career Assistant

---

## 📌 About the Project

AI Career Assistant is an intelligent career guidance web application developed using Python and Streamlit. It helps students and job seekers explore career opportunities, analyse their resumes, prepare for interviews, identify skill gaps, and understand job market trends.

The application combines Artificial Intelligence, Natural Language Processing (NLP), Retrieval-Augmented Generation (RAG), embeddings, and data analytics to provide career-related assistance through an interactive dashboard.

It also uses career-related datasets to explore skills, education, experience, salary information, and job opportunities.

## ✨ Main Features

- **Dashboard:** Displays career analytics, ATS score distribution, skills information, education insights, salary insights, and data quality.
- **Upload & Analyze:** Allows users to upload their resumes for analysis.
- **Resume Report:** Displays ATS score, matching skills, missing skills, strengths, and improvement suggestions.
- **Interview Prep:** Helps users prepare for interviews with relevant questions.
- **Chat With Resume:** Allows users to ask questions based on their uploaded resume.
- **Voice Assistant:** Provides voice-based interaction for career-related queries.
- **Job Recommendations:** Helps users explore job opportunities based on their skills and profile.
- **Skills Lab:** Provides skill demand and supply analysis, heatmaps, and role matching.
- **Salary & Market:** Explores salary patterns and relationships between experience and salary.
- **Data Explorer:** Provides access to career dataset records and data exploration.

## 📸 Application Screenshots

The following screenshots highlight the main application features.

### 1. Dashboard Overview

![Dashboard Overview](Application_Screenshots/01-dashboard-overview.png)

### 2. Resume Upload and Analysis

![Resume Analysis](Application_Screenshots/08-upload-analyze.png)

### 3. Resume Analysis Report

![Resume Report](Application_Screenshots/09-resume-report.png)

### 4. Interview Preparation

![Interview Preparation](Application_Screenshots/10-interview-prep.png)

### 5. Job Recommendations

![Job Recommendations](Application_Screenshots/13-job-recommendations.png)

### 6. Skills Lab

![Skills Lab](Application_Screenshots/14-skills-lab-demand-supply.png)

### 7. Salary and Market Analysis

![Salary Market](Application_Screenshots/17-salary-market.png)

### 8. Data Explorer

![Data Explorer](Application_Screenshots/19-data-explorer.png)

## 📊 Exploratory Data Analysis (EDA)

The project includes Exploratory Data Analysis to understand the structure, quality, distribution, and relationships within the career dataset.

The EDA covers:

- **Dataset Overview:** Number of records, features, data types, and basic information.
- **Missing Value Analysis:** Identifies missing values and their percentage in each column.
- **Duplicate Analysis:** Checks duplicate records.
- **Descriptive Statistics:** Calculates mean, median, standard deviation, variance, skewness, and kurtosis for numerical features.
- **Distribution Analysis:** Uses histograms to understand numerical data distributions.
- **Outlier Analysis:** Uses boxplots to identify potential outliers.
- **Correlation Analysis:** Examines relationships between numerical variables using a correlation matrix.
- **Categorical Analysis:** Studies the distribution of categorical features.
- **Grouping and Aggregation:** Compares numerical values across different categories.
- **ANOVA:** Performs statistical comparison of group means when suitable columns are available.

### EDA Visualizations

The following are selected examples of the generated EDA visualizations. Add these images to the EDA graphs folder.

**1. Missing Value Analysis**

![Missing Values](AI_Career_Assistant_EDA/graphs/missing_values.png)

**2. Correlation Heatmap**

![Correlation Heatmap](AI_Career_Assistant_EDA/graphs/correlation_heatmap.png)

**3. Pairplot Analysis**

![Pairplot](AI_Career_Assistant_EDA/graphs/pairplot.png)

**4. Numerical Distribution**

![Numerical Distribution](AI_Career_Assistant_EDA/graphs/histogram_Expected_Salary_LPA.png)

## 📈 Analytics and Data Exploration

The application provides career-related analytics through interactive dashboard sections.

- **ATS Distribution:** Explores the distribution of resume ATS scores.
- **Skills Match:** Analyses matching and missing skills.
- **Education Analysis:** Examines education-related information.
- **Geography and Salary:** Explores location-wise and salary-related insights.
- **Data Quality:** Provides information about dataset completeness and quality.
- **Skills Demand and Supply:** Compares the availability and demand of different skills.
- **Skills Heatmap:** Displays relationships and patterns between skills.
- **Role Matcher:** Helps explore suitable job roles based on skills.
- **Salary and Experience Correlation:** Studies the relationship between experience and salary.

## 🧰 Technology Stack

| Area | Technology |
|---|---|
| Programming Language | Python |
| Web Application | Streamlit |
| Data Processing | Pandas, NumPy |
| Data Visualization | Matplotlib, Seaborn |
| Machine Learning | Scikit-learn |
| Natural Language Processing | NLP |
| Language Model | Groq / configured LLM |
| Embedding Model | Sentence Transformers |
| Vector Search | FAISS |
| Document Processing | PDF processing libraries |
| Voice Processing | Speech-to-text libraries |
| Dataset Format | Excel, CSV |
| Development Tools | VS Code, Git, GitHub |

## 🗃️ Dataset and Data Fusion

The project uses career-related datasets for resume analysis, career insights, and data exploration.

The project maintains two main dataset categories:

**1. Main Dataset**

The original career dataset used as the base source of career-related information.

**2. Fusion Dataset**

The fusion dataset contains 750 records and 27 columns. It is used for combined career data analysis and visualization.

**Fusion Dataset File:**

`career_fusion_datasets_750_records.xlsx`

**Excel Sheet:**

`Fused_750_Records`

The project analyses available information such as:

- Candidate and career-related attributes
- Technical and professional skills
- Educational qualifications
- Experience-related information
- Job and career attributes
- Salary-related information

The dataset is used for statistical analysis, grouping, correlation analysis, and visualizations.

## 🤖 AI and RAG Implementation

The application uses a Retrieval-Augmented Generation (RAG) approach for resume-related question answering.

The general workflow is:

1. The user uploads a resume or document.
2. Text is extracted from the uploaded document.
3. Extracted text is divided into smaller chunks.
4. Sentence Transformers generate embeddings.
5. FAISS stores and searches vector representations.
6. Relevant information is retrieved based on the user's question.
7. Retrieved information is passed to the configured language model.
8. The model generates a response using the available context.

**Main Components:**

- Large Language Model (LLM)
- Sentence Transformers
- FAISS Vector Search
- Text Chunking
- Semantic Similarity Search
- Streamlit Interface

## 🔌 External Integrations

The project includes components for:

- **Groq API:** Provides access to the configured language model.
- **Sentence Transformers:** Generates embeddings from text.
- **FAISS:** Supports similarity-based vector search.
- **PDF Processing:** Extracts information from uploaded documents.
- **Speech Processing:** Supports voice-based interaction.

Only integrations configured and implemented in the submitted source code should be considered active.

## 📁 Folder Structure

```text
MC2535_Shravani_Lonkar/
│
├── README.md
│
├── AI_Career_Assistant_EDA/
│   ├── EDA.py
│   └── graphs/
│       ├── missing_values.png
│       ├── correlation_heatmap.png
│       ├── pairplot.png
│       └── histogram_Expected_Salary_LPA.png
│
├── AI_Career_Assistant_application_code/
│   ├── app.py
│   ├── config.py
│   ├── core.py
│   ├── utils.py
│   └── requirements.txt
│
├── AI_Career_Assistant_dashboard/
│   ├── views/
│   ├── assets/
│   ├── style.css
│   └── theme.py
│
├── AI_Career_Assistant_documents/
│   ├── document_processor.py
│   ├── pdf_loader.py
│   ├── file_handler.py
│   ├── resume_analyzer.py
│   ├── interview_generator.py
│   ├── image_loader.py
│   └── speech_to_text.py
│
├── AI_Career_Assistant_main_dataset/
│   └── original_main_dataset.xlsx
│
├── AI_Career_Assistant_fusion_dataset/
│   ├── career_fusion_datasets_750_records.xlsx
│   └── fusion_analytics/
│       ├── main.py
│       ├── data_generator.py
│       ├── data_cleaning.py
│       ├── statistical_analysis.py
│       ├── visualization.py
│       ├── correlation_analysis.py
│       └── category_analysis.py
│
├── AI_Career_Assistant_llm/
│   ├── chatbot.py
│   ├── llm.py
│   ├── embeddings.py
│   ├── vector_store.py
│   └── text_splitter.py
│
└── Application_Screenshots/
    ├── 01-dashboard-overview.png
    ├── 08-upload-analyze.png
    ├── 09-resume-report.png
    ├── 10-interview-prep.png
    ├── 13-job-recommendations.png
    ├── 14-skills-lab-demand-supply.png
    ├── 17-salary-market.png
    └── 19-data-explorer.png
```

*Note: The folder structure above represents the organised submission. Replace example filenames with your actual filenames. Keep all source files in locations that match the application's import paths.*

## ⚙️ Installation and Setup

Run the following commands from the folder containing the main `app.py` file.

**1. Create a virtual environment**

```bash
python -m venv venv
```

**2. Activate the virtual environment**

Windows Command Prompt:

```bash
venv\Scripts\activate
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure API credentials**

Configure the required Groq API key using the exact variable name expected by the project configuration.

**5. Run the application**

```bash
streamlit run app.py
```

Open the local address displayed in the terminal, usually:

`http://localhost:8501`

## 🔐 API Credentials and Security

- Never upload API keys, passwords, tokens, or `.env` files to a public GitHub repository.
- Store API credentials securely.
- Add secret files and temporary files to `.gitignore`.
- Do not upload personal resumes or private user documents.

## 🛠️ Troubleshooting

**Dataset not found:** Check that the dataset is present in the expected folder and that the path in the code is correct.

**Module not found:** Activate the virtual environment and install dependencies using `pip install -r requirements.txt`.

**Groq API error:** Verify that the API key is configured correctly and that the configured model is available.

**FAISS or embedding error:** Check that the required packages are installed and that the vector store path is accessible.

**Port already in use:** Run the application on another port:

```bash
streamlit run app.py --server.port 8502
```

## 👩‍💻 Author

**Shravani Dilip Lonkar**  
Roll Number: MC2535  
Course: Master of Computer Applications (MCA)  
University: SNDT Women's University  

**GitHub:** Shravani Lonkar

---

*AI Career Assistant — Making career exploration, resume analysis, and interview preparation smarter through data and AI.*
