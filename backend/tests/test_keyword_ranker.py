"""Unit tests for deterministic keyword extraction and weighting."""

from __future__ import annotations

from app.utils import keyword_ranker as kr


def test_weight_for_known_and_unknown_terms():
    assert kr.weight_for("Python") == 10.0
    assert kr.weight_for("python") == 10.0
    assert kr.weight_for("underwater basket weaving") == kr.DEFAULT_WEIGHT


def test_tokenize_preserves_tech_punctuation():
    tokens = kr.tokenize("We use C++, C#, and Node.js daily.")
    assert "c++" in tokens
    assert "c#" in tokens
    assert "node.js" in tokens


def test_extract_keywords_ranks_high_weight_terms_first():
    text = "Python Python SQL communication communication communication"
    ranked = dict(kr.extract_keywords(text))
    # Python has higher weight than communication despite lower frequency.
    assert ranked["python"] > ranked["communication"]


def test_extract_keywords_detects_multiword_skill():
    ranked = dict(kr.extract_keywords("Strong machine learning background."))
    assert "machine learning" in ranked


def test_stopwords_excluded():
    ranked = dict(kr.extract_keywords("the the the python"))
    assert "the" not in ranked
    assert "python" in ranked
