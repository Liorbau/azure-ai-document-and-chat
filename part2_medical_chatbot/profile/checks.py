"""Checks a member profile, clears invalid values and lists the fields still missing."""

import re
from dataclasses import dataclass

from common.israeli_id import has_valid_check_digit
from part2_medical_chatbot.profile.schemas import MemberProfile

NAME_PATTERN = re.compile(r"[A-Za-z\u0590-\u05FF][A-Za-z\u0590-\u05FF' \-]{0,49}")
NINE_DIGITS = re.compile(r"\d{9}")
MIN_AGE = 0
MAX_AGE = 120


@dataclass(frozen=True)
class FieldProblem:
    field: str
    message: str


@dataclass(frozen=True)
class CheckedMember:
    profile: MemberProfile
    problems: tuple[FieldProblem, ...]
    missing_fields: tuple[str, ...]


def check_member(profile: MemberProfile) -> CheckedMember:
    tidy = _tidy(profile)
    problems = _problems(tidy)
    kept = tidy.model_copy(update={problem.field: None for problem in problems})
    return CheckedMember(kept, problems, _missing(tidy))


def is_complete(checked: CheckedMember) -> bool:
    return not checked.problems and not checked.missing_fields


def _tidy(profile: MemberProfile) -> MemberProfile:
    return profile.model_copy(
        update={
            "first_name": _single_spaced(profile.first_name),
            "last_name": _single_spaced(profile.last_name),
            "id_number": _without_spaces(profile.id_number),
            "hmo_card_number": _without_spaces(profile.hmo_card_number),
        }
    )


def _problems(profile: MemberProfile) -> tuple[FieldProblem, ...]:
    found = (
        ("first_name", _name_problem(profile.first_name)),
        ("last_name", _name_problem(profile.last_name)),
        ("id_number", _id_problem(profile.id_number)),
        ("age", _age_problem(profile.age)),
        ("hmo_card_number", _card_problem(profile.hmo_card_number)),
    )
    return tuple(FieldProblem(field, message) for field, message in found if message is not None)


def _missing(profile: MemberProfile) -> tuple[str, ...]:
    return tuple(field for field in MemberProfile.model_fields if getattr(profile, field) is None)


def _single_spaced(text: str | None) -> str | None:
    if text is None or not text.strip():
        return None
    return " ".join(text.split())


def _without_spaces(text: str | None) -> str | None:
    if text is None or not text.strip():
        return None
    return "".join(text.split())


def _name_problem(name: str | None) -> str | None:
    if name is None or NAME_PATTERN.fullmatch(name):
        return None
    return "A name needs letters and may not be longer than 50 characters."


def _id_problem(id_number: str | None) -> str | None:
    if id_number is None:
        return None
    if NINE_DIGITS.fullmatch(id_number) is None:
        return "An Israeli ID has exactly 9 digits."
    if int(id_number) == 0:
        return "An ID of all zeros is not a real ID."
    if not has_valid_check_digit(id_number):
        return "The ID check digit does not match the other digits."
    return None


def _age_problem(age: int | None) -> str | None:
    if age is None or MIN_AGE <= age <= MAX_AGE:
        return None
    return f"Age must be a whole number from {MIN_AGE} to {MAX_AGE}."


def _card_problem(card_number: str | None) -> str | None:
    if card_number is None or NINE_DIGITS.fullmatch(card_number):
        return None
    return "An HMO card number has exactly 9 digits."
