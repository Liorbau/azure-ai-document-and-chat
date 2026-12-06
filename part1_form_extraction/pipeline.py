"""Runs the three steps on an uploaded form: read the page, extract the fields, validate them."""

import logging
import time
from collections.abc import Callable
from dataclasses import dataclass

from part1_form_extraction.extraction.schemas import ExtractedForm
from part1_form_extraction.extraction.service import extract_fields
from part1_form_extraction.ocr.client import read_form
from part1_form_extraction.ocr.page_image import first_page_as_png
from part1_form_extraction.ocr.schemas import OcrResult
from part1_form_extraction.validation.schemas import FieldReport
from part1_form_extraction.validation.service import validate_form

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ProcessedForm:
    page_png: bytes
    ocr_result: OcrResult
    form: ExtractedForm
    field_reports: list[FieldReport]


def process_form(file_bytes: bytes, report_step: Callable[[str], object]) -> ProcessedForm:
    report_step("Reading the form")
    page_png = _timed("render_page", lambda: first_page_as_png(file_bytes))
    ocr_result = _timed("ocr", lambda: read_form(file_bytes))
    report_step("Extracting the fields with GPT")
    form = _timed("extraction", lambda: extract_fields(ocr_result, page_png))
    report_step("Validating the fields")
    field_reports = _timed("validation", lambda: validate_form(form, ocr_result))
    return ProcessedForm(page_png, ocr_result, form, field_reports)


def _timed[Result](operation: str, run: Callable[[], Result]) -> Result:
    started_at = time.monotonic()
    try:
        result = run()
    except Exception:
        logger.error("operation=%s status=failed duration=%.1fs", operation, _since(started_at))
        raise
    logger.info("operation=%s status=ok duration=%.1fs", operation, _since(started_at))
    return result


def _since(started_at: float) -> float:
    return time.monotonic() - started_at
