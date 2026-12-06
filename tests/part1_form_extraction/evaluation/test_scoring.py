"""Tests for comparing an extracted form with its correct answer."""

from pathlib import Path

from part1_form_extraction.evaluation.scoring import wrong_fields
from part1_form_extraction.extraction.schemas import ExtractedForm

EX1_ANSWER = Path("part1_form_extraction/evaluation/correct_answers/283_ex1.json")


def _ex1() -> ExtractedForm:
    return ExtractedForm.model_validate_json(EX1_ANSWER.read_text())


def test_identical_form_has_no_wrong_field():
    misses = wrong_fields(_ex1(), _ex1())

    assert misses == []


def test_punctuation_difference_is_not_a_miss():
    extracted = _ex1()
    extracted.accident_address = "הורדים 8 תל אביב"

    misses = wrong_fields(extracted, _ex1())

    assert misses == []


def test_wrong_digit_is_a_miss():
    extracted = _ex1()
    extracted.mobile_phone = "6502474947"

    misses = wrong_fields(extracted, _ex1())

    assert misses == ["mobilePhone"]
