from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    vllm_base_url : str
    vllm_model : str

    log_level : str = "INFO"

    class Config:
        env_file = ".env"

@lru_cache
def get_settings()-> Settings:
    return Settings()

#settings = get_settings()
