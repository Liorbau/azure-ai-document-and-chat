"""Checks an answer against its sources: each cited document exists and each number appears in them."""

import re

from part2_medical_chatbot.knowledge.documents import ServiceDocument

SOURCE_LINE = re.compile(r"Sources?:(.*)", re.IGNORECASE)
DOCUMENT_ID = re.compile(r"[a-z]+(?:_[a-z]+)+")
NUMBER = re.compile(r"\d+(?:[-,./]\d+)*")
LIST_MARKER = re.compile(r"^\s*\d+\.\s", re.MULTILINE)


def grounding_problems(
    answer: str, documents: tuple[ServiceDocument, ...], trusted_text: str
) -> tuple[str, ...]:
    """trusted_text holds numbers the answer may repeat without a source: the member and the question."""
    known = {document.id: document for document in documents}
    cited = cited_ids(answer)
    problems = [
        f"cites an unknown document: {document_id}"
        for document_id in cited
        if document_id not in known
    ]
    stated = numbers_in(LIST_MARKER.sub("", SOURCE_LINE.sub("", answer)))
    if stated and not cited:
        problems.append("states numbers but cites no source")
    sources = [known[document_id] for document_id in cited if document_id in known] or documents
    allowed = numbers_in(" ".join(document.text for document in sources) + " " + trusted_text)
    problems += [
        f"states a number not in its sources: {number}" for number in sorted(stated - allowed)
    ]
    return tuple(problems)


def cited_ids(answer: str) -> tuple[str, ...]:
    return tuple(
        document_id
        for source_line in SOURCE_LINE.findall(answer)
        for document_id in DOCUMENT_ID.findall(source_line)
    )


def numbers_in(text: str) -> set[str]:
    """Digits only, so 1,200 and 1200, or 03-9766111 and 039766111, count as the same number."""
    return {re.sub(r"\D", "", match) for match in NUMBER.findall(text)}
