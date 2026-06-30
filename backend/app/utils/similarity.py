"""TF-IDF cosine similarity, implemented from scratch.

Kept dependency-free (no scikit-learn) both to stay lightweight and to make the
scoring logic transparent and unit-testable. This powers bullet/project ranking
and the resume-vs-job match component of the ATS score.
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Sequence

from app.utils.keyword_ranker import STOPWORDS, tokenize


def _term_freq(tokens: Sequence[str]) -> dict[str, float]:
    if not tokens:
        return {}
    counts = Counter(tokens)
    total = len(tokens)
    return {term: count / total for term, count in counts.items()}


def _inverse_doc_freq(docs: Sequence[Sequence[str]]) -> dict[str, float]:
    n = len(docs)
    df: Counter[str] = Counter()
    for doc in docs:
        for term in set(doc):
            df[term] += 1
    # Smoothed IDF so terms present in every document still carry weight.
    return {term: math.log((1 + n) / (1 + count)) + 1.0 for term, count in df.items()}


def _clean_tokens(text: str) -> list[str]:
    return [t for t in tokenize(text) if t not in STOPWORDS and len(t) > 1]


def _tfidf_vector(
    tokens: Sequence[str], idf: dict[str, float]
) -> dict[str, float]:
    tf = _term_freq(tokens)
    return {term: freq * idf.get(term, 0.0) for term, freq in tf.items()}


def _cosine(a: dict[str, float], b: dict[str, float]) -> float:
    if not a or not b:
        return 0.0
    common = set(a) & set(b)
    dot = sum(a[t] * b[t] for t in common)
    norm_a = math.sqrt(sum(v * v for v in a.values()))
    norm_b = math.sqrt(sum(v * v for v in b.values()))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


def cosine_similarity(text_a: str, text_b: str) -> float:
    """Return TF-IDF cosine similarity in ``[0, 1]`` for two raw strings."""
    tokens_a = _clean_tokens(text_a)
    tokens_b = _clean_tokens(text_b)
    idf = _inverse_doc_freq([tokens_a, tokens_b])
    return _cosine(_tfidf_vector(tokens_a, idf), _tfidf_vector(tokens_b, idf))


def rank_against(query: str, documents: Sequence[str]) -> list[tuple[int, float]]:
    """Rank ``documents`` by TF-IDF similarity to ``query``.

    Returns ``(index, score)`` tuples sorted by score descending. IDF is computed
    over the corpus of query + documents so rare, distinctive terms dominate.
    """
    query_tokens = _clean_tokens(query)
    doc_tokens = [_clean_tokens(d) for d in documents]
    idf = _inverse_doc_freq([query_tokens, *doc_tokens])
    query_vec = _tfidf_vector(query_tokens, idf)

    scored = [
        (i, _cosine(query_vec, _tfidf_vector(tokens, idf)))
        for i, tokens in enumerate(doc_tokens)
    ]
    scored.sort(key=lambda pair: pair[1], reverse=True)
    return scored
