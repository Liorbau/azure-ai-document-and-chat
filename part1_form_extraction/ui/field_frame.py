"""Draws a frame on the page image around the words a field's value came from."""

from io import BytesIO

from PIL import Image, ImageDraw

from part1_form_extraction.ocr.schemas import OcrWord

FRAME_WIDTH_PX = 4
FRAME_PADDING_PX = 6


def page_with_frames(
    page_png: bytes, words: list[OcrWord], page_width: float, color: str
) -> Image.Image:
    page = Image.open(BytesIO(page_png)).convert("RGB")
    pixels_per_unit = page.width / page_width
    drawing = ImageDraw.Draw(page)
    for word in words:
        drawing.rectangle(
            _frame_box(word.polygon, pixels_per_unit), outline=color, width=FRAME_WIDTH_PX
        )
    return page


def _frame_box(polygon: list[float], pixels_per_unit: float) -> tuple[float, float, float, float]:
    xs = [x * pixels_per_unit for x in polygon[0::2]]
    ys = [y * pixels_per_unit for y in polygon[1::2]]
    return (
        min(xs) - FRAME_PADDING_PX,
        min(ys) - FRAME_PADDING_PX,
        max(xs) + FRAME_PADDING_PX,
        max(ys) + FRAME_PADDING_PX,
    )
