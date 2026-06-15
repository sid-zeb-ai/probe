#!/usr/bin/env python3
"""Diff per-table row counts between a target and a source store.

Helper for the migration-rowcount-parity probe. Given the row counts pulled from
each side, compute the parity score and the list of mismatches. The actual
count-fetching is host-specific (driver per connection string) and lives behind
`_count_rows`, stubbed below.

Usage:
    echo '{"source": "...", "target": "...", "tables": ["ORDERS", ...]}' \
        | python diff_rowcounts.py
Emits a verdict@v1 to stdout.
"""
import json
import sys


def _count_rows(connection: str, table: str) -> int:
    """Return the row count for `table` in `connection`.

    Stubbed: wire in your driver. Must be read-only.
    """
    raise NotImplementedError("Wire a read-only DB driver here.")


def diff(source: str, target: str, tables: list[str]) -> dict:
    mismatches = []
    matching = 0
    for table in tables:
        src = _count_rows(source, table)
        tgt = _count_rows(target, table)
        if src == tgt:
            matching += 1
        else:
            mismatches.append({"table": table, "src": src, "tgt": tgt})

    total = len(tables)
    score = matching / total if total else 0.0
    if matching == total:
        verdict = "pass"
    elif matching == 0:
        verdict = "fail"
    else:
        verdict = "partial"

    return {
        "score": round(score, 4),
        "verdict": verdict,
        "rationale": f"{matching}/{total} tables match exactly.",
        "evidence": mismatches,
    }


def main() -> int:
    payload = json.load(sys.stdin)
    verdict = diff(payload["source"], payload["target"], payload["tables"])
    json.dump(verdict, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
