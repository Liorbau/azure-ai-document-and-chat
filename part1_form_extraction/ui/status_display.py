"""How each field status looks on screen: a soft row tint in the table and a frame color."""

from part1_form_extraction.validation.schemas import FieldStatus

NEEDS_ATTENTION = (FieldStatus.ERROR, FieldStatus.WARNING)

STATUS_ROW_STYLES = {
    FieldStatus.OK: "",
    FieldStatus.MISSING: "color: #8a8f98",
    FieldStatus.WARNING: "background-color: rgba(245, 166, 35, 0.16)",
    FieldStatus.ERROR: "background-color: rgba(255, 75, 75, 0.16)",
}
STATUS_FRAME_COLORS = {
    FieldStatus.OK: "#21c354",
    FieldStatus.MISSING: "#8a8f98",
    FieldStatus.WARNING: "#f5a623",
    FieldStatus.ERROR: "#ff4b4b",
}
