"""An Israeli mobile number has 10 digits and starts with 05."""

import re

from part1_form_extraction.validation.rules.per_field import errors_on_each_field
from part1_form_extraction.validation.schemas import FieldIssue

FIELDS = ("mobilePhone",)
MOBILE_PATTERN = re.compile(r"05\d{8}")


def issues(fields: dict[str, str]) -> list[FieldIssue]:
    return errors_on_each_field(fields, FIELDS, _problem)


def _problem(phone: str) -> str | None:
    return None if MOBILE_PATTERN.fullmatch(phone) else "A mobile number has 10 digits starting 05."
