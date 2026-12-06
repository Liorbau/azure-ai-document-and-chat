"""HTTP only: POST /chat reads the validated request and returns the service's reply."""

from fastapi import APIRouter

from part2_medical_chatbot.chat.schemas import ChatReply, ChatRequest
from part2_medical_chatbot.chat.service import answer

router = APIRouter()


@router.post("/chat")
async def chat(request: ChatRequest) -> ChatReply:
    return await answer(request)
