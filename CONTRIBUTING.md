# Contributing

This repo holds the **standard, example probes, and tooling**. Corpus
contributions go to
[`probe-corpus`](https://github.com/zeb/probe-corpus), not here.

## Before you start

Read [`spec/README.md`](./spec/README.md). The whole standard is short: a Probe
is a pure function `probe(task, output, reference?) → Verdict`, it only scores
(never produces), and it terminates by emitting a four-field `verdict@v1`.

## Adding a probe

1. Copy the template:
   ```bash
   cp -r template probes/my-probe
   ```
2. Edit `probes/my-probe/PROBE.md`:
   - `name` — lowercase-hyphenated, matching the directory.
   - `description` — one line saying *when* to reach for it (the disclosure
     trigger). This is the load-bearing field.
   - `mode` — `validate` (no reference) or `compare` (against a `reference`).
   - `scripts:` — only files inside `probes/my-probe/scripts/`. No external
     state, no host imports — the probe must be drop-in portable.
3. Keep it a **pure function.** It is handed an output; it must not produce one,
   run an agent, or trigger a task.
4. Make sure it terminates by emitting a single `verdict@v1`.
5. Lint it:
   ```bash
   python tools/lint_probe.py probes/my-probe
   ```

## Checklist

- [ ] Self-contained directory; `PROBE.md` at its root.
- [ ] `description` says *when* to use it.
- [ ] Valid `mode`; `compare` probes actually read `reference`.
- [ ] Scripts confined to the probe's own `scripts/` folder.
- [ ] Probe scores a handed-in output; never produces one.
- [ ] Emits exactly one `verdict@v1` (validate with `tools/validate_verdict.py`).
- [ ] `python tools/lint_probe.py probes/my-probe` is clean.

## Changing the contract

The Verdict contract (`spec/verdict.schema.json`) is the one shared, versioned
surface every probe depends on. Changes to it are breaking by definition —
open an issue to discuss before a PR, and bump the schema version (`verdict@v2`)
rather than mutating `v1`.
