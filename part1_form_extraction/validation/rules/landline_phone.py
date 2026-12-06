"""An Israeli landline has 9 digits with an area code, or 10 digits starting 07 (VoIP)."""

import re

from part1_form_extraction.validation.rules.per_field import errors_on_each_field
from part1_form_extraction.validation.schemas import FieldIssue

FIELDS = ("landlinePhone",)
LANDLINE_PATTERN = re.compile(r"0[23489]\d{7}|07\d{8}")


def issues(fields: dict[str, str]) -> list[FieldIssue]:
    return errors_on_each_field(fields, FIELDS, _problem)


def _problem(phone: str) -> str | None:
    if LANDLINE_PATTERN.fullmatch(phone):
        return None
    return "A landline has 9 digits starting 02, 03, 04, 08 or 09, or 10 digits starting 07."
