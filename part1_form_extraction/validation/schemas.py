"""What validation reports: a status per field and the reason behind it."""

from enum import StrEnum

from pydantic import BaseModel


class FieldStatus(StrEnum):
    OK = "ok"
    MISSING = "missing"
    WARNING = "warning"
    ERROR = "error"


class FieldIssue(BaseModel):
    field: str
    status: FieldStatus
    message: str


class FieldReport(BaseModel):
    field: str
    value: str
    status: FieldStatus
    messages: list[str]
