"""Runs every check on an extracted form and gives each field its worst status and all reasons."""

from part1_form_extraction.extraction.form_fields import form_fields
from part1_form_extraction.extraction.schemas import ExtractedForm
from part1_form_extraction.ocr.schemas import OcrResult
from part1_form_extraction.validation.rules import ALL_RULES
from part1_form_extraction.validation.schemas import FieldIssue, FieldReport, FieldStatus
from part1_form_extraction.validation.source_checks.checkbox_agreement import checkbox_issues
from part1_form_extraction.validation.source_checks.grounding import grounding_issues

SEVERITY_ORDER = (FieldStatus.OK, FieldStatus.MISSING, FieldStatus.WARNING, FieldStatus.ERROR)


def validate_form(form: ExtractedForm, ocr_result: OcrResult) -> list[FieldReport]:
    fields = form_fields(form)
    issues = [issue for rule in ALL_RULES for issue in rule.issues(fields)]
    issues += grounding_issues(fields, ocr_result) + checkbox_issues(fields, ocr_result)
    return [_field_report(field, value, issues) for field, value in fields.items()]


def _field_report(field: str, value: str, issues: list[FieldIssue]) -> FieldReport:
    field_issues = [issue for issue in issues if issue.field == field]
    base_status = FieldStatus.OK if value else FieldStatus.MISSING
    return FieldReport(
        field=field,
        value=value,
        status=max(
            [base_status, *(issue.status for issue in field_issues)],
            key=SEVERITY_ORDER.index,
        ),
        messages=[issue.message for issue in field_issues],
    )
