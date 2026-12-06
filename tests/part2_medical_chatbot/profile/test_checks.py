"""Tests for member profile checks."""

import pytest
from pydantic import ValidationError

from part2_medical_chatbot.profile.checks import check_member, is_complete
from part2_medical_chatbot.profile.schemas import MemberProfile


def _ready() -> MemberProfile:
    return MemberProfile(
        first_name="Noa",
        last_name="Levi",
        id_number="123456782",
        gender="נקבה",
        age=34,
        hmo_name="מכבי",
        hmo_card_number="123456789",
        membership_tier="זהב",
    )


def test_empty_profile_is_missing_every_field_and_has_no_problem():
    checked = check_member(MemberProfile())

    assert checked.problems == ()
    assert checked.missing_fields == tuple(MemberProfile.model_fields)
    assert is_complete(checked) is False


def test_hebrew_profile_is_kept_and_complete():
    profile = _ready().model_copy(
        update={
            "first_name": "נועה",
            "last_name": "לוי",
            "hmo_name": "מאוחדת",
            "membership_tier": "כסף",
        }
    )

    checked = check_member(profile)

    assert checked.profile == profile
    assert is_complete(checked) is True


def test_id_with_a_bad_check_digit_is_cleared_and_reported():
    checked = check_member(_ready().model_copy(update={"id_number": "022456120"}))

    assert checked.profile.id_number is None
    assert [problem.message for problem in checked.problems] == [
        "The ID check digit does not match the other digits."
    ]
    assert "id_number" not in checked.missing_fields


def test_all_zero_id_is_rejected():
    checked = check_member(_ready().model_copy(update={"id_number": "000000000"}))

    assert checked.profile.id_number is None
    assert checked.problems[0].message == "An ID of all zeros is not a real ID."


def test_spaced_id_with_a_valid_check_digit_is_kept():
    checked = check_member(_ready().model_copy(update={"id_number": "123 456782"}))

    assert checked.profile.id_number == "123456782"
    assert checked.problems == ()


def test_age_zero_is_valid():
    checked = check_member(_ready().model_copy(update={"age": 0}))

    assert checked.profile.age == 0
    assert checked.problems == ()


def test_age_121_is_cleared():
    checked = check_member(_ready().model_copy(update={"age": 121}))

    assert checked.profile.age is None
    assert checked.problems[0].field == "age"


def test_short_card_number_is_cleared():
    checked = check_member(_ready().model_copy(update={"hmo_card_number": "12345678"}))

    assert checked.profile.hmo_card_number is None
    assert checked.problems[0].message == "An HMO card number has exactly 9 digits."


def test_hmo_outside_the_three_funds_is_rejected_at_the_edge():
    with pytest.raises(ValidationError):
        MemberProfile(hmo_name="לאומית")


def test_blank_name_counts_as_missing():
    checked = check_member(_ready().model_copy(update={"first_name": "  "}))

    assert checked.problems == ()
    assert checked.missing_fields == ("first_name",)
