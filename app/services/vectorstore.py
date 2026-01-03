from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple, cast

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.core.config import settings


class VectorStore:
    def __init__(self) -> None:
        self.client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self.collection = self.client.get_or_create_collection(name=settings.chroma_collection)

    def upsert_chunks(
        self,
        ids: Sequence[str],
        embeddings: Sequence[Sequence[float]],
        documents: Sequence[str],
        metadatas: Sequence[Dict[str, Any]],
    ) -> None:
        """
        Chroma's runtime accepts lists, but type stubs can be strict.
        We cast inputs to satisfy static type checkers.
        """
        self.collection.upsert(
            ids=cast(Any, list(ids)),
            embeddings=cast(Any, [list(vec) for vec in embeddings]),
            documents=cast(Any, list(documents)),
            metadatas=cast(Any, list(metadatas)),
        )

    def query(
        self,
        query_embedding: Sequence[float],
        top_k: int,
        where: Optional[Dict[str, Any]] = None,
    ) -> List[Tuple[str, str, float, Dict[str, Any]]]:
        """
        Returns list of (chunk_id, document_text, score, metadata)

        Scoring:
        - Chroma returns "distances" (lower is better).
        - We convert distance -> similarity score (higher is better):
            similarity = 1.0 - distance
        - Similarity is clamped to [0.0, 1.0] so downstream min_score is intuitive.
        """
        query_kwargs: Dict[str, Any] = {
            "query_embeddings": cast(Any, [list(query_embedding)]),
            "n_results": top_k,
            "include": cast(Any, ["documents", "metadatas", "distances"]),
        }
        if where is not None:
            query_kwargs["where"] = cast(Any, where)

        res = self.collection.query(**query_kwargs)

        # Defensive extraction (prevents Optional/None indexing issues)
        ids: List[str] = list((res.get("ids") or [[]])[0] or [])
        docs: List[str] = list((res.get("documents") or [[]])[0] or [])
        metas = cast(List[Dict[str, Any]], list((res.get("metadatas") or [[]])[0] or []))
        dists: List[float] = list((res.get("distances") or [[]])[0] or [])

        out: List[Tuple[str, str, float, Dict[str, Any]]] = []
        n = min(len(ids), len(docs), len(metas), len(dists))

        for i in range(n):
            raw = dists[i]

            # If distance is missing, treat as very poor match
            dist = float(raw) if raw is not None else 1e9

            # Convert distance -> similarity and clamp to [0, 1]
            score = 1.0 - dist
            if score < 0.0:
                score = 0.0
            elif score > 1.0:
                score = 1.0

            meta_i = metas[i] if isinstance(metas[i], dict) else {}
            out.append((ids[i], docs[i], score, cast(Dict[str, Any], meta_i)))

        return out

