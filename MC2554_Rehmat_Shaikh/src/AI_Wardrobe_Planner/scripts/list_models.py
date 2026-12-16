from google import genai
from dotenv import load_dotenv
import os

load_dotenv()

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

for model in client.models.list():
    # Only show models that support generate_content
    if hasattr(model, "supported_actions") and "generateContent" in model.supported_actions:
        print(model.name)