"""Restores the 0 printed in each phone field's first box, which OCR misreads as 6 or 8."""

MISREAD_ZERO_DIGITS = ("6", "8")
MOBILE_LENGTHS = (10,)
LANDLINE_LENGTHS = (9, 10)


def restore_printed_zero(phone: str, valid_lengths: tuple[int, ...]) -> str:
    """A real Israeli number never starts with 6 or 8, so at a valid length that digit is the 0."""
    if phone[:1] in MISREAD_ZERO_DIGITS and len(phone) in valid_lengths:
        return "0" + phone[1:]
    if phone[:1] == "0" and phone[1:2] in MISREAD_ZERO_DIGITS and len(phone) - 1 in valid_lengths:
        return "0" + phone[2:]
    return phone
