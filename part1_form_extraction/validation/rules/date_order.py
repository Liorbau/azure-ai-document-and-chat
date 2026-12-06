"""The form's dates follow each other: birth, injury, filling, then receipt at the clinic."""

from part1_form_extraction.extraction.form_fields import parse_form_date
from part1_form_extraction.validation.schemas import FieldIssue, FieldStatus

DATES_IN_ORDER = (
    ("dateOfBirth", "dateOfInjury", FieldStatus.ERROR, "The injury date is before the birth date."),
    (
        "dateOfInjury",
        "formFillingDate",
        FieldStatus.ERROR,
        "The form was filled before the injury date.",
    ),
    (
        "formFillingDate",
        "formReceiptDateAtClinic",
        FieldStatus.WARNING,
        "The clinic received the form before it was filled. One of the two dates may be wrong.",
    ),
)


def issues(fields: dict[str, str]) -> list[FieldIssue]:
    found_issues = []
    for earlier_field, later_field, status, message in DATES_IN_ORDER:
        earlier_date = parse_form_date(fields.get(earlier_field, ""))
        later_date = parse_form_date(fields.get(later_field, ""))
        if earlier_date and later_date and later_date < earlier_date:
            found_issues.append(FieldIssue(field=later_field, status=status, message=message))
    return found_issues
