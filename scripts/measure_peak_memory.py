"""Run a command and report the peak memory of its whole process tree (for RESULTS.md).

Example: uv run python scripts/measure_peak_memory.py -- uv run pytest -q
"""

from __future__ import annotations

import argparse

from invoice_agent.peakmem import measure


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = [c for c in args.command if c != "--"]
    if not command:
        parser.error("give a command after --")
    peak, seconds, code = measure(command)
    mb = peak / 1024 / 1024
    print(f"peak memory (process tree): {mb:.0f} MB; wall time {seconds:.1f}s; exit {code}")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
