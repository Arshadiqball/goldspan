# Goldspan

Goldspan answers a question from a local library and writes `answer.txt` only when a saved exam still retrieves the span you required.

The exam is the piece the Pakistan “ai engineer” posts kept asking for: a retrieval check that fails the run before an answer is saved. The rest of the pipeline is seven existing tools, copied here so this repo runs on its own. Their behavior is unchanged.

1. **silencedetect** stops when the library cannot support the question.
2. **clockrag** keeps chunks that were valid on the date you pass.
3. **contextbudget** packs what fits and records every span that did not fit.
4. **conflictrag** returns a conflict table when two sources disagree.
5. **claimgraph** and **citationcompiler** attach each claim to a span and refuse a citation that does not resolve.
6. **injectionrange** blocks the save when the answer contains the canary token.

A question is supportable when every word longer than three letters appears in a chunk that is valid on that date. That is silencedetect’s rule, and clockrag searches with the same words.

No API key. No hosted model. Python 3.11 or newer and the standard library.

## Run

```bash
python test_goldspan.py
```

Each copied tool still has its own test:

```bash
python projects/clockrag/test_clockrag.py
```

## Save an answer

```python
from goldspan import save

library = [{
    "id": "s1",
    "text": "The stairwell lease renews in March.",
    "valid_from": 20260101,
    "valid_to": 20261231,
}]
exam = [{"question": "The stairwell lease renews in March?", "span_id": "s1"}]
save("out", library, exam[0]["question"], 20260601, 40, exam)
```

`out/answer.txt` is written when `s1` is in the packed context. If the budget drops `s1`, the chunk is outside the date, or the exam is empty, nothing is written.
