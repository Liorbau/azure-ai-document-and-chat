"""Tests for one chat turn: the phase switch, the confirmation guard and the Q&A prompt."""

import asyncio

import pytest

from part2_medical_chatbot.chat import service
from part2_medical_chatbot.chat.schemas import ChatMessage, ChatRequest, CollectionTurn
from part2_medical_chatbot.profile.schemas import MemberProfile

COMPLETE_PROFILE = MemberProfile(
    first_name="Noa",
    last_name="Levi",
    id_number="123456782",
    gender="נקבה",
    age=34,
    hmo_name="מכבי",
    hmo_card_number="123456789",
    membership_tier="זהב",
)
BAD_ID_PROFILE = COMPLETE_PROFILE.model_copy(update={"id_number": "123456789"})


def _request(profile: MemberProfile, user_confirmed: bool = False) -> ChatRequest:
    return ChatRequest(
        profile=profile,
        user_confirmed=user_confirmed,
        history=[ChatMessage(role="user", content="yes, all correct")],
    )


def _fake_collection(turns: list[CollectionTurn], calls: list[list[dict]]):
    async def complete_into_schema(messages, schema):
        calls.append(messages)
        return turns[len(calls) - 1]

    return complete_into_schema


def test_unconfirmed_turn_stays_in_collection(monkeypatch: pytest.MonkeyPatch):
    turn = CollectionTurn(reply="What is your age?", profile=MemberProfile(), user_confirmed=False)
    monkeypatch.setattr(service, "complete_into_schema", _fake_collection([turn], []))

    reply = asyncio.run(service.answer(_request(MemberProfile())))

    assert reply.phase == "collection"
    assert reply.reply == "What is your age?"


def test_confirmed_valid_profile_moves_to_qa(monkeypatch: pytest.MonkeyPatch):
    turn = CollectionTurn(reply="Thanks, ask away", profile=COMPLETE_PROFILE, user_confirmed=True)
    monkeypatch.setattr(service, "complete_into_schema", _fake_collection([turn], []))

    reply = asyncio.run(service.answer(_request(COMPLETE_PROFILE)))

    assert reply.phase == "qa"
    assert reply.user_confirmed is True


def test_model_confirming_an_invalid_id_is_asked_again_and_stays_in_collection(
    monkeypatch: pytest.MonkeyPatch,
):
    first = CollectionTurn(reply="Thanks, ask away", profile=BAD_ID_PROFILE, user_confirmed=True)
    second = CollectionTurn(reply="That ID is invalid", profile=BAD_ID_PROFILE, user_confirmed=True)
    calls: list[list[dict]] = []
    monkeypatch.setattr(service, "complete_into_schema", _fake_collection([first, second], calls))

    reply = asyncio.run(service.answer(_request(MemberProfile())))

    assert len(calls) == 2
    assert "check digit" in calls[1][0]["content"]
    assert reply.reply == "That ID is invalid"
    assert reply.phase == "collection"
    assert reply.profile.id_number is None


def test_client_claiming_confirmation_with_an_invalid_profile_is_sent_back_to_collection(
    monkeypatch: pytest.MonkeyPatch,
):
    turn = CollectionTurn(reply="Please fix your ID", profile=BAD_ID_PROFILE, user_confirmed=False)
    monkeypatch.setattr(service, "complete_into_schema", _fake_collection([turn, turn], []))

    reply = asyncio.run(service.answer(_request(BAD_ID_PROFILE, user_confirmed=True)))

    assert reply.phase == "collection"


def test_qa_prompt_holds_the_knowledge_base_then_the_member(monkeypatch: pytest.MonkeyPatch):
    calls: list[list[dict]] = []

    async def complete_text(messages):
        calls.append(messages)
        return "Source: optometry_services"

    monkeypatch.setattr(service, "complete_text", complete_text)

    reply = asyncio.run(service.answer(_request(COMPLETE_PROFILE, user_confirmed=True)))

    knowledge, member = calls[0][0]["content"], calls[0][1]["content"]
    assert reply.phase == "qa"
    assert '<document id="optometry_services"' in knowledge
    assert "HMO מכבי" in member and "tier זהב" in member


def test_overlapping_turns_keep_each_member_separate(monkeypatch: pytest.MonkeyPatch):
    async def complete_text(messages):
        await asyncio.sleep(0.01)
        return messages[1]["content"]

    monkeypatch.setattr(service, "complete_text", complete_text)
    dana = COMPLETE_PROFILE.model_copy(update={"first_name": "Dana", "hmo_name": "כללית"})

    async def both_at_once():
        return await asyncio.gather(
            service.answer(_request(COMPLETE_PROFILE, user_confirmed=True)),
            service.answer(_request(dana, user_confirmed=True)),
        )

    noa_reply, dana_reply = asyncio.run(both_at_once())

    assert "Noa" in noa_reply.reply and "מכבי" in noa_reply.reply
    assert "Dana" in dana_reply.reply and "כללית" in dana_reply.reply


def test_answer_failing_the_source_check_is_asked_again_once(monkeypatch: pytest.MonkeyPatch):
    answers = iter(
        ["You get 99% off.\nSource: dentel_services", "Free twice a year.\nSource: dentel_services"]
    )
    calls: list[list[dict]] = []

    async def complete_text(messages):
        calls.append(messages)
        return next(answers)

    monkeypatch.setattr(service, "complete_text", complete_text)

    reply = asyncio.run(service.answer(_request(COMPLETE_PROFILE, user_confirmed=True)))

    assert len(calls) == 2
    assert "99" in calls[1][-1]["content"]
    assert reply.reply.startswith("Free twice a year")
    assert reply.unverified == []
