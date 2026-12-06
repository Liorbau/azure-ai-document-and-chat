"""The stateless chatbot service: uvicorn part2_medical_chatbot.api:app"""

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from part2_medical_chatbot.chat.router import router as chat_router
from part2_medical_chatbot.errors import (
    ChatbotError,
    chatbot_error_response,
    invalid_request_response,
    unexpected_error_response,
)
from part2_medical_chatbot.request_logging import configure_logging, log_request

configure_logging()
app = FastAPI(title="Medical services chatbot")
app.include_router(chat_router)
app.middleware("http")(log_request)
app.add_exception_handler(ChatbotError, chatbot_error_response)
app.add_exception_handler(RequestValidationError, invalid_request_response)
app.add_exception_handler(Exception, unexpected_error_response)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
