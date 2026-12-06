"""Sends chat requests to Azure OpenAI and parses the reply into a given schema."""

from openai import OpenAIError
from pydantic import BaseModel

from common.azure_openai_client import azure_openai_client
from common.settings import get_settings
from part1_form_extraction.errors import ExtractionFailedError, ExtractionRefusedError


def complete_into_schema[Schema: BaseModel](messages: list[dict], schema: type[Schema]) -> Schema:
    try:
        completion = azure_openai_client().chat.completions.parse(
            model=get_settings().extraction_model_deployment,
            messages=messages,
            response_format=schema,
            temperature=0,
        )
    except OpenAIError as error:
        raise ExtractionFailedError("The language model could not be reached.") from error
    reply = completion.choices[0].message
    if reply.refusal:
        raise ExtractionRefusedError(f"The language model declined the form: {reply.refusal}")
    if reply.parsed is None:
        raise ExtractionFailedError("The language model's answer could not be read.")
    return reply.parsed
