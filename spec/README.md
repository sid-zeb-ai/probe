# The Probe Standard

> **Status:** Open standard proposal · v0.1
> **Scope:** This document defines the *portable* standard only. It says nothing
> about who runs a probe, what triggers it, or where verdicts are persisted —
> those are host concerns, left deliberately out so a probe runs unchanged in
> anyone's pipeline.

A *skill* says **how to do** a task. There is no equally portable object that
says **how to tell whether it was done well**. This standard defines one — the
**Probe**: an evaluation skill that ends in a structured **Verdict**, paired
with a **Corpus** of task instances it runs against.

The whole standard is three nouns and one rule.

| Object | What it is | Lives in |
| --- | --- | --- |
| **Probe** | A skill that scores an output and emits a `Verdict`. The *metric*. | This repo (`probes/`) |
| **Corpus** | A versioned set of task instances the probe runs against. The *data*. | A separate repo ([`probe-corpus`](#5-the-corpus)) |
| **Verdict** | The one shared contract every probe exits through. | [`verdict.schema.json`](./verdict.schema.json) |

**The one rule:** a Probe must terminate by emitting a `Verdict` that validates
against [`verdict@v1`](./verdict.schema.json). Everything else a Probe does is
just a skill — markdown instructions, progressive disclosure, arbitrary
scripts, any methodology.

---

## 1. A Probe is a pure function

The most important property for portability:

```
probe( task, output, reference? ) → Verdict
```

A Probe **does not** run an agent, a variant, or a task. It receives an output
that *already exists* and returns a judgment. Whether that `output` came from an
agent, a human, a CI job, or a shell script is none of the probe's business.
Because a probe never produces the thing it scores, it is trivially portable:
the host supplies the inputs, the probe returns a verdict. **No execution model
leaks into the standard.**

This is the same separation [DSPy](https://dspy.ai) draws between *metric* and
*trainset*, and it is what makes optimization tractable. Conflating them — one
"evaluation corpus" object — means re-authoring scoring logic every time the
dataset changes, and you can't swap metrics to test a hypothesis.

## 2. The two modes

Underneath every probe, regardless of domain, there are only two operations. A
probe declares which one it is in frontmatter so it self-describes:

| `mode` | What it does | Needs a reference? | Example |
| --- | --- | --- | --- |
| `validate` | Judge an output against a rule or spec, with no second artifact. | No | "Does the generated SQL run without error and return non-empty?" |
| `compare` | Judge an output against a reference artifact. | Yes | "Do target row counts & checksums match the source?" |

## 3. Authoring a Probe

A Probe is authored like any skill: a `PROBE.md` with frontmatter and a body,
optionally with a `scripts/` folder. The **`description`** is load-bearing — it
is the one line an agent reads at the disclosure boundary to decide *when* to
reach for this probe, exactly as a skill's description works.

```markdown
---
name: migration-rowcount-parity
description: >
  Score a completed migration by comparing target row counts & checksums
  against the source. Use after a pipeline run, when you need to confirm
  data parity.
mode: compare                       # validate | compare
scripts:
  - scripts/diff_rowcounts.py
---

# Migration Row-Count Parity

Compare every table in the target against the source after a pipeline run.
You are given the task, the produced output, and a reference (the source).
Read `scripts/` only when you reach the diffing step. Terminate by emitting
a Verdict.
```

Frontmatter fields:

| Field | Required | Notes |
| --- | --- | --- |
| `name` | yes | Lowercase, hyphenated. Identifies the probe; combined with a semver tag forms `name@semver`. |
| `description` | yes | One line. *When* to reach for this probe — the disclosure trigger. |
| `mode` | yes | `validate` or `compare`. The only field beyond the skill format. |
| `scripts` | no | Files the probe references. Must live inside the probe's own `scripts/` folder. |

There is only one contract, so a probe does **not** restate it — it emits a
verdict *because* it is a probe.

## 4. The Verdict contract

One schema. Every probe, no matter its internal methodology, exits through it.

```json
{
  "score":     0.94,
  "verdict":   "partial",
  "rationale": "31/33 tables match exactly; ORDERS off by 14 rows",
  "evidence":  [
    { "table": "ORDERS", "src": 10402, "tgt": 10388 }
  ]
}
```

Four fields. That is the whole contract:

| Field | Type | Purpose |
| --- | --- | --- |
| `score` | number `0..1` | Gives an optimizer a gradient. |
| `verdict` | `pass` \| `fail` \| `partial` | Gives humans & gates a yes/no. |
| `rationale` | string | What a reflective optimizer reads to decide *what* to change. |
| `evidence` | any (free-form) | Whatever backs the score; makes it auditable. |

Nothing else is required. No `mode` (the probe already knows it). No `cost`
(that's host telemetry). No provenance (a host stamps which probe/case produced
the verdict when it persists it). The probe author types four keys.

A Verdict is **emitted, not stored**. The standard's responsibility ends the
instant the probe emits a `verdict@v1` — to stdout, as a return value, as a tool
result. By default a verdict is **ephemeral**. The standard deliberately does
*not* mandate a database, a file path, or an event bus; the moment it does, it
stops being portable. What a host does with the emitted verdict — drop it, gate
a build on it, write it to a run-history store — is up to that host.

See [`verdict.schema.json`](./verdict.schema.json) for the machine-checkable
definition, and [`../tools/validate_verdict.py`](../tools/validate_verdict.py)
to validate a verdict against it.

## 5. The Corpus

A Corpus is two things:

1. A **manifest** (`corpus.yaml`) naming the probe(s) that score it by default,
   and
2. A flat set of **case files** — one JSON file per task instance.

```yaml
# corpus.yaml — the manifest
name: migrations
version: v1.4.0

# the probe(s) the corpus author recommends. a host MAY override.
probes:
  - migration-rowcount-parity@^2.0.0

cases: cases/*.json
```

```json
// cases/case-014.json — one task instance
{
  "id": "case-014",
  "task": {
    "spec": "migrate ORDERS, CUSTOMERS, LINE_ITEMS to warehouse",
    "source": "conn://legacy-oracle",
    "target": "conn://snowflake-wh"
  },
  "reference": "conn://legacy-oracle"
}
```

A case carries just `id`, the `task` (the input), and — only for `compare`
probes — an optional `reference`. The reference's shape is whatever the probe
expects: a frozen gold value, or a pointer to derive truth live. The standard
doesn't care. Cases are plain JSON so any host or language can read them; the
manifest is YAML for human authoring. **No required fields beyond those.**

The corpus author *recommends* probes; **nothing here says when, or by whom, a
probe runs.** A corpus + probe is inert data and behavior until a host picks
them up. That gap is deliberate — it is exactly where a host plugs in.

> Corpora are large, independently versioned datasets, so they live in their own
> repository — **[`probe-corpus`](https://github.com/zeb/probe-corpus)** —
> rather than in this repo. One corpus can be scored by many probes; one probe
> can score many corpora. See [`../corpus/README.md`](../corpus/README.md).

## 6. Repeatability is a host concern — not a probe field

Not every score is repeatable. A row-count diff is exact; "did the UI look
right" judged by a model is not. An optimizer that treats both as equally
trustworthy chases noise — so a host benefits from knowing how repeatable a
probe is.

**But that is not something the probe author types.** The standard deliberately
has **no `determinism` field**: it would force every author — including
community contributors — to self-classify their own statistical behavior just
to publish, and a host can simply *measure* it (run the probe twice, observe the
variance). This spectrum is a **mental model**, not schema:

| Tier | Behavior | How a host treats it |
| --- | --- | --- |
| **deterministic** | Same inputs → same score, always. Row counts, checksums, exit codes, schema diffs, exact-match. | Trust a single run. |
| **programmatic-fuzzy** | Algorithmic but tolerance-based: numeric within ε, set overlap (F1/Jaccard), structural similarity, a flaky-edged test suite. | Trust with light repetition. |
| **model-judged** | An LLM judges quality against a rubric. Real signal, real variance. | Sample N times and aggregate; treat single scores as soft. |
| **human-anchored** | A human verdict, captured once and stored in the corpus as gold. | Scarce and authoritative; used to *calibrate* model-judged probes, not run in the hot loop. |

## 7. Packaging

For probes to be shared, the standard fixes only what makes a probe
**self-contained and portable** — so it can be dropped into any host, registry,
or git repo and still work:

- A probe is a **directory** containing `PROBE.md` plus any `scripts/` it
  references — no external state, no host imports.
- It is identified by `name@semver` and carries a `description`.
- A corpus is a `corpus.yaml` manifest plus a folder of JSON cases — equally
  self-contained.
- **That is the entire packaging spec.** How a host stores, versions, or
  distributes these (a registry, a git submodule, object storage, a shared
  community index) is out of scope — deliberately, so no host's storage model is
  privileged.

Because a probe + corpus carry no host coupling, a probe authored by one team
runs unchanged in anyone else's pipeline. A **community index** of probes &
corpora becomes possible precisely because none of them reference where they
live.

## 8. Run lifecycle

Because a probe is a pure function, the portable lifecycle is three steps. It
says nothing about producing the output, who triggers it, or where the verdict
goes:

```
01 · INVOKE   Host hands the probe its inputs: task, output, reference? (the
              host supplies an already-produced output; the probe does not
              create it).
02 · SCORE    Probe runs its methodology — diff, click-through, judge. The host
              samples more if it observes the probe is noisy.
03 · EMIT     Probe returns verdict@v1 (stdout / return value). Ephemeral. The
              standard's responsibility ends here.
```

A **corpus run** is just this loop over cases — emitting one verdict per case,
plus an **aggregate** verdict (mean score, pass-rate). Both are emitted; neither
is stored by the standard. Everything before "invoke" and after "emit" is the
host's job.
