"""Finds where an extracted value sits in the OCR text, ignoring spaces and punctuation."""

from common.text_normalization import normalize
from part1_form_extraction.ocr.schemas import OcrResult, OcrWord

SHORTEST_CONTAINED_VALUE = 4
SHORTEST_PART = 2


def is_in_ocr_text(value: str, ocr_result: OcrResult) -> bool:
    return normalize(value) in normalize(" ".join(word.text for word in ocr_result.words))


def words_of_value(value: str, ocr_result: OcrResult) -> list[OcrWord]:
    """A word equal to the value, else one containing it, else the words equal to its parts."""
    normalized_value = normalize(value)
    equal_words = [word for word in ocr_result.words if normalize(word.text) == normalized_value]
    containing_words = [
        word
        for word in ocr_result.words
        if len(normalized_value) >= SHORTEST_CONTAINED_VALUE
        and normalized_value in normalize(word.text)
    ]
    if equal_words or containing_words:
        return (equal_words or containing_words)[:1]
    value_parts = {
        normalize(part) for part in value.split() if len(normalize(part)) >= SHORTEST_PART
    }
    return [word for word in ocr_result.words if normalize(word.text) in value_parts]
