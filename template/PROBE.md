---
name: my-probe-name
description: >
  One line: what this probe scores and WHEN an agent should reach for it.
  This is the disclosure trigger — make it specific. e.g. "Score a completed
  X by checking Y. Use after Z, when you need to confirm W."
mode: validate            # validate (no reference) | compare (against a reference)
# scripts:                # optional — only files inside this probe's scripts/ folder
#   - scripts/check.py
---

# My Probe Name

<!--
  A Probe is a skill with one extra rule: it must terminate by emitting a
  Verdict that validates against verdict@v1 (../../spec/verdict.schema.json).

  A Probe is a PURE FUNCTION: probe(task, output, reference?) -> Verdict.
  It is HANDED an output that already exists. It does NOT produce, run an
  agent, or execute the task — it only scores. The host supplies the inputs.
-->

You are given:

- `task` — the input the output was produced from.
- `output` — the already-produced artifact to score. **You do not create this.**
- `reference` — *(compare mode only)* the artifact to compare against.

## Methodology

Describe how to score, step by step. Use progressive disclosure: keep this body
short and point at `scripts/` only at the step where they're needed, so an agent
doesn't load them until it has to.

1. ...
2. ...

## Emit a Verdict

Terminate by emitting a single `verdict@v1` object. Nothing else after it.

```json
{
  "score": 0.0,
  "verdict": "fail",
  "rationale": "one sentence: why this score",
  "evidence": "free-form — whatever backs the score and makes it auditable"
}
```
