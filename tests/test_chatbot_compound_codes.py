"""One written form per compound code, and no evidence from another compound."""

from chatbot.app.retrieval import hybrid
from chatbot.app.retrieval.identifiers import (
    canonical_code,
    chunk_code,
    split_by_code,
)


def _chunk(chunk_id: str, metadata: dict | None = None) -> dict:
    return {"id": chunk_id, "document": chunk_id, "metadata": metadata or {}}


def test_every_code_is_written_one_way():
    assert canonical_code("C03") == "C03"
    assert canonical_code("c3") == "C03"
    assert canonical_code(" C18 ") == "C18"
    assert canonical_code("D14") is None
    assert canonical_code("C123") is None
    assert canonical_code("compound 3") is None
    assert canonical_code(None) is None
    assert canonical_code(3) is None


def test_chunk_code_reads_either_metadata_key():
    assert chunk_code(_chunk("a", {"compound": "C7"})) == "C07"
    assert chunk_code(_chunk("b", {"compound_code": "c18"})) == "C18"
    assert chunk_code(_chunk("c", {"compound": "unknown"})) is None
    assert chunk_code(_chunk("d")) is None


def test_a_record_from_another_compound_is_dropped_not_relabelled():
    chunks = [
        _chunk("statement:S1", {"compound": "C18"}),
        _chunk("statement:S2", {"compound": "C07"}),
        _chunk("statement:S3", {}),
        _chunk("statement:S4", {"compound": "unknown"}),
    ]

    kept, dropped = split_by_code(chunks, "C18")

    assert [chunk["id"] for chunk in kept] == ["statement:S1"]
    assert [chunk["id"] for chunk in dropped] == [
        "statement:S2",
        "statement:S3",
        "statement:S4",
    ]


def test_the_filter_uses_the_written_form():
    assert hybrid._build_where(compound="C3") == {"compound": "C03"}
    assert hybrid._build_where(compound="c18", document_type="synthetic_visit") == {
        "$and": [
            {"compound": "C18"},
            {"document_type": "synthetic_visit"},
        ]
    }
    assert hybrid._build_where(compound=None, document_type="rule_summary") == {
        "document_type": "rule_summary"
    }


def test_evidence_from_another_compound_never_reaches_the_answer(monkeypatch):
    seen = []

    def fake_search(query, n_results, where):
        seen.append(where)

        return [
            _chunk("visit:V1", {"compound": "C18", "document_type": "synthetic_visit"}),
            _chunk("visit:V2", {"compound": "C07", "document_type": "synthetic_visit"}),
        ]

    monkeypatch.setattr(hybrid, "_search", fake_search)

    evidence, dropped = hybrid._retrieve_evidence(
        query="inspection notes",
        compounds=["C3"],
        document_type="synthetic_visit",
        n_results=5,
    )

    assert seen == [
        {"$and": [{"compound": "C03"}, {"document_type": "synthetic_visit"}]}
    ]
    assert [item["id"] for item in evidence] == []
    assert dropped == 2


def test_a_matching_record_keeps_its_own_code(monkeypatch):
    def fake_search(query, n_results, where):
        return [
            _chunk("visit:V1", {"compound": "C18", "document_type": "synthetic_visit"}),
            _chunk("visit:V2", {"compound": "C07", "document_type": "synthetic_visit"}),
        ]

    monkeypatch.setattr(hybrid, "_search", fake_search)

    evidence, dropped = hybrid._retrieve_evidence(
        query="inspection notes",
        compounds=["C18"],
        document_type="synthetic_visit",
        n_results=5,
    )

    assert [item["id"] for item in evidence] == ["visit:V1"]
    assert evidence[0]["compound"] == "C18"
    assert evidence[0]["metadata"]["compound"] == "C18"
    assert dropped == 1


def test_a_short_code_is_read_as_its_own_compound(monkeypatch):
    def fake_understanding(question, last_compound=None):
        return {
            "intent": "project_info",
            "sub_intent": "project_summary",
            "compound": "C3",
            "compounds": ["C3"],
            "rewritten_query": question,
            "needs_clarification": False,
            "clarification_question": "",
            "search_targets": ["structured_data", "text_evidence"],
            "understanding_mode": "keyword_fallback",
        }

    where_seen = []

    def fake_search(query, n_results, where):
        where_seen.append(where)
        return []

    monkeypatch.setattr(hybrid, "understand_query", fake_understanding)
    monkeypatch.setattr(hybrid, "_search", fake_search)
    monkeypatch.setattr(
        hybrid,
        "_retrieve_project_data",
        lambda code: {"compound": code, "compound_profile": None, "latest_kpi": None},
    )

    result = hybrid.retrieve_hybrid("ملخص المشروع C3", n_results=5)

    assert result["compounds"] == ["C03"]
    assert result["compound"] == "C03"
    assert {"compound": "C03"} in where_seen
