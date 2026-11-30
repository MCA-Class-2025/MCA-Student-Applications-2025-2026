# AI Career Assistant

**Author:** Shravani Dilip Lonkar  
**Roll Number:** MC2535  
**Programme:** MCA, SNDT Women's University

## Project overview
AI Career Assistant is a Streamlit-based career support application. The project includes resume analysis, interview preparation, resume chat, voice assistance, job recommendations, skills analysis, salary/market information, and data exploration.

## Submission modules
- `AI_Career_Assistant_EDA` – Exploratory Data Analysis work.
- `AI_Career_Assistant_application_code` – Main application entry point and shared application modules.
- `AI_Career_Assistant_dashboard` – Streamlit theme, styles, views, assets, and configuration.
- `AI_Career_Assistant_documents` – Resume, PDF, image, and speech/document processing modules.
- `AI_Career_Assistant_fusion_dataset` – Career Fusion dataset and related data/fusion code.
- `AI_Career_Assistant_llm` – LLM, chatbot, embeddings, vector store, and text-splitting modules.
- `screenshots` – Screenshots of the running application.

## Setup
1. Install Python.
2. Install the packages listed in `AI_Career_Assistant_application_code/requirements.txt`.
3. Add any required API credentials locally using environment variables or a local `.env` file. Never commit secrets.
4. Run the Streamlit application from the project root using the appropriate entry point, for example:
   `streamlit run AI_Career_Assistant_application_code/app.py`

## Important submission notes
- The source-code files in this scaffold are placeholders. Paste your actual existing code into them.
- Copy the complete contents of your existing `views`, `assets`, and `.streamlit` folders into the matching dashboard folders.
- Put your real `career_fusion_datasets_750_records.xlsx` workbook in the fusion dataset folder. The accompanying `.README.txt` is only a reminder, not a dataset.
- Add your actual EDA notebook/scripts and exported graphs to the EDA folder.
- Add genuine application screenshots to `screenshots`.
- Preserve any additional source files required by imports. Update import paths after splitting files into folders, and test the app before pushing.
- Do not upload `venv`, `__pycache__`, temporary files, personal resumes, API keys, or passwords.
