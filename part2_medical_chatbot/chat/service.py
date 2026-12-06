"""Answers one chat turn: collects and confirms the member's details, then answers questions."""

import logging
from functools import lru_cache
from pathlib import Path

from part2_medical_chatbot.chat.azure_chat_client import complete_into_schema, complete_text
from part2_medical_chatbot.chat.grounding import grounding_problems
from part2_medical_chatbot.chat.prompts import (
    COLLECTION_PROMPT,
    DOCUMENT_TEMPLATE,
    GROUNDING_RETRY_PROMPT,
    MEMBER_TEMPLATE,
    QA_PROMPT,
)
from part2_medical_chatbot.chat.schemas import ChatMessage, ChatReply, ChatRequest, CollectionTurn
from part2_medical_chatbot.knowledge.documents import ServiceDocument, load_service_documents
from part2_medical_chatbot.profile.checks import CheckedMember, check_member, is_complete

KNOWLEDGE_DIR = Path("phase2_data")
COLLECTION_ATTEMPTS = 2

logger = logging.getLogger("chatbot.chat")


async def answer(request: ChatRequest) -> ChatReply:
    checked = check_member(request.profile)
    if request.user_confirmed and is_complete(checked):
        return await _answer_question(checked, request.history)
    return await _collect_details(checked, request.history)


async def _answer_question(checked: CheckedMember, history: list[ChatMessage]) -> ChatReply:
    documents = _knowledge_base()
    member = MEMBER_TEMPLATE.format(**checked.profile.model_dump())
    messages = [
        {"role": "system", "content": QA_PROMPT.format(knowledge_base=_as_text(documents))},
        {"role": "system", "content": member},
        *_as_messages(history),
    ]
    trusted_text = member + " ".join(
        message.content for message in history if message.role == "user"
    )
    reply, problems = await _grounded_reply(messages, documents, trusted_text)
    logger.info("turn phase=qa documents=%d history=%d", len(documents), len(history))
    return ChatReply(
        reply=reply,
        phase="qa",
        profile=checked.profile,
        user_confirmed=True,
        unverified=list(problems),
    )


async def _grounded_reply(
    messages: list[dict], documents: tuple[ServiceDocument, ...], trusted_text: str
) -> tuple[str, tuple[str, ...]]:
    """An answer that fails the source check is asked again once. What still fails is reported."""
    reply = await complete_text(messages)
    problems = grounding_problems(reply, documents, trusted_text)
    if not problems:
        return reply, problems
    logger.warning("grounding_retry problems=%d", len(problems))
    retry = GROUNDING_RETRY_PROMPT.format(problems="; ".join(problems))
    reply = await complete_text(
        [*messages, {"role": "assistant", "content": reply}, {"role": "system", "content": retry}]
    )
    problems = grounding_problems(reply, documents, trusted_text)
    if problems:
        logger.warning("grounding_unresolved problems=%d", len(problems))
    return reply, problems


async def _collect_details(checked: CheckedMember, history: list[ChatMessage]) -> ChatReply:
    """A turn whose new values fail the checks is asked again once, so the reply names the problem."""
    for _ in range(COLLECTION_ATTEMPTS):
        turn = await complete_into_schema(_collection_messages(checked, history), CollectionTurn)
        new_checked = check_member(turn.profile)
        if not new_checked.problems:
            break
        logger.warning("collection_retry invalid_fields=%s", _field_names(new_checked))
        checked = new_checked
    is_confirmed = turn.user_confirmed and is_complete(new_checked)
    logger.info(
        "turn phase=collection confirmed=%s missing=%d history=%d",
        is_confirmed,
        len(new_checked.missing_fields),
        len(history),
    )
    return ChatReply(
        reply=turn.reply,
        phase="qa" if is_confirmed else "collection",
        profile=new_checked.profile,
        user_confirmed=is_confirmed,
    )


def _collection_messages(checked: CheckedMember, history: list[ChatMessage]) -> list[dict]:
    problems = [f"{problem.field}: {problem.message}" for problem in checked.problems]
    prompt = COLLECTION_PROMPT.format(
        profile=checked.profile.model_dump_json(),
        problems="; ".join(problems) or "none",
        missing=", ".join(checked.missing_fields) or "none",
    )
    return [{"role": "system", "content": prompt}, *_as_messages(history)]


def _field_names(checked: CheckedMember) -> str:
    return ",".join(problem.field for problem in checked.problems)


@lru_cache
def _knowledge_base() -> tuple[ServiceDocument, ...]:
    return load_service_documents(KNOWLEDGE_DIR)


def _as_text(documents: tuple[ServiceDocument, ...]) -> str:
    return "\n".join(
        DOCUMENT_TEMPLATE.format(id=document.id, title=document.title, text=document.text)
        for document in documents
    )


def _as_messages(history: list[ChatMessage]) -> list[dict]:
    return [message.model_dump() for message in history]
