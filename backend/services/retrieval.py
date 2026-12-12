"""Pure retrieval helpers: tokenizer, BM25 keyword scoring and reciprocal rank fusion."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Hashable, Sequence

_TOKEN = re.compile(r"[a-z0-9]+")
_STOPWORDS = frozenset(
    "a an the and or but if of to in on at by for with from as is are was were be been being it its this that "
    "these those i you he she we they my your our their what which who whom how when where why do does did "
    "can could should would will shall may might not no than then so such into about over under".split()
)


def tokenize(text: str) -> list[str]:
    return [token for token in _TOKEN.findall(text.lower()) if token not in _STOPWORDS]


class BM25Index:
    """Okapi BM25 over a small in-memory corpus (one user's chunks)."""

    def __init__(self, documents: Sequence[str], k1: float = 1.5, b: float = 0.75) -> None:
        self.k1, self.b = k1, b
        self._tokens = [tokenize(doc) for doc in documents]
        self._term_freqs = [Counter(tokens) for tokens in self._tokens]
        self._lengths = [len(tokens) for tokens in self._tokens]
        self._avg_len = (sum(self._lengths) / len(self._lengths)) if self._lengths else 0.0
        doc_freq: Counter[str] = Counter()
        for freqs in self._term_freqs:
            doc_freq.update(freqs.keys())
        n = len(self._tokens)
        # "+1" inside the log keeps IDF non-negative for terms present in most documents
        self._idf = {term: math.log(1 + (n - df + 0.5) / (df + 0.5)) for term, df in doc_freq.items()}

    def scores(self, query: str) -> list[float]:
        query_terms = tokenize(query)
        result = []
        for freqs, length in zip(self._term_freqs, self._lengths):
            score = 0.0
            for term in query_terms:
                tf = freqs.get(term, 0)
                if not tf:
                    continue
                norm = tf + self.k1 * (1 - self.b + self.b * length / (self._avg_len or 1.0))
                score += self._idf[term] * tf * (self.k1 + 1) / norm
            result.append(score)
        return result

    def ranked(self, query: str) -> list[int]:
        """Document indices best-first, excluding documents that share no query term."""
        scores = self.scores(query)
        order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        return [i for i in order if scores[i] > 0]


def rrf_fuse(rankings: Sequence[Sequence[Hashable]], k: int = 60) -> list[Hashable]:
    """Reciprocal rank fusion: score(d) = sum over rankings of 1 / (k + rank)."""
    fused: dict[Hashable, float] = {}
    for ranking in rankings:
        for position, item in enumerate(ranking, start=1):
            fused[item] = fused.get(item, 0.0) + 1.0 / (k + position)
    return sorted(fused, key=lambda item: fused[item], reverse=True)
