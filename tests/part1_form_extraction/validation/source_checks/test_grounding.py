"""Tests for checking extracted values against the OCR text."""

from part1_form_extraction.ocr.schemas import OcrResult, OcrWord
from part1_form_extraction.validation.source_checks.grounding import (
    NOT_IN_OCR_TEXT,
    UNCERTAIN_OCR,
    grounding_issues,
)


def _ocr_with_words(*words: tuple[str, float]) -> OcrResult:
    return OcrResult(
        markdown="",
        page_width=8.5,
        page_height=11.0,
        words=[OcrWord(text=text, confidence=confidence, polygon=[]) for text, confidence in words],
        checkboxes=[],
    )


def test_value_found_with_confident_words_has_no_issue():
    ocr_result = _ocr_with_words(("16.04.2022", 0.99))

    issues = grounding_issues({"dateOfInjury": "16/04/2022"}, ocr_result)

    assert issues == []


def test_value_missing_from_the_ocr_text_is_a_warning():
    ocr_result = _ocr_with_words(("6502474947", 0.7))

    issues = grounding_issues({"mobilePhone": "0502474947"}, ocr_result)

    assert [issue.message for issue in issues] == [NOT_IN_OCR_TEXT]


def test_value_built_from_uncertain_words_is_a_warning():
    ocr_result = _ocr_with_words(("097656054", 0.6))

    issues = grounding_issues({"landlinePhone": "097656054"}, ocr_result)

    assert [issue.message for issue in issues] == [UNCERTAIN_OCR]
