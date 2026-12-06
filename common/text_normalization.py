"""Compares texts while ignoring spaces, punctuation and letter case."""

import re

NON_ALPHANUMERIC = re.compile(r"[\W_]+")


def normalize(text: str) -> str:
    return NON_ALPHANUMERIC.sub("", text).lower()
