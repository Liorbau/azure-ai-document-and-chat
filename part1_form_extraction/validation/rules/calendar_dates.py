"""Every date on the form is a complete, real calendar date that is not in the future."""

from datetime import date

from part1_form_extraction.extraction.form_fields import parse_form_date
from part1_form_extraction.validation.rules.per_field import errors_on_each_field
from part1_form_extraction.validation.schemas import FieldIssue

FIELDS = ("dateOfBirth", "dateOfInjury", "formFillingDate", "formReceiptDateAtClinic")


def issues(fields: dict[str, str]) -> list[FieldIssue]:
    return errors_on_each_field(fields, FIELDS, _problem)


def _problem(date_text: str) -> str | None:
    parsed_date = parse_form_date(date_text)
    if parsed_date is None:
        return "Not a complete, real calendar date."
    if parsed_date > date.today():
        return "The date is in the future."
    return None
