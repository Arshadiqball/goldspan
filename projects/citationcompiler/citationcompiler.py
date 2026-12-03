"""citationcompiler — an answer with a broken citation does not build."""
from __future__ import annotations


class BuildError(RuntimeError):
    def __init__(self, claims: list[str]) -> None:
        super().__init__("broken citations: " + "; ".join(claims))
        self.claims = claims


def build(claims: list[tuple[str, str | None]], spans: dict[str, str]) -> str:
    if not claims:
        raise ValueError("claims required")
    errors = []
    lines = []
    for text, marker in claims:
        claim = text.strip()
        if not claim:
            raise ValueError("empty claim")
        if not marker or marker not in spans or not str(spans[marker]).strip():
            errors.append(claim)
            continue
        lines.append(f"{claim} [{marker}]")
    if errors:
        raise BuildError(errors)
    return "\n".join(lines)
