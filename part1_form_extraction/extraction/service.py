"""Extracts the form's fields from its OCR result and page image with GPT."""

from base64 import b64encode

from part1_form_extraction.extraction.client import complete_into_schema
from part1_form_extraction.extraction.printed_zero import (
    LANDLINE_LENGTHS,
    MOBILE_LENGTHS,
    restore_printed_zero,
)
from part1_form_extraction.extraction.prompts import FORM_TEXT_TEMPLATE, SYSTEM_PROMPT
from part1_form_extraction.extraction.schemas import ExtractedForm
from part1_form_extraction.ocr.schemas import OcrResult
from part1_form_extraction.ocr.ticked_checkboxes import ticked_checkbox_labels


def extract_fields(ocr_result: OcrResult, page_png: bytes) -> ExtractedForm:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": [
                {"type": "text", "text": _form_text(ocr_result)},
                {
                    "type": "image_url",
                    "image_url": {"url": _png_data_url(page_png), "detail": "high"},
                },
            ],
        },
    ]
    return _with_printed_zeros(complete_into_schema(messages, ExtractedForm))


def _with_printed_zeros(form: ExtractedForm) -> ExtractedForm:
    return form.model_copy(
        update={
            "landline_phone": restore_printed_zero(form.landline_phone, LANDLINE_LENGTHS),
            "mobile_phone": restore_printed_zero(form.mobile_phone, MOBILE_LENGTHS),
        }
    )


def _form_text(ocr_result: OcrResult) -> str:
    uncertain_words = [word.text for word in ocr_result.words if word.is_uncertain]
    return FORM_TEXT_TEMPLATE.format(
        ocr_markdown=ocr_result.markdown,
        ticked_labels=", ".join(ticked_checkbox_labels(ocr_result)) or "none",
        uncertain_words=", ".join(uncertain_words) or "none",
    )


def _png_data_url(page_png: bytes) -> str:
    return f"data:image/png;base64,{b64encode(page_png).decode()}"
