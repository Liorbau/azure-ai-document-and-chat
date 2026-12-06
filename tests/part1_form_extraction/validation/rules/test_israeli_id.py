"""Tests for the Israeli ID rule."""

from part1_form_extraction.validation.rules import israeli_id


def _messages(id_number: str) -> list[str]:
    return [issue.message for issue in israeli_id.issues({"idNumber": id_number})]


def test_valid_id_has_no_issue():
    messages = _messages("123456782")

    assert messages == []


def test_wrong_check_digit_is_an_error():
    messages = _messages("022456120")

    assert messages == ["The ID's check digit does not match its other digits."]


def test_ten_digit_id_is_an_error():
    messages = _messages("8775245631")

    assert messages == ["An Israeli ID has exactly 9 digits."]


def test_all_zeros_id_is_an_error_even_though_its_checksum_passes():
    messages = _messages("000000000")

    assert messages == ["An ID of all zeros is not a real ID."]


def test_empty_id_is_left_to_the_missing_status():
    messages = _messages("")

    assert messages == []
