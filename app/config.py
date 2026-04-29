from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    openai_api_key: str = ""
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"
    vllm_base_url: str = "http://192.168.10.7:8000/v1"
    vllm_model: str = "chandra-ocr-v1"
    llm_provider: str = "vllm"  # "openai" | "ollama" | "vllm"
    max_file_size_mb: int = 10
    app_env: str = "development"

    model_config = {"env_file": ".env", "extra": "ignore"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
