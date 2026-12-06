"""The UI's only link to the chatbot service: sends one turn and returns the reply."""

import os

import httpx

from part2_medical_chatbot.chat.schemas import ChatReply, ChatRequest

API_URL = os.environ.get("CHATBOT_API_URL", "http://localhost:8000")
TIMEOUT_SECONDS = 120
UNREACHABLE = "The chatbot service is not reachable. Is it running?"


class ChatServiceError(Exception):
    """The turn failed. The message can be shown to the user as is."""


def post_turn(request: ChatRequest) -> ChatReply:
    try:
        response = httpx.post(f"{API_URL}/chat", json=request.model_dump(), timeout=TIMEOUT_SECONDS)
    except httpx.HTTPError as error:
        raise ChatServiceError(UNREACHABLE) from error
    if response.is_error:
        raise ChatServiceError(_error_message(response))
    return ChatReply.model_validate(response.json())


def _error_message(response: httpx.Response) -> str:
    try:
        return response.json()["error"]["message"]
    except (ValueError, KeyError):
        return f"The chatbot service failed with status {response.status_code}."
