import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Settings:
    vllm_base_url: str = os.getenv("VLLM_BASE_URL", "http://localhost:8000/v1")
    vllm_api_key: str = os.getenv("VLLM_API_KEY", "EMPTY")
    vllm_model: str = os.getenv("VLLM_MODEL", "mistralai/Mistral-7B-Instruct-v0.3")
    max_agent_iterations: int = int(os.getenv("MAX_AGENT_ITERATIONS", "8"))
    temperature: float = float(os.getenv("TEMPERATURE", "0.1"))
    max_tokens: int = int(os.getenv("MAX_TOKENS", "2048"))
    noc_org_name: str = os.getenv("NOC_ORG_NAME", "TelecomCorp NOC")
    data_dir: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


settings = Settings()
