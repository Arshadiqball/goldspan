"""clockrag — retrieve only sources valid on a chosen date."""
from __future__ import annotations


def add_chunk(chunks: list[dict], text: str, valid_from: int, valid_to: int) -> dict:
    if not text.strip():
        raise ValueError("text required")
    if valid_to < valid_from:
        raise ValueError("valid_to before valid_from")
    row = {"text": text.strip(), "valid_from": valid_from, "valid_to": valid_to}
    chunks.append(row)
    return row


def query(chunks: list[dict], as_of: int, terms: list[str]) -> list[dict]:
    if not terms or any(not term.strip() for term in terms):
        raise ValueError("terms required")
    wanted = [term.lower() for term in terms]
    hits = []
    for chunk in chunks:
        if not (chunk["valid_from"] <= as_of <= chunk["valid_to"]):
            continue
        haystack = chunk["text"].lower()
        if all(term in haystack for term in wanted):
            hits.append(chunk)
    return hits
