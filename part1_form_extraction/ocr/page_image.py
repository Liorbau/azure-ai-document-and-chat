"""Turns an uploaded form (PDF or image) into a PNG of its first page."""

from io import BytesIO

import pypdfium2
from PIL import Image

from part1_form_extraction.errors import UnreadableFileError

PDF_SIGNATURE = b"%PDF"
PDF_RENDER_SCALE = 2


def first_page_as_png(file_bytes: bytes) -> bytes:
    try:
        image = (
            _render_pdf_page(file_bytes)
            if file_bytes.startswith(PDF_SIGNATURE)
            else _open_image(file_bytes)
        )
    except (pypdfium2.PdfiumError, OSError, IndexError) as error:
        raise UnreadableFileError("The file is not a readable PDF or image.") from error
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def _render_pdf_page(pdf_bytes: bytes) -> Image.Image:
    first_page = pypdfium2.PdfDocument(pdf_bytes)[0]
    return first_page.render(scale=PDF_RENDER_SCALE).to_pil()


def _open_image(image_bytes: bytes) -> Image.Image:
    image = Image.open(BytesIO(image_bytes))
    image.load()
    return image
