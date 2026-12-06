"""Runs a one-field check on each named field, skipping empty ones (they are reported as missing)."""

from collections.abc import Callable

from part1_form_extraction.validation.schemas import FieldIssue, FieldStatus


def errors_on_each_field(
    fields: dict[str, str],
    field_names: tuple[str, ...],
    find_problem: Callable[[str], str | None],
) -> list[FieldIssue]:
    issues = []
    for field in field_names:
        value = fields.get(field, "")
        problem = find_problem(value) if value else None
        if problem:
            issues.append(FieldIssue(field=field, status=FieldStatus.ERROR, message=problem))
    return issues
