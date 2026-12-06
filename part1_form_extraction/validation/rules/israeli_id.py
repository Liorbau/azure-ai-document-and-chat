"""An Israeli ID has 9 digits, a valid check digit, and is not all zeros."""

import re

from common.israeli_id import has_valid_check_digit
from part1_form_extraction.validation.rules.per_field import errors_on_each_field
from part1_form_extraction.validation.schemas import FieldIssue

FIELDS = ("idNumber",)
ID_PATTERN = re.compile(r"\d{9}")


def issues(fields: dict[str, str]) -> list[FieldIssue]:
    return errors_on_each_field(fields, FIELDS, _problem)


def _problem(id_number: str) -> str | None:
    if not ID_PATTERN.fullmatch(id_number):
        return "An Israeli ID has exactly 9 digits."
    if not int(id_number):
        return "An ID of all zeros is not a real ID."
    if not has_valid_check_digit(id_number):
        return "The ID's check digit does not match its other digits."
    return None
