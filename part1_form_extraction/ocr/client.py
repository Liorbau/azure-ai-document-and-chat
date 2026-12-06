"""Sends a form to Azure Document Intelligence and returns its first page as an OcrResult."""

from functools import lru_cache

from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.ai.documentintelligence.models import AnalyzeResult, DocumentContentFormat
from azure.core.credentials import AzureKeyCredential
from azure.core.exceptions import AzureError

from common.settings import get_settings
from part1_form_extraction.errors import OcrFailedError
from part1_form_extraction.ocr.schemas import OcrCheckbox, OcrResult, OcrWord

LAYOUT_MODEL = "prebuilt-layout"
FORM_PAGE = "1"
OCR_TIMEOUT_SECONDS = 90


def read_form(file_bytes: bytes) -> OcrResult:
    try:
        analysis = _analyze(file_bytes)
    except AzureError as error:
        raise OcrFailedError("The OCR service could not read the form.") from error
    return _to_ocr_result(analysis)


def _analyze(file_bytes: bytes) -> AnalyzeResult:
    poller = _client().begin_analyze_document(
        LAYOUT_MODEL,
        body=file_bytes,
        pages=FORM_PAGE,
        output_content_format=DocumentContentFormat.MARKDOWN,
    )
    poller.wait(OCR_TIMEOUT_SECONDS)
    if not poller.done():
        raise OcrFailedError("The OCR service took too long to read the form.")
    return poller.result()


@lru_cache
def _client() -> DocumentIntelligenceClient:
    settings = get_settings()
    return DocumentIntelligenceClient(
        settings.document_intelligence_endpoint,
        AzureKeyCredential(settings.document_intelligence_key.get_secret_value()),
    )


def _to_ocr_result(analysis: AnalyzeResult) -> OcrResult:
    page = analysis.pages[0]
    return OcrResult(
        markdown=analysis.content,
        page_width=page.width,
        page_height=page.height,
        words=[
            OcrWord(text=word.content, confidence=word.confidence, polygon=word.polygon)
            for word in page.words
        ],
        checkboxes=[
            OcrCheckbox(
                is_selected=mark.state == "selected",
                polygon=mark.polygon,
            )
            for mark in page.selection_marks or []
        ],
    )
