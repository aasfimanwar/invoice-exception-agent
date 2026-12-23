"""MCP server (stdio) for one case: the same nine tools, same gate, as the direct layer.

    uv run python scripts/mcp_server.py --case C-0002

Speaks MCP on stdin and stdout, so nothing else may print to stdout. No network port.
"""

from __future__ import annotations

import argparse
import asyncio
import sys

from invoice_agent.evalset import load_dataset, load_split
from invoice_agent.mcp_tools import serve_stdio
from invoice_agent.policy_engine import PolicyEngine
from invoice_agent.tools import MockToolLayer


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", required=True, help="case id, for example C-0002")
    args = parser.parse_args()
    if args.case in set(load_split().test):
        sys.exit("refusing to serve a locked test case")
    dataset = load_dataset()
    cases = {c.case_id: c for c in dataset.cases}
    if args.case not in cases:
        sys.exit(f"unknown case {args.case}")
    layer = MockToolLayer(dataset.world, PolicyEngine(), cases[args.case])
    asyncio.run(serve_stdio(layer))


if __name__ == "__main__":
    main()
