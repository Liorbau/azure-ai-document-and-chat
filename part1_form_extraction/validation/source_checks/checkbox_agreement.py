"""Compares GPT's checkbox answers with the boxes OCR found ticked, matched by position."""

from common.text_normalization import normalize
from part1_form_extraction.ocr.schemas import OcrResult
from part1_form_extraction.ocr.ticked_checkboxes import ticked_checkbox_labels
from part1_form_extraction.validation.schemas import FieldIssue, FieldStatus

OTHER_LOCATION = "אחר"
CHECKBOX_OPTIONS = {
    "gender": ("זכר", "נקבה"),
    "accidentLocation": (
        "במפעל",
        "ת. דרכים בעבודה",
        "ת. דרכים בדרך לעבודה/מהעבודה",
        "תאונה בדרך ללא רכב",
        OTHER_LOCATION,
    ),
    "medicalInstitutionFields.healthFundMember": ("כללית", "מאוחדת", "מכבי", "לאומית"),
}


def checkbox_issues(fields: dict[str, str], ocr_result: OcrResult) -> list[FieldIssue]:
    ticked_labels = {normalize(label) for label in ticked_checkbox_labels(ocr_result)}
    issues = []
    for field, options in CHECKBOX_OPTIONS.items():
        ticked_options = [option for option in options if normalize(option) in ticked_labels]
        if OTHER_LOCATION in ticked_options:
            continue
        expected = ticked_options[0] if len(ticked_options) == 1 else ""
        if normalize(fields[field]) != normalize(expected):
            issues.append(_disagreement(field, fields[field], expected))
    return issues


def _disagreement(field: str, extracted: str, ticked: str) -> FieldIssue:
    return FieldIssue(
        field=field,
        status=FieldStatus.WARNING,
        message=f"GPT read '{extracted}' but the ticked box is '{ticked or 'none'}'.",
    )
