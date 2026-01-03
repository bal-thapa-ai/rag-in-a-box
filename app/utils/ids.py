from __future__ import annotations

import uuid


def new_doc_id() -> str:
    return str(uuid.uuid4())


def chunk_id(doc_id: str, idx: int) -> str:
    return f"{doc_id}:{idx}"
