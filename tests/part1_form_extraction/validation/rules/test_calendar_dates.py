"""Tests for the calendar date rule."""

from part1_form_extraction.validation.rules import calendar_dates


def test_impossible_date_is_an_error():
    fields = {"dateOfBirth": "31/02/1990"}

    issues = calendar_dates.issues(fields)

    assert [issue.field for issue in issues] == ["dateOfBirth"]


def test_partly_filled_date_is_an_error():
    fields = {"dateOfInjury": "/04/2022"}

    issues = calendar_dates.issues(fields)

    assert [issue.message for issue in issues] == ["Not a complete, real calendar date."]
