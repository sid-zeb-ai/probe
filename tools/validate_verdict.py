#!/usr/bin/env python3
"""Validate a Verdict against verdict@v1.

The Verdict is the one contract every probe emits (../spec/verdict.schema.json).
This validator is stdlib-only — no `jsonschema` dependency — so it runs anywhere
a probe might be exercised (CI, a notebook, a cloud agent).

Usage:
    python tools/validate_verdict.py verdict.json
    probe ... | python tools/validate_verdict.py      # read from stdin

Exit code 0 = valid; 1 = invalid (errors printed to stderr).
"""
import json
import sys

VALID_VERDICTS = {"pass", "fail", "partial"}
REQUIRED = ("score", "verdict", "rationale", "evidence")
ALLOWED = set(REQUIRED)


def validate(verdict: object) -> list[str]:
    """Return a list of validation errors; empty means valid."""
    errors: list[str] = []

    if not isinstance(verdict, dict):
        return [f"verdict must be a JSON object, got {type(verdict).__name__}"]

    for field in REQUIRED:
        if field not in verdict:
            errors.append(f"missing required field: {field!r}")

    extra = set(verdict) - ALLOWED
    if extra:
        errors.append(f"unexpected field(s): {sorted(extra)} (the contract is exactly {list(REQUIRED)})")

    if "score" in verdict:
        score = verdict["score"]
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            errors.append(f"score must be a number, got {type(score).__name__}")
        elif not (0 <= score <= 1):
            errors.append(f"score must be in 0..1, got {score}")

    if "verdict" in verdict:
        v = verdict["verdict"]
        if v not in VALID_VERDICTS:
            errors.append(f"verdict must be one of {sorted(VALID_VERDICTS)}, got {v!r}")

    if "rationale" in verdict:
        r = verdict["rationale"]
        if not isinstance(r, str) or not r.strip():
            errors.append("rationale must be a non-empty string")

    # evidence is free-form by design — any JSON value is acceptable, so we only
    # require its presence (checked above), not its shape.
    return errors


def main(argv: list[str]) -> int:
    if len(argv) > 1:
        with open(argv[1], encoding="utf-8") as fh:
            raw = fh.read()
        source = argv[1]
    else:
        raw = sys.stdin.read()
        source = "<stdin>"

    try:
        verdict = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"{source}: not valid JSON: {exc}", file=sys.stderr)
        return 1

    errors = validate(verdict)
    if errors:
        print(f"{source}: INVALID verdict@v1", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"{source}: valid verdict@v1")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
