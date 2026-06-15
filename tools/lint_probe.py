#!/usr/bin/env python3
"""Lint a Probe directory for conformance with the standard.

Checks the packaging rules from spec/README.md 3 & 7:
  - PROBE.md exists at the directory root
  - frontmatter has name, description, mode (validate|compare)
  - name is lowercase-hyphenated
  - every file listed in `scripts:` exists inside the probe's own scripts/ folder
    (no external state, no host imports)

Stdlib-only — no YAML dependency; parses the simple frontmatter we require.

Usage:
    python tools/lint_probe.py probes/migration-rowcount-parity
    python tools/lint_probe.py probes/*          # lint several

Exit code 0 = all clean; 1 = at least one problem.
"""
import os
import re
import sys

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
VALID_MODES = {"validate", "compare"}


def _split_frontmatter(text: str) -> str | None:
    """Return the YAML frontmatter block, or None if absent."""
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end == -1:
        return None
    return text[3:end].strip("\n")


def _parse_frontmatter(block: str) -> dict:
    """Minimal parse: top-level `key: value` and `key:` + `- item` lists.

    Sufficient for the fields the standard requires; not a general YAML parser.
    """
    data: dict = {}
    # The key most recently seen with an empty value — the next `- item` lines
    # attach to it as a list, the next indented lines fold into it as a scalar.
    pending_key = None
    for raw in block.splitlines():
        line = raw.rstrip()
        if not line or line.lstrip().startswith("#"):
            continue
        stripped = line.lstrip()
        if stripped.startswith("- ") and pending_key:
            existing = data.get(pending_key)
            if not isinstance(existing, list):
                existing = []
                data[pending_key] = existing
            item = stripped[2:].strip()
            if not (item.startswith('"') or item.startswith("'")):
                item = re.split(r"\s+#", item, maxsplit=1)[0].strip()
            existing.append(item.strip().strip('"').strip("'"))
            continue
        m = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if val in ("", ">", "|", ">-", "|-"):
                # empty / block-scalar / list header — value arrives on later lines
                data[key] = ""
                pending_key = key
            else:
                # strip an inline `# comment` on an unquoted plain scalar
                if not (val.startswith('"') or val.startswith("'")):
                    val = re.split(r"\s+#", val, maxsplit=1)[0].strip()
                data[key] = val.strip().strip('"').strip("'")
                pending_key = None
        elif pending_key and stripped:
            # folded/block scalar continuation line for the pending key
            if isinstance(data.get(pending_key), str):
                joined = (data[pending_key] + " " + stripped).strip()
                data[pending_key] = joined
    return data


def lint(probe_dir: str) -> list[str]:
    errors: list[str] = []
    name = os.path.basename(os.path.normpath(probe_dir))

    if not os.path.isdir(probe_dir):
        return [f"{probe_dir}: not a directory"]

    probe_md = os.path.join(probe_dir, "PROBE.md")
    if not os.path.isfile(probe_md):
        return [f"{name}: missing PROBE.md at directory root"]

    with open(probe_md, encoding="utf-8") as fh:
        text = fh.read()

    block = _split_frontmatter(text)
    if block is None:
        return [f"{name}: PROBE.md has no `---` frontmatter block"]

    fm = _parse_frontmatter(block)

    declared = fm.get("name")
    if not declared:
        errors.append(f"{name}: frontmatter missing `name`")
    elif not NAME_RE.match(declared):
        errors.append(f"{name}: name {declared!r} must be lowercase-hyphenated")

    if not fm.get("description"):
        errors.append(f"{name}: frontmatter missing `description` (the disclosure trigger)")

    mode = fm.get("mode")
    if mode not in VALID_MODES:
        errors.append(f"{name}: mode must be one of {sorted(VALID_MODES)}, got {mode!r}")

    scripts = fm.get("scripts")
    if isinstance(scripts, list):
        for rel in scripts:
            if not rel.startswith("scripts/"):
                errors.append(f"{name}: script {rel!r} must live under this probe's scripts/ folder")
            if os.path.isabs(rel) or ".." in rel.split("/"):
                errors.append(f"{name}: script {rel!r} must be a self-contained relative path")
            elif not os.path.isfile(os.path.join(probe_dir, rel)):
                errors.append(f"{name}: declared script {rel!r} does not exist")

    return errors


def main(argv: list[str]) -> int:
    targets = argv[1:]
    if not targets:
        print("usage: lint_probe.py <probe-dir> [<probe-dir> ...]", file=sys.stderr)
        return 1

    all_errors: list[str] = []
    for target in targets:
        # When invoked via a glob (probes/*), silently skip entries that aren't
        # probe directories — files and dirs without a PROBE.md — so the glob
        # form just works. An explicit non-probe target still errors.
        if len(targets) > 1 and not os.path.isfile(os.path.join(target, "PROBE.md")):
            continue
        errs = lint(target)
        if errs:
            all_errors.extend(errs)
        else:
            print(f"{os.path.basename(os.path.normpath(target))}: clean")

    if all_errors:
        print(file=sys.stderr)
        for err in all_errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
