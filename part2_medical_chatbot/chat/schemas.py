"""The POST /chat contract and the shape of a collection turn the model returns."""

from typing import Literal, Self

from pydantic import BaseModel, Field, model_validator

from part2_medical_chatbot.profile.schemas import MemberProfile

MAX_HISTORY_MESSAGES = 60
MAX_MESSAGE_CHARACTERS = 4000

Phase = Literal["collection", "qa"]


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=MAX_MESSAGE_CHARACTERS)


class ChatRequest(BaseModel):
    profile: MemberProfile = MemberProfile()
    user_confirmed: bool = False
    history: list[ChatMessage] = Field(min_length=1, max_length=MAX_HISTORY_MESSAGES)

    @model_validator(mode="after")
    def history_ends_with_the_user(self) -> Self:
        if self.history[-1].role != "user":
            raise ValueError("The last message in history must be the user's.")
        return self


class ChatReply(BaseModel):
    reply: str
    phase: Phase
    profile: MemberProfile
    user_confirmed: bool
    unverified: list[str] = []


class CollectionTurn(BaseModel):
    reply: str
    profile: MemberProfile
    user_confirmed: bool
