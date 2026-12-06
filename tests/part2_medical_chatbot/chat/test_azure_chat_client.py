"""Tests for turning Azure OpenAI failures into the chatbot's own errors."""

import httpx
from openai import APIConnectionError, BadRequestError, RateLimitError

from part2_medical_chatbot.chat.azure_chat_client import failure_for
from part2_medical_chatbot.errors import ModelAnswerError, ModelBusyError, ModelUnavailableError

AZURE_REQUEST = httpx.Request("POST", "https://example.openai.azure.com/chat")


def test_rate_limit_is_reported_as_busy():
    rate_limit = RateLimitError(
        "Rate limit reached", response=httpx.Response(429, request=AZURE_REQUEST), body=None
    )

    failure = failure_for(rate_limit)

    assert isinstance(failure, ModelBusyError)
    assert "busy" in str(failure)


def test_connection_failure_is_reported_as_unavailable():
    failure = failure_for(APIConnectionError(request=AZURE_REQUEST))

    assert isinstance(failure, ModelUnavailableError)


def test_content_filter_rejection_asks_to_rephrase():
    rejected = BadRequestError(
        "content_filter", response=httpx.Response(400, request=AZURE_REQUEST), body=None
    )

    failure = failure_for(rejected)

    assert isinstance(failure, ModelAnswerError)
    assert "rephrase" in str(failure)
