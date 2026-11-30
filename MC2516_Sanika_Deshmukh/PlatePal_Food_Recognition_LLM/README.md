# 🍽️ PlatePal — AI Food & Nutrition Assistant

PlatePal is an AI-powered food recognition and nutrition assistant built using **Google Gemini, Python, and Streamlit**.

It allows users to upload food images, receive AI-generated food analysis, and interact with the application through text and voice.

## Features

- **Food Image Recognition:** Upload a food photograph to identify the dish, cuisine, ingredients, and estimated nutritional information.
- **AI Chat Assistant:** Ask follow-up questions about food, nutrition, ingredients, and recipes.
- **Conversation History:** Maintains conversation history during application usage.
- **Speech Input:** Supports voice-based interaction.
- **Text-to-Speech:** Converts assistant responses into audio using gTTS.
- **Multilingual Support:** Allows users to select their preferred response language.
- **RAG Integration:** Uses a local vector store to retrieve relevant information from previous food analyses.
- **Data Export:** Exports session information into CSV and formatted Excel files.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | User interface |
| Google Gemini API | AI-based food recognition and responses |
| FastAPI | Backend API |
| gTTS | Text-to-speech |
| Pillow | Image processing |
| NumPy | Numerical operations |
| OpenPyXL | Excel file generation |
| JSON | Conversation history and vector-store storage |

## 1. Prerequisites

- Python 3.10 or later
- VS Code or another Python IDE
- Internet connection
- Google Gemini API key
- Microphone permission for voice input

## 2. Installation and Setup

Open the project directory in VS Code and navigate to the LLM application folder.

```bash
cd PlatePal_Food_Recognition_LLM
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## 3. Environment Configuration

Create a `.env` file using the provided example:

```bash
cp .env.example .env
```

On Windows Command Prompt:

```cmd
copy .env.example .env
```

Open `.env` and enter the API credentials required by the application.

**Important:** Never upload your actual `.env` file or API credentials to GitHub.

## 4. Run the Application

From inside the `PlatePal_Food_Recognition_LLM` directory, execute:

```bash
streamlit run app.py
```

The application will open in your browser, normally at:

`http://localhost:8501`

## 5. Run the Backend API

The project also includes a FastAPI backend.

From the same directory, execute:

```bash
uvicorn api:app --reload
```

The API documentation is normally available at:

`http://127.0.0.1:8000/docs`

## 6. How to Use

1. Open the PlatePal application.
2. Configure the required API credentials.
3. Upload a photograph of a food item.
4. Start the food analysis.
5. Review the generated food and nutrition information.
6. Ask follow-up questions using the chat interface.
7. Use voice interaction when required.
8. Export the session information into CSV or Excel format.

## 7. Project Structure

```text
PlatePal_Food_Recognition_LLM/
│
├── RAG/
│   └── rag_vector_store.json
│
├── utils/
│   ├── __init__.py
│   ├── csv_utils.py
│   ├── food_apis.py
│   ├── gemini_utils.py
│   ├── history_utils.py
│   ├── rag_utils.py
│   ├── speech_utils.py
│   └── xlsx_utils.py
│
├── app.py
├── api.py
├── chat_history.json
├── requirements.txt
├── .env.example
└── README.md
```

## 8. AI Model Configuration

The application uses Google Gemini models for AI-powered image analysis and conversational responses.

The configured model options and default selection are maintained in:

`utils/gemini_utils.py`

Model availability and API quotas may change. Refer to Google's official documentation before changing model configurations.

## 9. External Services

The application integrates with external services and APIs for additional information and functionality.

These may include:

- Google Gemini API
- TheMealDB
- OpenWeatherMap
- ExchangeRate API
- Open Food Facts
- Wikipedia

Some features require their respective API credentials or an internet connection.

## 10. Troubleshooting

- **API authentication error:** Verify the API key and environment configuration.
- **Model unavailable:** Check Google's current Gemini model documentation and update the configured model.
- **Dependency errors:** Activate the virtual environment and reinstall packages using `pip install -r requirements.txt`.
- **Voice input issues:** Check microphone permissions and internet connectivity.
- **Export errors:** Verify that the required Python dependencies are installed.

## Conclusion

PlatePal combines AI-based food recognition, conversational interaction, nutrition information, voice capabilities, and data export functionality in a single application.

It demonstrates the integration of Large Language Models, external APIs, retrieval-based functionality, and Python web application development.