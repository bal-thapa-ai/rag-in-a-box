from __future__ import annotations

import os

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.mark.skipif(
    not os.getenv("OPENAI_API_KEY"),
    reason="OPENAI_API_KEY not set; skipping integration test that calls embeddings/LLM.",
)
def test_ingest_then_query_returns_similarity_scores() -> None:
    client = TestClient(app)

    # 1) Ingest some text
    ingest_payload = {
        "text": "LangChain is a framework for building applications with LLMs. "
                "It helps with prompting, retrieval, and tool calling.",
        "doc_id": "test-doc-1",
        "metadata": {"source": "pytest"},
        "chunk_size": 200,
        "chunk_overlap": 20,
    }
    res_ingest = client.post("/ingest", json=ingest_payload)
    assert res_ingest.status_code == 200, res_ingest.text

    ingest_data = res_ingest.json()
    assert ingest_data["doc_id"] == "test-doc-1"
    assert ingest_data["chunks_added"] >= 1

    # 2) Query that doc_id
    query_payload = {
        "query": "What is LangChain?",
        "doc_id": "test-doc-1",
        "top_k": 5,
        "min_score": 0.0,
        "return_sources": True,
    }
    res_query = client.post("/query", json=query_payload)
    assert res_query.status_code == 200, res_query.text

    q = res_query.json()
    assert "answer" in q
    assert q["doc_id"] == "test-doc-1"
    assert isinstance(q.get("sources"), list)

    # 3) Contract checks: score exists and is similarity in [0,1]
    if q["sources"]:
        for s in q["sources"]:
            assert "score" in s
            score = float(s["score"])
            assert 0.0 <= score <= 1.0
