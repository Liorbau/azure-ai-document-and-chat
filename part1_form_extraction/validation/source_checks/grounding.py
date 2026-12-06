"""Checks each value against the OCR: was it read from the text, and was the OCR sure of it."""

from part1_form_extraction.ocr.schemas import OcrResult
from part1_form_extraction.validation.schemas import FieldIssue, FieldStatus
from part1_form_extraction.validation.source_checks.source_words import (
    is_in_ocr_text,
    words_of_value,
)

NOT_IN_OCR_TEXT = (
    "Not found in the OCR text: GPT read it from the image or inferred it. Please verify."
)
UNCERTAIN_OCR = "The OCR was unsure about this text. Please verify."


def grounding_issues(fields: dict[str, str], ocr_result: OcrResult) -> list[FieldIssue]:
    issues = []
    for field, value in fields.items():
        message = _source_problem(value, ocr_result) if value else None
        if message:
            issues.append(FieldIssue(field=field, status=FieldStatus.WARNING, message=message))
    return issues


def _source_problem(value: str, ocr_result: OcrResult) -> str | None:
    if not is_in_ocr_text(value, ocr_result):
        return NOT_IN_OCR_TEXT
    if any(word.is_uncertain for word in words_of_value(value, ocr_result)):
        return UNCERTAIN_OCR
    return None
