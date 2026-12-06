"""The right panel: the form's page, with a frame around the field selected in the table."""

import streamlit as st

from part1_form_extraction.pipeline import ProcessedForm
from part1_form_extraction.ui.field_frame import page_with_frames
from part1_form_extraction.ui.status_display import STATUS_FRAME_COLORS
from part1_form_extraction.ui.value_location import where_value_appears
from part1_form_extraction.validation.schemas import FieldReport


def show_page_panel(processed: ProcessedForm, selected: FieldReport) -> None:
    st.markdown(f"**{selected.field}** ({selected.status}): {selected.value or 'empty'}")
    if selected.messages:
        st.caption(" ".join(selected.messages))
    words = where_value_appears(selected.value, processed.ocr_result)
    if selected.value and not words:
        st.caption("This value could not be located on the page.")
    st.image(
        page_with_frames(
            processed.page_png,
            words,
            processed.ocr_result.page_width,
            STATUS_FRAME_COLORS[selected.status],
        ),
        use_container_width=True,
    )
