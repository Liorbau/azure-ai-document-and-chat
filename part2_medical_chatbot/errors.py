"""Errors the chatbot raises on purpose, the one error envelope, and the handlers that send it."""

import logging

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

INVALID_REQUEST_STATUS = 422
UNEXPECTED_ERROR_STATUS = 500

logger = logging.getLogger("chatbot.errors")


class ChatbotError(Exception):
    """Base for every expected failure. The message can be shown to the user as is."""

    status_code = 500


class KnowledgeFileError(ChatbotError):
    """A knowledge file has no h2 title, so it cannot be cited."""

    def __init__(self, file_name: str) -> None:
        super().__init__(f"Knowledge file {file_name} has no h2 title.")


class ModelUnavailableError(ChatbotError):
    """Azure OpenAI could not be reached or returned an error."""

    status_code = 503


class ModelBusyError(ChatbotError):
    """Azure OpenAI refused the call because the deployment's rate limit was reached."""

    status_code = 503


class ModelAnswerError(ChatbotError):
    """The model answered, but the answer was refused, empty or unreadable."""

    status_code = 502


async def chatbot_error_response(request: Request, error: ChatbotError) -> JSONResponse:
    logger.warning("error=%s status=%s", type(error).__name__, error.status_code)
    return _envelope(error.status_code, type(error).__name__, str(error))


async def invalid_request_response(request: Request, error: RequestValidationError) -> JSONResponse:
    problems = "; ".join(_readable(problem) for problem in error.errors())
    logger.warning("error=InvalidRequest status=%s", INVALID_REQUEST_STATUS)
    return _envelope(INVALID_REQUEST_STATUS, "InvalidRequest", problems)


async def unexpected_error_response(request: Request, error: Exception) -> JSONResponse:
    logger.exception("error=Unexpected status=%s", UNEXPECTED_ERROR_STATUS, exc_info=error)
    return _envelope(
        UNEXPECTED_ERROR_STATUS, "Unexpected", "Something went wrong. Please try again."
    )


def _envelope(status_code: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code, content={"error": {"code": code, "message": message}}
    )


def _readable(problem: dict) -> str:
    location = ".".join(str(part) for part in problem["loc"][1:])
    return f"{location}: {problem['msg']}"
