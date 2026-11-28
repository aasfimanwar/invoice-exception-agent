from __future__ import annotations

from invoice_agent.bm25 import BM25Index, tokenise

DOCS = [
    ("dup", "exact duplicate invoice same supplier same number held and rejected"),
    ("bank", "bank details mismatch hold for human review master record"),
    ("price", "price difference within two percent per line may be approved"),
    ("empty", ""),
]


def test_tokenise_lowercases_and_splits() -> None:
    assert tokenise("PM-2: Price, 2%!") == ["pm", "2", "price", "2"]


def test_ranks_the_matching_document_first() -> None:
    index = BM25Index(DOCS)
    assert index.search("duplicate invoice number", 3)[0].doc_id == "dup"
    assert index.search("bank account details differ", 3)[0].doc_id == "bank"
    assert index.search("price variance percent", 3)[0].doc_id == "price"


def test_respects_k_and_ignores_unknown_terms() -> None:
    index = BM25Index(DOCS)
    assert len(index.search("invoice price bank", 2)) == 2
    assert index.search("zebra", 3) == []
    assert index.search("", 3) == []
    assert index.search("invoice", 0) == []


def test_is_deterministic_with_stable_tie_breaks() -> None:
    twin = BM25Index([("a", "same words here"), ("b", "same words here")])
    assert [h.doc_id for h in twin.search("same words", 2)] == ["a", "b"]
    assert BM25Index(DOCS).search("invoice", 3) == BM25Index(DOCS).search("invoice", 3)


def test_empty_index_is_safe() -> None:
    assert BM25Index([]).search("anything", 3) == []
