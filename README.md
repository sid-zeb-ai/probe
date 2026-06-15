# Probe

**An open standard for portable evaluation.** A *skill* says how to do a task;
a **Probe** says how to tell whether it was done well. A Probe is an evaluation
skill that ends in a structured **Verdict** — addressable, versionable, reusable,
and usable as an optimizer's objective function.

> 📐 The standard lives in [`spec/`](./spec/README.md). This README is the
> on-ramp for engineers authoring against it.

---

## What a Probe is

A Probe is a **pure function**:

```
probe( task, output, reference? ) → Verdict
```

It is handed an output that *already exists* and returns a judgment. It does not
run an agent, a task, or a pipeline — it only **scores**. That decoupling is
what makes it portable: whether the output came from an agent, a human, a CI
job, or a shell script is none of the probe's business.

The whole standard is three nouns and one rule:

| Object | What it is | Where it lives |
| --- | --- | --- |
| **Probe** | A skill that scores an output. The *metric*. | [`probes/`](./probes/) |
| **Corpus** | A versioned set of task instances. The *data*. | [`probe-corpus`](https://github.com/zeb/probe-corpus) (separate repo) |
| **Verdict** | The one contract every probe emits. | [`spec/verdict.schema.json`](./spec/verdict.schema.json) |

**The rule:** a Probe must terminate by emitting a `Verdict` — `score`,
`verdict`, `rationale`, `evidence`. Four fields. Everything else a probe does is
just a skill: markdown instructions, progressive disclosure, arbitrary scripts,
any methodology.

## About this repository

This repo holds the **standard, example probes, and tooling** — everything an
engineer needs to author and validate a probe. It is intentionally small and
host-agnostic: it says nothing about who runs a probe, what triggers it, or
where verdicts are persisted. Those are host concerns, kept out so a probe runs
unchanged in anyone's pipeline.

**Corpora live in a separate repo** —
[`zeb/probe-corpus`](https://github.com/zeb/probe-corpus) — and
are referenced by name (`name@semver`), never baked in here. Datasets version on
their own cadence; a probe's logic shouldn't churn when the data grows.

## Disclaimer

The example probes in [`probes/`](./probes/) are provided for demonstration and
educational purposes. Their helper scripts stub out the host-specific bits (DB
drivers, connections) on purpose — read and adapt them before relying on them.

## Layout

```
probe/
├── spec/                  # 📐 the standard
│   ├── README.md          #    the portable contract, in prose
│   └── verdict.schema.json#    verdict@v1 — the one machine-checkable contract
├── template/              # 🧱 copy this to start a new probe
│   ├── PROBE.md
│   └── scripts/
├── probes/                # 🔬 example probes (one per mode)
│   ├── sql-runs-nonempty/         #   mode: validate
│   └── migration-rowcount-parity/ #   mode: compare
├── corpus/                # 📁 corpus format + pointer to probe-corpus
│   └── README.md
└── tools/                 # 🛠️ stdlib-only validator + linter
    ├── validate_verdict.py
    └── lint_probe.py
```

## Quick start

**Read the standard** — [`spec/README.md`](./spec/README.md). It's short.

**Author a probe:**

```bash
cp -r template probes/my-probe
$EDITOR probes/my-probe/PROBE.md      # set name, description, mode; write methodology
python tools/lint_probe.py probes/my-probe
```

**Validate a verdict** a probe emitted:

```bash
my-probe ... | python tools/validate_verdict.py
```

Pick the mode that fits:

- **`validate`** — judge an output against a rule, no reference needed. See
  [`probes/sql-runs-nonempty`](./probes/sql-runs-nonempty/).
- **`compare`** — judge an output against a `reference`. See
  [`probes/migration-rowcount-parity`](./probes/migration-rowcount-parity/).

## Creating a basic probe

```markdown
---
name: my-probe-name
description: >
  What this probe scores and WHEN to reach for it — the disclosure trigger.
mode: validate            # validate | compare
---

# My Probe Name

You are handed `task` + `output` (+ `reference` for compare mode). Score it,
then terminate by emitting a verdict@v1.
```

Full template with guidance: [`template/PROBE.md`](./template/PROBE.md).

## Contributing

New probes are welcome — see [`CONTRIBUTING.md`](./CONTRIBUTING.md). In short:
one self-contained directory per probe, a clear `description`, a valid `mode`,
scripts confined to the probe's own `scripts/` folder, and `lint_probe.py` clean.
Corpus contributions go to
[`probe-corpus`](https://github.com/zeb/probe-corpus), not here.

## License

[Apache 2.0](./LICENSE).
