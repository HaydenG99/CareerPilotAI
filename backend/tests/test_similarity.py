"""Unit tests for the from-scratch TF-IDF cosine similarity."""

from __future__ import annotations

from app.utils import similarity


def test_identical_text_high_similarity():
    score = similarity.cosine_similarity(
        "python fastapi docker", "python fastapi docker"
    )
    assert score > 0.99


def test_unrelated_text_low_similarity():
    score = similarity.cosine_similarity(
        "python fastapi backend", "gardening watercolor poetry"
    )
    assert score < 0.05


def test_rank_against_orders_by_relevance():
    query = "python fastapi backend api"
    docs = [
        "watercolor painting techniques",
        "built a python fastapi backend api service",
        "general office administration",
    ]
    ranked = similarity.rank_against(query, docs)
    assert ranked[0][0] == 1  # the relevant doc ranks first
    assert ranked[0][1] > ranked[-1][1]


def test_empty_inputs_are_safe():
    assert similarity.cosine_similarity("", "anything") == 0.0
    assert similarity.rank_against("query", []) == []
