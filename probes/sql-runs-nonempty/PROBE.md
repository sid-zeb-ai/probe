---
name: sql-runs-nonempty
description: >
  Score generated SQL by executing it and checking it runs without error and
  returns a non-empty result set. Use after a text-to-SQL or query-generation
  step, when you need to confirm the query is at least valid and productive —
  no reference answer required.
mode: validate
scripts:
  - scripts/run_query.py
---

# SQL Runs & Non-Empty

A `validate`-mode probe: it judges the output against a rule (runs cleanly,
returns rows) with no second artifact to compare against.

You are given:

- `task` — `{ "connection": "...", "prompt": "the NL request" }`.
- `output` — the generated SQL string. **You do not generate this.**
- `reference` — none (validate mode).

## Methodology

1. Execute the `output` SQL against `task.connection` with a read-only
   connection and a short timeout. Use `scripts/run_query.py` for this step.
2. Score:
   - Errors / syntax failure → `score: 0.0`, `verdict: "fail"`.
   - Runs cleanly but returns **0 rows** → `score: 0.5`, `verdict: "partial"`
     (valid but unproductive — may or may not be intended).
   - Runs cleanly and returns ≥ 1 row → `score: 1.0`, `verdict: "pass"`.
3. Put the row count and any error message in `evidence`.

This probe is **deterministic**: the same SQL against the same data yields the
same verdict, so a host can trust a single run.

## Emit a Verdict

```json
{
  "score": 1.0,
  "verdict": "pass",
  "rationale": "Query executed in 0.4s and returned 128 rows.",
  "evidence": { "rows": 128, "elapsed_ms": 412, "error": null }
}
```
