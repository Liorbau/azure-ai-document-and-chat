"""Finds the OCR words a field's value came from, so the page can frame them."""

from difflib import SequenceMatcher

from common.text_normalization import normalize
from part1_form_extraction.ocr.schemas import OcrResult, OcrWord
from part1_form_extraction.validation.source_checks.source_words import words_of_value

MIN_SIMILARITY = 0.7


def where_value_appears(value: str, ocr_result: OcrResult) -> list[OcrWord]:
    """The words a value came from, or the most similar word when GPT changed it."""
    if not value:
        return []
    exact_words = words_of_value(value, ocr_result)
    if exact_words:
        return exact_words
    most_similar = max(
        ocr_result.words,
        key=lambda word: _similarity(value, word.text),
        default=None,
    )
    if most_similar and _similarity(value, most_similar.text) >= MIN_SIMILARITY:
        return [most_similar]
    return []


def _similarity(value: str, word_text: str) -> float:
    return SequenceMatcher(None, normalize(value), normalize(word_text)).ratio()
