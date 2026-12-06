"""Tests for combining all checks into one status per field."""

from pydantic import BaseModel

from part1_form_extraction.extraction.schemas import ExtractedForm
from part1_form_extraction.ocr.schemas import OcrResult, OcrWord
from part1_form_extraction.validation.schemas import FieldStatus
from part1_form_extraction.validation.service import validate_form


def _empty[Model: BaseModel](model: type[Model]) -> Model:
    return model.model_validate(
        {
            name: _empty(field.annotation) if issubclass(field.annotation, BaseModel) else ""
            for name, field in model.model_fields.items()
        }
    )


def _status_of(field: str, form: ExtractedForm, ocr_words: list[str]) -> FieldStatus:
    ocr_result = OcrResult(
        markdown="",
        page_width=8.5,
        page_height=11.0,
        words=[OcrWord(text=text, confidence=0.99, polygon=[]) for text in ocr_words],
        checkboxes=[],
    )
    reports = validate_form(form, ocr_result)
    return next(report.status for report in reports if report.field == field)


def test_empty_field_is_missing():
    form = _empty(ExtractedForm)

    status = _status_of("lastName", form, [])

    assert status == FieldStatus.MISSING


def test_error_outranks_a_clean_source():
    form = _empty(ExtractedForm)
    form.id_number = "8775245631"

    status = _status_of("idNumber", form, ["8775245631"])

    assert status == FieldStatus.ERROR
