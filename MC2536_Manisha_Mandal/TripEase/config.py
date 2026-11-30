import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    gemini_api_key: str = os.getenv('GEMINI_API_KEY', '')
    openweather_api_key: str = os.getenv('OPENWEATHER_API_KEY', '')
    opentripmap_api_key: str = os.getenv('OPENTRIPMAP_API_KEY', '')
    geoapify_api_key: str = os.getenv('GEOAPIFY_API_KEY', '')
    ticketmaster_api_key: str = os.getenv('TICKETMASTER_API_KEY', '')
    dataset_path: str = os.getenv('TRIPEASE_DATASET_PATH', 'data/final_dataset.csv')
    gemini_model: str = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')
    embedding_model: str = os.getenv('GEMINI_EMBEDDING_MODEL', 'models/gemini-embedding-001')
    request_timeout: int = int(os.getenv('REQUEST_TIMEOUT', '20'))

settings = Settings()
