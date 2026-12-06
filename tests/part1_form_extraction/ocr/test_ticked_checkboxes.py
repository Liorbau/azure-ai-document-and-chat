"""Tests for pairing ticked checkboxes with the label printed to their left."""

from part1_form_extraction.ocr.schemas import OcrCheckbox, OcrResult, OcrWord
from part1_form_extraction.ocr.ticked_checkboxes import ticked_checkbox_labels


def _box(left: float, right: float) -> list[float]:
    return [left, 1.0, right, 1.0, right, 1.1, left, 1.1]


def _form_line(is_member_ticked: bool, is_fund_ticked: bool) -> OcrResult:
    """One right-to-left line: [box] הנפגע חבר בקופת חולים [box] כללית"""
    return OcrResult(
        markdown="",
        page_width=8.5,
        page_height=11.0,
        words=[
            OcrWord(text="הנפגע", confidence=1.0, polygon=_box(6.5, 6.9)),
            OcrWord(text="חבר", confidence=1.0, polygon=_box(6.2, 6.45)),
            OcrWord(text="בקופת", confidence=1.0, polygon=_box(5.8, 6.15)),
            OcrWord(text="חולים", confidence=1.0, polygon=_box(5.4, 5.75)),
            OcrWord(text="כללית", confidence=1.0, polygon=_box(4.7, 5.0)),
        ],
        checkboxes=[
            OcrCheckbox(is_selected=is_member_ticked, polygon=_box(7.0, 7.15)),
            OcrCheckbox(is_selected=is_fund_ticked, polygon=_box(5.1, 5.25)),
        ],
    )


def test_multi_word_label_stops_at_the_next_checkbox():
    ocr_result = _form_line(is_member_ticked=True, is_fund_ticked=False)

    labels = ticked_checkbox_labels(ocr_result)

    assert labels == ["הנפגע חבר בקופת חולים"]


def test_unticked_checkboxes_are_ignored():
    ocr_result = _form_line(is_member_ticked=False, is_fund_ticked=True)

    labels = ticked_checkbox_labels(ocr_result)

    assert labels == ["כללית"]
