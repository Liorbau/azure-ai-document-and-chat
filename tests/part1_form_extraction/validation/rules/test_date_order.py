"""Tests for the date order rule."""

from part1_form_extraction.validation.rules import date_order
from part1_form_extraction.validation.schemas import FieldStatus


def _dates(birth: str, injury: str, filling: str, receipt: str) -> dict[str, str]:
    return {
        "dateOfBirth": birth,
        "dateOfInjury": injury,
        "formFillingDate": filling,
        "formReceiptDateAtClinic": receipt,
    }


def test_dates_in_order_have_no_issue():
    fields = _dates("02/02/1995", "16/04/2022", "20/04/2022", "25/04/2022")

    issues = date_order.issues(fields)

    assert issues == []


def test_injury_before_birth_is_an_error_on_the_injury_date():
    fields = _dates("02/02/1995", "16/04/1990", "", "")

    issues = date_order.issues(fields)

    assert [(issue.field, issue.status) for issue in issues] == [
        ("dateOfInjury", FieldStatus.ERROR)
    ]


def test_receipt_before_filling_is_only_a_warning():
    fields = _dates("02/02/1995", "16/04/2022", "25/01/2023", "02/02/1999")

    issues = date_order.issues(fields)

    assert [(issue.field, issue.status) for issue in issues] == [
        ("formReceiptDateAtClinic", FieldStatus.WARNING)
    ]


def test_missing_date_skips_the_comparison():
    fields = _dates("", "16/04/2022", "", "02/02/1999")

    issues = date_order.issues(fields)

    assert issues == []
