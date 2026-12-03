"""claimgraph — every claim needs a source span or stays unsupported."""
from __future__ import annotations


def split_claims(text: str) -> list[str]:
    parts = [part.strip() for part in text.replace("\n", " ").split(".")]
    return [part for part in parts if part]


def annotate(pairs: list[tuple[str, str | None]]) -> list[dict]:
    graph = []
    for text, source in pairs:
        claim = text.strip()
        if not claim:
            raise ValueError("empty claim")
        span = source.strip() if isinstance(source, str) else ""
        graph.append({"text": claim, "source": span, "supported": bool(span)})
    return graph


def unsupported(graph: list[dict]) -> list[str]:
    return [item["text"] for item in graph if not item["supported"]]
