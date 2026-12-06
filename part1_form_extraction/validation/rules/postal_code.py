"""An Israeli postal code has 7 digits."""

import re

from part1_form_extraction.validation.rules.per_field import errors_on_each_field
from part1_form_extraction.validation.schemas import FieldIssue

FIELDS = ("address.postalCode",)
POSTAL_CODE_PATTERN = re.compile(r"\d{7}")


def issues(fields: dict[str, str]) -> list[FieldIssue]:
    return errors_on_each_field(fields, FIELDS, _problem)


def _problem(postal_code: str) -> str | None:
    return None if POSTAL_CODE_PATTERN.fullmatch(postal_code) else "A postal code has 7 digits."
