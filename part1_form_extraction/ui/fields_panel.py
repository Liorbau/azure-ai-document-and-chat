"""The left panel: the fields table (click a cell to see the field's source) and the JSON."""

import json

import pandas
import streamlit as st

from part1_form_extraction.pipeline import ProcessedForm
from part1_form_extraction.ui.status_display import NEEDS_ATTENTION, STATUS_ROW_STYLES
from part1_form_extraction.validation.schemas import FieldReport, FieldStatus

JSON_FILE_NAME = "extracted_form.json"
COLUMN_WIDTHS = {"Status": 80, "Field": 150, "Value": None}


def show_fields_panel(processed: ProcessedForm) -> FieldReport:
    """Shows the panel and returns the field of the clicked cell, or the first problem field."""
    reports = processed.field_reports
    fields_tab, json_tab = st.tabs(["Fields", "JSON"])
    with fields_tab:
        table = st.dataframe(
            _fields_table(reports).style.apply(_row_style, axis=1),
            hide_index=True,
            use_container_width=True,
            column_config={
                column: st.column_config.TextColumn(width=width, alignment="center")
                for column, width in COLUMN_WIDTHS.items()
            },
            on_select="rerun",
            selection_mode="single-cell",
        )
    with json_tab:
        _show_json(processed)
    clicked_cells = table.selection["cells"]
    return reports[clicked_cells[0][0] if clicked_cells else _first_needing_attention(reports)]


def _fields_table(reports: list[FieldReport]) -> pandas.DataFrame:
    return pandas.DataFrame(
        [
            {
                "Status": report.status.value,
                "Field": report.field.split(".")[-1],
                "Value": report.value,
            }
            for report in reports
        ]
    )


def _row_style(row: pandas.Series) -> list[str]:
    return [STATUS_ROW_STYLES[FieldStatus(row["Status"])]] * len(row)


def _first_needing_attention(reports: list[FieldReport]) -> int:
    return next(
        (index for index, report in enumerate(reports) if report.status in NEEDS_ATTENTION),
        0,
    )


def _show_json(processed: ProcessedForm) -> None:
    output = processed.form.model_dump(by_alias=True)
    st.json(output)
    st.download_button(
        "Download JSON",
        data=json.dumps(output, ensure_ascii=False, indent=2),
        file_name=JSON_FILE_NAME,
        mime="application/json",
    )
