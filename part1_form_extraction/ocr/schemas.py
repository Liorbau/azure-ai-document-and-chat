"""What OCR returns for one form page: its text, every word and every checkbox, with positions."""

from pydantic import BaseModel

LOW_CONFIDENCE_THRESHOLD = 0.8


class OcrWord(BaseModel):
    text: str
    confidence: float
    polygon: list[float]

    @property
    def is_uncertain(self) -> bool:
        return self.confidence < LOW_CONFIDENCE_THRESHOLD


class OcrCheckbox(BaseModel):
    is_selected: bool
    polygon: list[float]


class OcrResult(BaseModel):
    markdown: str
    page_width: float
    page_height: float
    words: list[OcrWord]
    checkboxes: list[OcrCheckbox]
