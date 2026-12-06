"""Streamlit screen: upload a form 283, see the extracted JSON, each field's status and its source."""

import logging
import time

import streamlit as st

from part1_form_extraction.errors import FormProcessingError
from part1_form_extraction.pipeline import ProcessedForm, process_form
from part1_form_extraction.ui.fields_panel import show_fields_panel
from part1_form_extraction.ui.page_panel import show_page_panel

ACCEPTED_FILE_TYPES = ["pdf", "jpg", "jpeg", "png"]
LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"


def main() -> None:
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    st.set_page_config(page_title="Form 283 extraction", layout="wide")
    st.title("National Insurance form 283: field extraction")
    upload = st.file_uploader(
        "Drag and drop a filled form here, or click to browse (PDF or image)",
        type=ACCEPTED_FILE_TYPES,
    )
    if upload is None:
        return
    processed = _processed_once_per_upload(upload.file_id, upload.getvalue())
    fields_column, page_column = st.columns(2)
    with fields_column:
        selected_field = show_fields_panel(processed)
    with page_column:
        show_page_panel(processed, selected_field)


def _processed_once_per_upload(upload_id: str, file_bytes: bytes) -> ProcessedForm:
    """Streamlit reruns the script on every click, so each upload is processed only once."""
    if st.session_state.get("upload_id") != upload_id:
        st.session_state["processed"] = _process_with_progress(file_bytes)
        st.session_state["upload_id"] = upload_id
    return st.session_state["processed"]


def _process_with_progress(file_bytes: bytes) -> ProcessedForm:
    """The error is shown below the status box, since the box is collapsed."""
    started_at = time.monotonic()
    progress = st.status("Starting", expanded=False)
    try:
        processed = process_form(file_bytes, lambda step: progress.update(label=f"{step}..."))
    except FormProcessingError as error:
        progress.update(label=f"Failed after {_seconds_since(started_at)}", state="error")
        st.error(str(error))
        st.stop()
    progress.update(label=f"Done in {_seconds_since(started_at)}", state="complete")
    return processed


def _seconds_since(started_at: float) -> str:
    return f"{time.monotonic() - started_at:.1f}s"


main()
