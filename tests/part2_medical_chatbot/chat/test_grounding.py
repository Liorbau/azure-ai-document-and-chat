"""Tests for checking an answer's numbers and citations against its sources."""

from part2_medical_chatbot.chat.grounding import grounding_problems
from part2_medical_chatbot.knowledge.documents import ServiceDocument

DOCUMENTS = (
    ServiceDocument(
        "dentel_services", "מרפאות שיניים", "סתימות | זהב: 80% הנחה\nכללית: 03-9766111"
    ),
    ServiceDocument("optometry_services", "אופטומטריה", "משקפיים | זהב: 65% הנחה עד 1,200 ₪"),
)


def test_numbers_found_in_the_cited_document_pass():
    answer = "You get 80% off fillings. Call 03-9766111.\nSource: dentel_services"

    assert grounding_problems(answer, DOCUMENTS, "") == ()


def test_number_missing_from_the_cited_document_is_reported():
    answer = "You get 85% off fillings.\nSource: dentel_services"

    assert grounding_problems(answer, DOCUMENTS, "") == ("states a number not in its sources: 85",)


def test_number_from_another_document_than_the_cited_one_is_reported():
    answer = "You get 65% off fillings.\nSource: dentel_services"

    assert grounding_problems(answer, DOCUMENTS, "") == ("states a number not in its sources: 65",)


def test_unknown_citation_is_reported():
    answer = "I don't have that information.\nSource: home_visits"

    assert grounding_problems(answer, DOCUMENTS, "") == ("cites an unknown document: home_visits",)


def test_numbers_without_a_citation_are_reported():
    answer = "You get 80% off fillings."

    assert grounding_problems(answer, DOCUMENTS, "") == ("states numbers but cites no source",)


def test_formatting_list_markers_and_member_numbers_are_not_problems():
    answer = "1. Glasses: 65% off up to 1200 ₪, at age 34.\nSource: optometry_services"

    assert grounding_problems(answer, DOCUMENTS, "age 34") == ()
