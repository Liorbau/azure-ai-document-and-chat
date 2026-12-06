"""Flattens an extracted form into named fields, with each date as one 'dd/mm/yyyy' field."""

from datetime import date, datetime

from part1_form_extraction.extraction.schemas import ExtractedForm

DATE_PARTS = {"day", "month", "year"}
DATE_FORMAT = "%d/%m/%Y"


def form_fields(form: ExtractedForm) -> dict[str, str]:
    return _flatten(form.model_dump(by_alias=True))


def parse_form_date(date_text: str) -> date | None:
    try:
        return datetime.strptime(date_text, DATE_FORMAT).date()
    except ValueError:
        return None


def _flatten(node: dict, prefix: str = "") -> dict[str, str]:
    fields = {}
    for key, value in node.items():
        path = f"{prefix}{key}"
        if isinstance(value, dict) and value.keys() == DATE_PARTS:
            fields[path] = _as_date_text(value)
        elif isinstance(value, dict):
            fields.update(_flatten(value, f"{path}."))
        else:
            fields[path] = value
    return fields


def _as_date_text(parts: dict[str, str]) -> str:
    if not any(parts.values()):
        return ""
    return f"{parts['day']}/{parts['month']}/{parts['year']}"
