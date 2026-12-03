"""contextbudget — pack text to a budget and record what was dropped."""
from __future__ import annotations


def pack(items: list[tuple[str, str]], budget: int) -> dict:
    if budget < 0:
        raise ValueError("budget must be >= 0")
    kept: list[dict] = []
    dropped: list[dict] = []
    used = 0
    seen: set[str] = set()
    for name, text in items:
        if not str(name).strip():
            raise ValueError("span name required")
        if name in seen:
            raise ValueError(f"duplicate span {name}")
        seen.add(name)
        cost = len(text.split()) if text.split() else 1
        if used + cost <= budget:
            kept.append({"name": name, "text": text, "tokens": cost})
            used += cost
        else:
            dropped.append({"name": name, "tokens": cost, "reason": "over budget"})
    prompt = "\n".join(item["text"] for item in kept)
    return {"prompt": prompt, "used": used, "dropped": dropped, "kept": [item["name"] for item in kept]}
