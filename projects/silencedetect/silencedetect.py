"""silencedetect — do not call a model for a question the corpus cannot support."""
from __future__ import annotations


def _words(text: str) -> list[str]:
    words = []
    for raw in text.split():
        word = raw.strip("?.!,;:'()[]").lower()
        if len(word) > 3:
            words.append(word)
    return words


def classify(questions: list[str], corpus: str) -> dict:
    haystack = corpus.lower()
    answerable, silent = [], []
    for question in questions:
        if not question.strip():
            raise ValueError("blank question")
        words = _words(question)
        if words and all(word in haystack for word in words):
            answerable.append(question)
        else:
            silent.append(question)
    return {"answerable": answerable, "silent": silent}


def respond(question: str, corpus: str, model) -> dict:
    groups = classify([question], corpus)
    if question in groups["silent"]:
        return {"called": False, "text": "silent"}
    return {"called": True, "text": model(question)}
