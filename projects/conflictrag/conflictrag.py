"""conflictrag — disagreement is returned as a table."""
from __future__ import annotations


def resolve(statements: list[dict]) -> dict:
    if len(statements) < 2:
        raise ValueError("at least two statements required")
    topics = {row["topic"] for row in statements}
    if len(topics) != 1:
        raise ValueError("statements must share one topic")
    values = []
    table = []
    for row in statements:
        if not str(row.get("source", "")).strip() or not str(row.get("value", "")).strip():
            raise ValueError("source and value required")
        values.append(row["value"])
        table.append({"source": row["source"], "value": row["value"]})
    if len(set(values)) == 1:
        return {"kind": "agree", "topic": statements[0]["topic"], "value": values[0]}
    return {"kind": "conflict", "topic": statements[0]["topic"], "table": table}
