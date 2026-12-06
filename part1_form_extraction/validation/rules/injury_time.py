"""The time of injury is a 24-hour time, HH:MM."""

import re

from part1_form_extraction.validation.rules.per_field import errors_on_each_field
from part1_form_extraction.validation.schemas import FieldIssue

FIELDS = ("timeOfInjury",)
TIME_PATTERN = re.compile(r"([01]\d|2[0-3]):[0-5]\d")


def issues(fields: dict[str, str]) -> list[FieldIssue]:
    return errors_on_each_field(fields, FIELDS, _problem)


def _problem(time_text: str) -> str | None:
    return None if TIME_PATTERN.fullmatch(time_text) else "Not a valid 24-hour time (HH:MM)."
