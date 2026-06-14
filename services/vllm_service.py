# pyrefly: ignore [missing-import]
from langchain_openai import ChatOOpenAI
from config.settings import get_settings

settings = get_settings()

def get_llm():
    return ChatOOpenAI(
        model = settings.vllm_model,
        base_url = settings.vllm_base_url,
        api_key = "abc-123",
        temperature = 0
    )