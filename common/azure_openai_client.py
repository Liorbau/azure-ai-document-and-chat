"""The Azure OpenAI clients both parts share: sync for the form pipeline, async for the chatbot."""

from functools import lru_cache

from openai import AsyncAzureOpenAI, AzureOpenAI

from common.settings import get_settings

REQUEST_TIMEOUT_SECONDS = 90
MAX_RETRIES = 3


@lru_cache
def azure_openai_client() -> AzureOpenAI:
    return AzureOpenAI(**_connection_options())


@lru_cache
def async_azure_openai_client() -> AsyncAzureOpenAI:
    return AsyncAzureOpenAI(**_connection_options())


def _connection_options() -> dict[str, object]:
    settings = get_settings()
    return {
        "azure_endpoint": settings.azure_openai_endpoint,
        "api_key": settings.azure_openai_key.get_secret_value(),
        "api_version": settings.azure_openai_api_version,
        "timeout": REQUEST_TIMEOUT_SECONDS,
        "max_retries": MAX_RETRIES,
    }
