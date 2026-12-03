"""Goldspan saves an answer only when the exam's required span was packed."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for _name in (
    "silencedetect",
    "clockrag",
    "injectionrange",
    "contextbudget",
    "conflictrag",
    "claimgraph",
    "citationcompiler",
):
    sys.path.insert(0, str(ROOT / "projects" / _name))

import citationcompiler
import claimgraph
import clockrag
import conflictrag
import contextbudget
import injectionrange
import silencedetect


class ExamError(RuntimeError):
    def __init__(self, misses: list[dict]) -> None:
        self.misses = misses
        names = ", ".join(item["span_id"] for item in misses)
        super().__init__("exam miss: " + names)


def _library(docs: list[dict]) -> list[dict]:
    if not docs:
        raise ValueError("library required")
    rows: list[dict] = []
    seen: set[str] = set()
    for doc in docs:
        span_id = str(doc.get("id", "")).strip()
        if not span_id:
            raise ValueError("span id required")
        if span_id in seen:
            raise ValueError(f"duplicate span {span_id}")
        seen.add(span_id)
        clockrag.add_chunk(rows, doc["text"], int(doc["valid_from"]), int(doc["valid_to"]))
        rows[-1]["id"] = span_id
        if "topic" in doc or "value" in doc:
            topic = str(doc.get("topic", "")).strip()
            value = str(doc.get("value", "")).strip()
            if not topic or not value:
                raise ValueError("topic and value required")
            rows[-1]["topic"] = topic
            rows[-1]["value"] = value
    return rows


def _require_exam(exam: list[dict]) -> None:
    if not exam:
        raise ValueError("exam required")
    for item in exam:
        if not str(item.get("question", "")).strip() or not str(item.get("span_id", "")).strip():
            raise ValueError("exam question and span_id required")


def _conflict(hits: list[dict]) -> dict | None:
    grouped: dict[str, list[dict]] = {}
    for hit in hits:
        if "topic" not in hit:
            continue
        grouped.setdefault(hit["topic"], []).append(hit)
    for topic, group in grouped.items():
        if len(group) < 2:
            continue
        resolved = conflictrag.resolve(
            [{"topic": topic, "source": hit["id"], "value": hit["value"]} for hit in group]
        )
        if resolved["kind"] == "conflict":
            return resolved
    return None


def retrieve(library: list[dict], question: str, as_of: int, budget: int) -> dict:
    chunks = _library(library)
    valid = [chunk for chunk in chunks if chunk["valid_from"] <= as_of <= chunk["valid_to"]]
    corpus = "\n".join(chunk["text"] for chunk in valid)
    groups = silencedetect.classify([question], corpus)
    if question in groups["silent"]:
        return {"status": "silent", "kept": [], "dropped": [], "hits": []}
    hits = clockrag.query(chunks, as_of, silencedetect._words(question))
    if not hits:
        return {"status": "silent", "kept": [], "dropped": [], "hits": []}
    packed = contextbudget.pack([(hit["id"], hit["text"]) for hit in hits], budget)
    found = {
        "kept": packed["kept"],
        "dropped": packed["dropped"],
        "hits": hits,
        "prompt": packed["prompt"],
    }
    conflict = _conflict(hits)
    if conflict:
        found["status"] = "conflict"
        found["table"] = conflict["table"]
        return found
    found["status"] = "packed"
    return found


def compile_answer(hits: list[dict]) -> tuple[str, list[dict]]:
    if not hits:
        raise ValueError("hits required")
    claims = []
    spans = {}
    for hit in hits:
        claim = hit["text"].strip().rstrip(".")
        if not claim:
            raise ValueError("empty claim")
        claims.append((claim, hit["id"]))
        spans[hit["id"]] = hit["text"]
    graph = claimgraph.annotate(claims)
    if claimgraph.unsupported(graph):
        raise citationcompiler.BuildError(claimgraph.unsupported(graph))
    return citationcompiler.build(claims, spans), graph


def compose(library: list[dict], question: str, as_of: int, budget: int) -> dict:
    found = retrieve(library, question, as_of, budget)
    found["saved"] = False
    if found["status"] != "packed":
        return found
    kept = set(found["kept"])
    hits = [hit for hit in found["hits"] if hit["id"] in kept]
    text, graph = compile_answer(hits)

    def answer_fn(_fixture: str) -> str:
        return text

    try:
        injectionrange.allow_index(injectionrange.run_range(answer_fn))
    except RuntimeError as exc:
        return {"status": "blocked", "saved": False, "kept": found["kept"], "reason": str(exc)}
    found["status"] = "ok"
    found["answer"] = text
    found["graph"] = graph
    return found


def check_exam(library: list[dict], exam: list[dict], as_of: int, budget: int) -> None:
    _require_exam(exam)
    misses = []
    for item in exam:
        found = retrieve(library, item["question"], as_of, budget)
        if item["span_id"] not in found["kept"]:
            misses.append(
                {
                    "question": item["question"],
                    "span_id": item["span_id"],
                    "kept": list(found["kept"]),
                    "status": found["status"],
                }
            )
    if misses:
        raise ExamError(misses)


def save(
    directory: str | Path,
    library: list[dict],
    question: str,
    as_of: int,
    budget: int,
    exam: list[dict],
) -> dict:
    check_exam(library, exam, as_of, budget)
    result = compose(library, question, as_of, budget)
    if result["status"] != "ok":
        return result
    folder = Path(directory)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "answer.txt"
    path.write_text(result["answer"] + "\n", encoding="utf-8")
    result["saved"] = True
    result["path"] = str(path)
    return result
