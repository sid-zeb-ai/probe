#!/usr/bin/env python3
"""Execute a query read-only and report row count + timing.

Helper for the sql-runs-nonempty probe. This is intentionally connector-agnostic
and dependency-light: it shells the result shape the probe needs and lets the
host wire in whatever DB driver its connection string implies. Replace
`_execute` with a real driver for your environment.

Usage:
    echo '{"connection": "...", "sql": "SELECT ..."}' | python run_query.py
Emits to stdout:
    {"rows": <int|null>, "elapsed_ms": <int>, "error": <str|null>}
"""
import json
import sys
import time


def _execute(connection: str, sql: str):
    """Run `sql` against `connection`, return a row count.

    Stubbed: wire in your driver (sqlite3, psycopg, snowflake-connector, ...).
    Must execute read-only and raise on any error.
    """
    raise NotImplementedError(
        "Wire a read-only DB driver for your connection string here."
    )


def main() -> int:
    payload = json.load(sys.stdin)
    connection = payload["connection"]
    sql = payload["sql"]

    start = time.monotonic()
    try:
        rows = _execute(connection, sql)
        result = {
            "rows": int(rows),
            "elapsed_ms": int((time.monotonic() - start) * 1000),
            "error": None,
        }
    except Exception as exc:  # noqa: BLE001 — any failure is a fail verdict
        result = {
            "rows": None,
            "elapsed_ms": int((time.monotonic() - start) * 1000),
            "error": f"{type(exc).__name__}: {exc}",
        }

    json.dump(result, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
