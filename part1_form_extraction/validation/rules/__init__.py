"""Every validation rule. Each module exposes issues(fields) -> list[FieldIssue]."""

from part1_form_extraction.validation.rules import (
    calendar_dates,
    date_order,
    injury_time,
    israeli_id,
    landline_phone,
    mobile_phone,
    postal_code,
)

ALL_RULES = (
    israeli_id,
    mobile_phone,
    landline_phone,
    postal_code,
    injury_time,
    calendar_dates,
    date_order,
)
