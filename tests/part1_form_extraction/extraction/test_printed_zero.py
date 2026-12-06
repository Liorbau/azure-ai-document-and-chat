"""Tests for restoring the printed 0 in phone numbers."""

from part1_form_extraction.extraction.printed_zero import (
    LANDLINE_LENGTHS,
    MOBILE_LENGTHS,
    restore_printed_zero,
)


def test_misread_first_digit_becomes_zero():
    phone = restore_printed_zero("6502474947", MOBILE_LENGTHS)

    assert phone == "0502474947"


def test_zero_added_before_the_misread_digit_replaces_it():
    phone = restore_printed_zero("08975423541", LANDLINE_LENGTHS)

    assert phone == "0975423541"


def test_real_landline_starting_08_is_untouched():
    phone = restore_printed_zero("081234567", LANDLINE_LENGTHS)

    assert phone == "081234567"


def test_wrong_length_is_left_for_validation_to_report():
    phone = restore_printed_zero("65024749", MOBILE_LENGTHS)

    assert phone == "65024749"


def test_empty_phone_stays_empty():
    phone = restore_printed_zero("", MOBILE_LENGTHS)

    assert phone == ""
