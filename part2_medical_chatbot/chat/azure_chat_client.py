"""The only Part 2 code that calls Azure OpenAI: a plain reply, or a reply parsed into a schema."""

import logging
import time

from openai import BadRequestError, OpenAIError, RateLimitError
from openai.types.chat import ChatCompletion
from pydantic import BaseModel

from common.azure_openai_client import async_azure_openai_client
from common.settings import get_settings
from part2_medical_chatbot.errors import (
    ChatbotError,
    ModelAnswerError,
    ModelBusyError,
    ModelUnavailableError,
)

TEMPERATURE = 0
UNAVAILABLE = "The language model could not be reached. Please try again."
BUSY = "The service is busy right now. Please try again in a minute."
REFUSED = "The language model could not answer this message. Please rephrase it."

logger = logging.getLogger("chatbot.model")


async def complete_text(messages: list[dict]) -> str:
    started_at = time.monotonic()
    try:
        completion = await async_azure_openai_client().chat.completions.create(
            model=get_settings().chatbot_model_deployment,
            messages=messages,
            temperature=TEMPERATURE,
        )
    except OpenAIError as error:
        raise failure_for(error) from error
    _log_usage(completion, started_at)
    content = completion.choices[0].message.content
    if not content:
        raise ModelAnswerError("The language model returned an empty answer.")
    return content


async def complete_into_schema[Schema: BaseModel](
    messages: list[dict], schema: type[Schema]
) -> Schema:
    started_at = time.monotonic()
    try:
        completion = await async_azure_openai_client().chat.completions.parse(
            model=get_settings().chatbot_model_deployment,
            messages=messages,
            response_format=schema,
            temperature=TEMPERATURE,
        )
    except OpenAIError as error:
        raise failure_for(error) from error
    _log_usage(completion, started_at)
    reply = completion.choices[0].message
    if reply.refusal or reply.parsed is None:
        raise ModelAnswerError("The language model's answer could not be read.")
    return reply.parsed


def failure_for(error: OpenAIError) -> ChatbotError:
    """429 is the token quota (busy). 400 is a rejected message, such as Azure's content filter."""
    logger.error("model_call failed error=%s", type(error).__name__)
    if isinstance(error, RateLimitError):
        return ModelBusyError(BUSY)
    if isinstance(error, BadRequestError):
        return ModelAnswerError(REFUSED)
    return ModelUnavailableError(UNAVAILABLE)


def _log_usage(completion: ChatCompletion, started_at: float) -> float:
    elapsed_ms = (time.monotonic() - started_at) * 1000
    usage = completion.usage
    logger.info(
        "model_call ok duration_ms=%d prompt_tokens=%s cached_tokens=%s completion_tokens=%s",
        elapsed_ms,
        usage.prompt_tokens,
        usage.prompt_tokens_details.cached_tokens if usage.prompt_tokens_details else 0,
        usage.completion_tokens,
    )
    return elapsed_ms
