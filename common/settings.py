"""Azure endpoints, keys and model deployment names, read from the environment or the .env file."""

from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class AzureSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    document_intelligence_endpoint: str
    document_intelligence_key: SecretStr
    azure_openai_endpoint: str
    azure_openai_key: SecretStr
    azure_openai_api_version: str
    extraction_model_deployment: str
    chatbot_model_deployment: str


@lru_cache
def get_settings() -> AzureSettings:
    return AzureSettings()
