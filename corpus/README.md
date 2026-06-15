# Corpus

A **Corpus** is the *data* a probe runs against — kept strictly separate from
the probe (the *metric*), the same way [DSPy](https://dspy.ai) separates a
trainset from a metric. One corpus can be scored by many probes; one probe can
score many corpora.

## Corpora live in their own repo

Corpora are large, independently versioned datasets with their own release
cadence, so they are **not** baked into this repo. They live in:

> **[`zeb/probe-corpus`](https://github.com/zeb/probe-corpus)**

This repo (`probe`) holds the **standard, the probes, and the tooling**.
`probe-corpus` holds the **task instances**. Keeping them apart means a
probe's logic doesn't churn when the dataset grows, and the dataset can version
without touching the probes.

## Format (defined by the standard)

A corpus is a manifest plus a flat folder of JSON cases:

```
migrations/
├── corpus.yaml          # which probes apply, by default + version
└── cases/
    ├── case-014.json    # one task instance (input + optional reference)
    └── case-015.json
```

```yaml
# corpus.yaml — the manifest
name: migrations
version: v1.4.0
probes:                          # recommended probe(s); a host MAY override
  - migration-rowcount-parity@^2.0.0
cases: cases/*.json
```

```json
// cases/case-014.json
{
  "id": "case-014",
  "task": { "spec": "migrate ORDERS, CUSTOMERS to warehouse",
            "source": "conn://legacy-oracle",
            "target": "conn://snowflake-wh" },
  "reference": "conn://legacy-oracle"
}
```

A case carries only `id`, `task` (the input), and — for `compare` probes — an
optional `reference`. See [the standard, §5](../spec/README.md#5-the-corpus) for
the full definition.

> **Authoring a corpus?** Do it in `probe-corpus`, not here. The probes it
> references (e.g. `migration-rowcount-parity@^2.0.0`) are the ones in
> [`../probes/`](../probes/).
