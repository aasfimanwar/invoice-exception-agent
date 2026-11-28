"""Measure the peak memory of a command's whole process tree (for RESULTS.md)."""

from __future__ import annotations

import time

import psutil


def tree_rss(proc: psutil.Process) -> int:
    total = 0
    for p in (proc, *proc.children(recursive=True)):
        try:
            total += p.memory_info().rss
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return total


def measure(command: list[str], interval: float = 0.05) -> tuple[int, float, int]:
    """Return (peak resident bytes across the process tree, wall seconds, exit code)."""
    start = time.perf_counter()
    child = psutil.Popen(command)
    peak = 0
    while child.poll() is None:
        peak = max(peak, tree_rss(child))
        time.sleep(interval)
    return peak, time.perf_counter() - start, int(child.returncode)
