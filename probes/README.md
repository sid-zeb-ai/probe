# Example Probes

Reference probes that author against [the standard](../spec/README.md). Each is
a self-contained directory: a `PROBE.md` plus any `scripts/` it references, no
host coupling. Copy [`../template/`](../template/) to start a new one.

| Probe | Mode | Scores |
| --- | --- | --- |
| [`sql-runs-nonempty`](./sql-runs-nonempty/) | `validate` | Generated SQL runs cleanly and returns rows — no reference needed. |
| [`migration-rowcount-parity`](./migration-rowcount-parity/) | `compare` | Migrated tables match the source store's row counts. |

## Anatomy of a probe

```
migration-rowcount-parity/
├── PROBE.md                 # frontmatter (name, description, mode) + methodology
└── scripts/                 # files the PROBE.md references
    └── diff_rowcounts.py
```

A probe is identified by `name@semver` and emits a [`verdict@v1`](../spec/verdict.schema.json).
The two modes:

- **`validate`** — judge an output against a rule, no second artifact
  (`sql-runs-nonempty`).
- **`compare`** — judge an output against a `reference`
  (`migration-rowcount-parity`).

## Authoring checklist

- [ ] Directory named after the probe; `PROBE.md` at its root.
- [ ] `description` says *when* to reach for it (the disclosure trigger).
- [ ] `mode` is `validate` or `compare`; `compare` probes read `reference`.
- [ ] Every file in `scripts:` lives inside this probe's own `scripts/` folder —
      no external state, no host imports.
- [ ] The probe **scores** an output it is handed; it never produces one.
- [ ] It terminates by emitting a single `verdict@v1`.
- [ ] Lint it: `python tools/lint_probe.py probes/<name>`.
