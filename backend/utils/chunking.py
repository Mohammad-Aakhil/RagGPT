"""Sentence-aware text chunking with page tracking.

Chunks are packed from whole sentences up to `chunk_size` characters. The tail of each chunk
(whole sentences, at most `overlap` characters) is repeated at the start of the next one so a
fact near a boundary is still retrievable. A sentence longer than `chunk_size` is hard-split on
word boundaries.

The pages of a document are chunked as one continuous stream, so a sentence that runs across a
page break stays intact. Each sentence remembers the page it starts on; a chunk is cited with the
page of its first new (non-overlap) sentence.
"""

from __future__ import annotations

import bisect
import re
from dataclasses import dataclass

_SENTENCE_BREAK = re.compile(r"(?<=[.!?])\s+|\n{2,}")
_WHITESPACE = re.compile(r"[ \t\r\f\v]+")


@dataclass(frozen=True)
class Chunk:
    text: str
    page: int


def _normalise(text: str) -> str:
    """Collapse PDF line wraps into spaces but keep blank-line paragraph breaks."""
    text = text.replace("\r\n", "\n")
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)
    return _WHITESPACE.sub(" ", text).strip()


def _split_long(sentence: str, limit: int) -> list[str]:
    """Hard-split an over-long sentence on word boundaries."""
    parts: list[str] = []
    current = ""
    for word in sentence.split(" "):
        while len(word) > limit:  # a single token longer than the limit (rare: URLs, base64)
            if current:
                parts.append(current)
                current = ""
            parts.append(word[:limit])
            word = word[limit:]
        candidate = f"{current} {word}".strip()
        if len(candidate) > limit and current:
            parts.append(current)
            current = word
        else:
            current = candidate
    if current:
        parts.append(current)
    return parts


def _sentences(text: str) -> list[tuple[int, str]]:
    """(start_offset, sentence) pairs for already-normalised text."""
    result = []
    start = 0
    for match in _SENTENCE_BREAK.finditer(text):
        piece = text[start : match.start()].strip()
        if piece:
            result.append((start, piece))
        start = match.end()
    tail = text[start:].strip()
    if tail:
        result.append((start, tail))
    return result


def _pack(units: list[tuple[str, int]], chunk_size: int, overlap: int) -> list[Chunk]:
    """Greedily pack (sentence, page) units into overlapping chunks."""
    chunks: list[Chunk] = []
    window: list[tuple[str, int]] = []
    carried = 0  # how many units at the start of `window` are overlap from the previous chunk

    def text_of(items: list[tuple[str, int]]) -> str:
        return " ".join(sentence for sentence, _ in items)

    for unit in units:
        if window and len(text_of(window)) + 1 + len(unit[0]) > chunk_size:
            page = window[carried][1] if carried < len(window) else window[0][1]
            chunks.append(Chunk(text=text_of(window), page=page))
            tail: list[tuple[str, int]] = []
            for previous in reversed(window):
                if len(text_of([previous, *tail])) > overlap:
                    break
                tail.insert(0, previous)
            if tail and len(text_of(tail)) + 1 + len(unit[0]) > chunk_size:
                tail = []  # overlap + next sentence would not fit: drop the overlap
            window, carried = tail, len(tail)
        window.append(unit)
    if window and carried < len(window):  # skip a final window made only of overlap
        chunks.append(Chunk(text=text_of(window), page=window[carried][1]))
    return chunks


def _units(text: str, page: int, chunk_size: int) -> list[tuple[str, int]]:
    units = []
    for _, sentence in _sentences(text):
        for piece in _split_long(sentence, chunk_size) if len(sentence) > chunk_size else [sentence]:
            units.append((piece, page))
    return units


def _validate(chunk_size: int, overlap: int) -> int:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    return max(0, min(overlap, chunk_size // 2))


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 150) -> list[str]:
    """Split one text into overlapping, sentence-aligned chunks."""
    overlap = _validate(chunk_size, overlap)
    return [chunk.text for chunk in _pack(_units(_normalise(text), 1, chunk_size), chunk_size, overlap)]


def chunk_pages(pages: list[tuple[int, str]], chunk_size: int = 800, overlap: int = 150) -> list[Chunk]:
    """Chunk a document given as (page_number, text) pairs, keeping each chunk's page number."""
    overlap = _validate(chunk_size, overlap)
    full = ""
    offsets: list[int] = []  # offset in `full` where each page starts
    numbers: list[int] = []
    for page_number, page_text in pages:
        normalised = _normalise(page_text)
        if not normalised:
            continue
        if full:
            full += " "
        offsets.append(len(full))
        numbers.append(page_number)
        full += normalised

    units: list[tuple[str, int]] = []
    for start, sentence in _sentences(full):
        page = numbers[bisect.bisect_right(offsets, start) - 1]
        pieces = _split_long(sentence, chunk_size) if len(sentence) > chunk_size else [sentence]
        units.extend((piece, page) for piece in pieces)
    return _pack(units, chunk_size, overlap)
