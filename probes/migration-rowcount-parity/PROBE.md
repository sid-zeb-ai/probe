---
name: migration-rowcount-parity
description: >
  Score a completed migration by comparing target row counts & checksums
  against the source. Use after a pipeline run, when you need to confirm data
  parity between two stores.
mode: compare
scripts:
  - scripts/diff_rowcounts.py
---

# Migration Row-Count Parity

A `compare`-mode probe: it judges the produced output against a reference
artifact (the source store).

You are given:

- `task` — `{ "spec": "...", "source": "conn://...", "target": "conn://..." }`.
- `output` — the completed migration's target connection / manifest of migrated
  tables. **You do not run the migration.**
- `reference` — the source store to compare against (`task.source`).

## Methodology

1. Enumerate the tables named in the migration `output`.
2. For each table, fetch the row count from both target and source. Read
   `scripts/diff_rowcounts.py` only at this diffing step.
3. Score as the fraction of tables that match exactly:
   `score = matching_tables / total_tables`.
   - all match → `verdict: "pass"`
   - none match → `verdict: "fail"`
   - some match → `verdict: "partial"`
4. List every mismatched table in `evidence` with its source/target counts.

This probe is **deterministic** (exact counts), so a host can trust a single
run. A stricter variant could also compare per-table checksums.

## Emit a Verdict

```json
{
  "score": 0.94,
  "verdict": "partial",
  "rationale": "31/33 tables match exactly; ORDERS off by 14 rows.",
  "evidence": [
    { "table": "ORDERS", "src": 10402, "tgt": 10388 }
  ]
}
```
