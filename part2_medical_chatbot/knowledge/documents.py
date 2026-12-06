"""Turns each HTML knowledge file into a document with an id, a title and its text."""

import re
from dataclasses import dataclass
from html import unescape
from pathlib import Path

from part2_medical_chatbot.errors import KnowledgeFileError

ROW = re.compile(r"<tr>(.*?)</tr>", re.IGNORECASE | re.DOTALL)
CELL = re.compile(r"<t[dh][^>]*>(.*?)</t[dh]>", re.IGNORECASE | re.DOTALL)
HEADING = re.compile(r"<h2>(.*?)</h2>", re.IGNORECASE | re.DOTALL)
BREAK = re.compile(r"<br\s*/?>", re.IGNORECASE)
TAG = re.compile(r"<[^>]+>")
SOURCE_CITATIONS_MARKER = "Citations:"


@dataclass(frozen=True)
class ServiceDocument:
    id: str
    title: str
    text: str


def load_service_documents(directory: Path) -> tuple[ServiceDocument, ...]:
    if not directory.is_dir():
        raise FileNotFoundError(directory)
    paths = sorted(directory.glob("*.html"))
    return tuple(_read_document(path) for path in paths)


def _read_document(path: Path) -> ServiceDocument:
    html = path.read_text(encoding="utf-8").partition(SOURCE_CITATIONS_MARKER)[0]
    title = _title(html)
    if title is None:
        raise KnowledgeFileError(path.name)
    return ServiceDocument(path.stem, title, _visible_text(html))


def _title(html: str) -> str | None:
    match = HEADING.search(html)
    if match is None:
        return None
    return _plain(match.group(1)) or None


def _visible_text(html: str) -> str:
    rendered = ROW.sub(_render_row, html)
    return _plain(TAG.sub("\n", rendered))


def _render_row(match: re.Match[str]) -> str:
    cells = [_one_line(cell) for cell in CELL.findall(match.group(1))]
    return " | ".join(cell for cell in cells if cell) + "\n"


def _one_line(cell_html: str) -> str:
    return " ".join(TAG.sub(" ", BREAK.sub(" / ", cell_html)).split())


def _plain(html: str) -> str:
    lines = [" ".join(unescape(line).split()) for line in html.splitlines()]
    return "\n".join(line for line in lines if line)
