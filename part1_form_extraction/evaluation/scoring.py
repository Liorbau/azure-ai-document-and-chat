"""Compares an extracted form with its correct answer, field by field, ignoring spaces and punctuation."""

from common.text_normalization import normalize
from part1_form_extraction.extraction.form_fields import form_fields
from part1_form_extraction.extraction.schemas import ExtractedForm


def wrong_fields(extracted: ExtractedForm, correct: ExtractedForm) -> list[str]:
    extracted_fields = form_fields(extracted)
    return [
        field
        for field, correct_value in form_fields(correct).items()
        if normalize(extracted_fields[field]) != normalize(correct_value)
    ]
