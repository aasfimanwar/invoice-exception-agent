"""A small, typed BM25 index (Okapi) for policy retrieval. No dependencies, deterministic."""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

_TOKEN = re.compile(r"[a-z0-9]+")


def tokenise(text: str) -> list[str]:
    return _TOKEN.findall(text.lower())


@dataclass(frozen=True)
class Hit:
    doc_id: str
    score: float


class BM25Index:
    def __init__(
        self, docs: Sequence[tuple[str, str]], *, k1: float = 1.5, b: float = 0.75
    ) -> None:
        """`docs` is a sequence of (doc_id, text). Ties are broken by insertion order."""
        self._ids = [doc_id for doc_id, _ in docs]
        self._terms = [Counter(tokenise(text)) for _, text in docs]
        self._lengths = [sum(c.values()) for c in self._terms]
        self._avg = sum(self._lengths) / len(docs) if docs else 0.0
        self._k1, self._b = k1, b
        df: Counter[str] = Counter()
        for counts in self._terms:
            df.update(counts.keys())
        n = len(docs)
        self._idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}

    def search(self, query: str, k: int = 3) -> list[Hit]:
        terms = [t for t in tokenise(query) if t in self._idf]
        scored: list[tuple[float, int]] = []
        for i, counts in enumerate(self._terms):
            norm = 1 - self._b + self._b * self._lengths[i] / self._avg if self._avg else 1.0
            score = 0.0
            for term in terms:
                tf = counts.get(term, 0)
                if tf:
                    score += self._idf[term] * tf * (self._k1 + 1) / (tf + self._k1 * norm)
            if score > 0:
                scored.append((score, i))
        scored.sort(key=lambda pair: (-pair[0], pair[1]))
        return [Hit(self._ids[i], round(score, 4)) for score, i in scored[: max(k, 0)]]
