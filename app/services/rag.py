from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.core.errors import NotFoundAppError, ValidationAppError
from app.services.embeddings import EmbeddingsService
from app.services.llm import LLMService
from app.services.vectorstore import VectorStore
from app.utils.ids import chunk_id, new_doc_id
from app.utils.text import chunk_text


class RAGService:
    def __init__(self) -> None:
        self.vs = VectorStore()
        self.embedder = EmbeddingsService()
        self.llm = LLMService()

    def ingest(
        self,
        text: str,
        doc_id: Optional[str],
        metadata: Optional[Dict[str, Any]],
        chunk_size: int,
        chunk_overlap: int,
    ) -> Dict[str, Any]:
        if not text or not text.strip():
            raise ValidationAppError("text is required.")

        _doc_id = doc_id or new_doc_id()
        meta: Dict[str, Any] = dict(metadata) if metadata else {}
        meta["doc_id"] = _doc_id

        chunks = chunk_text(text, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        if not chunks:
            raise ValidationAppError("No usable text after normalization/chunking.")

        embeddings = self.embedder.embed_texts(chunks)
        ids = [chunk_id(_doc_id, i) for i in range(len(chunks))]
        metadatas = [{**meta, "chunk_index": i} for i in range(len(chunks))]

        self.vs.upsert_chunks(ids=ids, embeddings=embeddings, documents=chunks, metadatas=metadatas)

        return {
            "doc_id": _doc_id,
            "chunks_added": len(chunks),
            "characters": len(text),
            "metadata": meta,
        }

    def query(
        self,
        query: str,
        doc_id: Optional[str],
        top_k: int,
        min_score: float,
        return_sources: bool,
    ) -> Dict[str, Any]:
        if not query or not query.strip():
            raise ValidationAppError("query is required.")

        # Ensure min_score behaves predictably as a similarity threshold
        try:
            min_score_f = float(min_score)
        except Exception:
            raise ValidationAppError("min_score must be a number.")
        if min_score_f < 0.0:
            min_score_f = 0.0
        elif min_score_f > 1.0:
            min_score_f = 1.0

        q_emb = self.embedder.embed_texts([query])[0]
        where = {"doc_id": doc_id} if doc_id else None

        hits = self.vs.query(query_embedding=q_emb, top_k=top_k, where=where)

        # score is already similarity in [0,1] from VectorStore.query()
        filtered = [(cid, txt, score, meta) for (cid, txt, score, meta) in hits if score >= min_score_f]

        # If the user explicitly filtered by doc_id, keep current strict behavior
        if doc_id and not filtered:
            raise NotFoundAppError(
                "No chunks found for doc_id (or all below min_score).",
                {"doc_id": doc_id, "min_score": min_score_f, "top_k": top_k},
            )

        context_blocks: List[str] = []
        sources_out: List[Dict[str, Any]] = []

        for cid, txt, score, meta in filtered:
            context_blocks.append(f"[{cid}] {txt}")
            if return_sources:
                sources_out.append(
                    {
                        "chunk_id": cid,
                        "text": txt,
                        "score": float(score),  # actual numeric similarity score
                        "metadata": meta,
                    }
                )

        # If no context, avoid hallucinating a "confident" answer
        if not context_blocks:
            return {
                "answer": "No relevant context found for this query.",
                "doc_id": doc_id,
                "sources": sources_out if return_sources else [],
                "usage": {"retrieved": 0, "prompt_tokens": 0, "completion_tokens": 0},
            }

        context = "\n\n".join(context_blocks)
        prompt = f"""Use the context below to answer the user question.

CONTEXT:
{context}

QUESTION:
{query}

Answer:
"""

        answer = self.llm.generate(prompt).strip() or "No answer generated."

        return {
            "answer": answer,
            "doc_id": doc_id,
            "sources": sources_out if return_sources else [],
            "usage": {"retrieved": len(filtered), "prompt_tokens": 0, "completion_tokens": 0},
        }
