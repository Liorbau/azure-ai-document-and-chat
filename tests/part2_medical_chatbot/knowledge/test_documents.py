"""Tests for loading the HTML knowledge files into titled documents."""

from pathlib import Path

import pytest

from part2_medical_chatbot.errors import KnowledgeFileError
from part2_medical_chatbot.knowledge.documents import ServiceDocument, load_service_documents

PHASE2_DATA = Path("phase2_data")
EXPECTED_TITLES = {
    "alternative_services": "רפואה משלימה (רפואה אלטרנטיבית)",
    "communication_clinic_services": "מרפאות תקשורת",
    "dentel_services": "מרפאות שיניים",
    "optometry_services": "אופטומטריה",
    "pragrency_services": "הריון",
    "workshops_services": "סדנאות בריאות",
}


def test_phase2_folder_loads_six_titled_documents():
    documents = load_service_documents(PHASE2_DATA)

    titles = {document.id: document.title for document in documents}

    assert titles == EXPECTED_TITLES


def test_optometry_table_keeps_the_hmo_columns():
    documents = load_service_documents(PHASE2_DATA)
    optometry = next(document for document in documents if document.id == "optometry_services")

    assert "שם השירות | מכבי | מאוחדת | כללית" in optometry.text
    assert "זהב:" in optometry.text


def test_table_cells_stay_on_one_line(tmp_path: Path):
    page = tmp_path / "vision.html"
    page.write_text(
        "<h2>ראייה</h2><table><tr><th>שירות</th><th>מכבי</th></tr>"
        "<tr><td>בדיקה</td><td>\n<strong>זהב:</strong> חינם<br>\n<strong>כסף:</strong> הנחה\n</td></tr></table>",
        encoding="utf-8",
    )

    document = load_service_documents(tmp_path)[0]

    assert document == ServiceDocument(
        "vision",
        "ראייה",
        "ראייה\nשירות | מכבי\nבדיקה | זהב: חינם / כסף: הנחה",
    )


def test_source_citations_footer_is_dropped(tmp_path: Path):
    page = tmp_path / "vision.html"
    page.write_text(
        "<h2>ראייה</h2><p>בדיקה</p>\nCitations:\n[1] https://example.com/source.html",
        encoding="utf-8",
    )

    document = load_service_documents(tmp_path)[0]

    assert document.text == "ראייה\nבדיקה"


def test_file_without_a_heading_is_rejected(tmp_path: Path):
    page = tmp_path / "empty.html"
    page.write_text("<p>אין כותרת</p>", encoding="utf-8")

    with pytest.raises(KnowledgeFileError, match="empty.html"):
        load_service_documents(tmp_path)
