import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()


def get_llm(temperature: float = 0.0, model_name: str | None = None):
    model_name = model_name or os.getenv("GROQ_MODEL", "openai/gpt-oss-20b").strip()
    llm = ChatGroq(
        model=model_name,
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=temperature,
        max_retries=2,
        reasoning_effort="low" if "gpt-oss" in model_name else None,
        timeout=30,
    )
    return llm
