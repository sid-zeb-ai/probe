# Tools

Stdlib-only Python (3.10+), no dependencies — so they run anywhere a probe might
be exercised (CI, a notebook, a cloud agent).

## `validate_verdict.py`

Validate that a probe's output conforms to [`verdict@v1`](../spec/verdict.schema.json).

```bash
python tools/validate_verdict.py verdict.json     # from a file
some-probe ... | python tools/validate_verdict.py # from stdin
```

Exit `0` = valid, `1` = invalid (errors on stderr). Checks the four required
fields, `score ∈ 0..1`, `verdict ∈ {pass,fail,partial}`, a non-empty
`rationale`, and rejects any field outside the contract.

## `lint_probe.py`

Check a probe directory against the packaging rules in
[the standard](../spec/README.md) (§3 & §7).

```bash
python tools/lint_probe.py probes/migration-rowcount-parity
python tools/lint_probe.py probes/*               # lint several
```

Verifies `PROBE.md` exists at the root; frontmatter has `name`, `description`,
and a valid `mode`; `name` is lowercase-hyphenated; and every file in `scripts:`
exists inside the probe's own `scripts/` folder (self-contained, no host
imports). Exit `0` = clean.
