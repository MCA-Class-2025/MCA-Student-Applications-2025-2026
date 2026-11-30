from abc import ABC, abstractmethod
import json

class LLMProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str: ...

class GeminiProvider(LLMProvider):
    def __init__(self, api_key: str, model: str):
        from langchain_google_genai import ChatGoogleGenerativeAI
        self.llm=ChatGoogleGenerativeAI(model=model, google_api_key=api_key, temperature=0.2)
    def generate(self, prompt: str) -> str:
        return self.llm.invoke(prompt).content

class NullProvider(LLMProvider):
    def generate(self, prompt: str) -> str:
        return 'Gemini is not configured. Add GEMINI_API_KEY to .env to enable the AI assistant.'

def build_provider(api_key: str, model: str):
    return GeminiProvider(api_key, model) if api_key else NullProvider()
