"""Finds the label printed next to each ticked checkbox, from the positions OCR returns."""

from part1_form_extraction.ocr.schemas import OcrCheckbox, OcrResult, OcrWord

SAME_LINE_SHARE_OF_PAGE_HEIGHT = 0.007
LABEL_WORD_GAP_SHARE_OF_PAGE_WIDTH = 0.03


def ticked_checkbox_labels(ocr_result: OcrResult) -> list[str]:
    return [
        _label_of(checkbox, ocr_result)
        for checkbox in ocr_result.checkboxes
        if checkbox.is_selected
    ]


def _label_of(checkbox: OcrCheckbox, ocr_result: OcrResult) -> str:
    """The form is right-to-left, so a checkbox's label is the run of words to its left."""
    line_tolerance = ocr_result.page_height * SAME_LINE_SHARE_OF_PAGE_HEIGHT
    max_word_gap = ocr_result.page_width * LABEL_WORD_GAP_SHARE_OF_PAGE_WIDTH
    checkbox_left = min(_xs(checkbox.polygon))
    boundary = _right_edge_of_next_checkbox(checkbox, ocr_result.checkboxes, line_tolerance)
    candidates = _words_between(boundary, checkbox, ocr_result.words, line_tolerance)
    return " ".join(word.text for word in _until_gap(candidates, checkbox_left, max_word_gap))


def _right_edge_of_next_checkbox(
    checkbox: OcrCheckbox, all_checkboxes: list[OcrCheckbox], line_tolerance: float
) -> float:
    checkbox_left = min(_xs(checkbox.polygon))
    return max(
        (
            max(_xs(other.polygon))
            for other in all_checkboxes
            if _on_same_line(other.polygon, checkbox.polygon, line_tolerance)
            and max(_xs(other.polygon)) < checkbox_left
        ),
        default=float("-inf"),
    )


def _words_between(
    boundary: float, checkbox: OcrCheckbox, words: list[OcrWord], line_tolerance: float
) -> list[OcrWord]:
    checkbox_left = min(_xs(checkbox.polygon))
    return sorted(
        (
            word
            for word in words
            if _on_same_line(word.polygon, checkbox.polygon, line_tolerance)
            and boundary < min(_xs(word.polygon))
            and max(_xs(word.polygon)) <= checkbox_left
        ),
        key=lambda word: max(_xs(word.polygon)),
        reverse=True,
    )


def _until_gap(words: list[OcrWord], start_x: float, max_gap: float) -> list[OcrWord]:
    label_words = []
    previous_left = start_x
    for word in words:
        if previous_left - max(_xs(word.polygon)) > max_gap:
            break
        label_words.append(word)
        previous_left = min(_xs(word.polygon))
    return label_words


def _on_same_line(polygon: list[float], other_polygon: list[float], tolerance: float) -> bool:
    return abs(_center_y(polygon) - _center_y(other_polygon)) < tolerance


def _xs(polygon: list[float]) -> list[float]:
    return polygon[0::2]


def _center_y(polygon: list[float]) -> float:
    return sum(polygon[1::2]) / 4
