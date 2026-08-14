"""
retriever.py
Hybrid multimodal retrieval: combines image-similarity and
text-similarity search results into a single ranked list, with
optional metadata filtering (budget, room type, style).
"""

from typing import Optional

from PIL import Image

import config
from embeddings import embed_image, embed_text
from utils import setup_logger
from vector_store import get_collections

logger = setup_logger(__name__)


def _build_where(filters: Optional[dict]) -> Optional[dict]:
    """Translate a simple filter dict into a Chroma 'where' clause."""
    if not filters:
        return None
    clauses = []
    if filters.get("room_type"):
        clauses.append({"room_type": filters["room_type"]})
    if filters.get("style"):
        clauses.append({"style": filters["style"]})
    if filters.get("max_budget") is not None:
        clauses.append({"budget": {"$lte": float(filters["max_budget"])}})
    if not clauses:
        return None
    return clauses[0] if len(clauses) == 1 else {"$and": clauses}


def _fuse(image_hits: dict, text_hits: dict, top_k: int) -> list:
    """Weighted reciprocal-rank fusion across the two result sets."""
    scores: dict = {}
    records: dict = {}

    def add(hits, weight):
        ids = hits.get("ids", [[]])[0]
        metas = hits.get("metadatas", [[]])[0]
        for rank, (doc_id, meta) in enumerate(zip(ids, metas)):
            scores[doc_id] = scores.get(doc_id, 0.0) + weight / (rank + 1)
            records[doc_id] = meta

    add(image_hits, config.IMAGE_WEIGHT)
    add(text_hits, config.TEXT_WEIGHT)

    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)[:top_k]
    return [{"id": doc_id, "score": score, **records[doc_id]} for doc_id, score in ranked]


def hybrid_retrieve(
    image: Image.Image,
    prompt: str,
    top_k: int = None,
    filters: Optional[dict] = None,
) -> list:
    """
    Retrieve the top-k most relevant interior-design examples for the
    given room image and text prompt, optionally filtered by metadata.
    Falls back gracefully to whichever collection actually has data.
    """
    top_k = top_k or config.TOP_K
    image_collection, text_collection = get_collections()
    where = _build_where(filters)

    empty_hits = {"ids": [[]], "metadatas": [[]]}

    image_hits = empty_hits
    if image_collection.count() > 0:
        image_hits = image_collection.query(
            query_embeddings=[embed_image(image)], n_results=top_k, where=where
        )

    text_hits = empty_hits
    if text_collection.count() > 0:
        text_hits = text_collection.query(
            query_embeddings=[embed_text(prompt)], n_results=top_k, where=where
        )

    results = _fuse(image_hits, text_hits, top_k)
    logger.info(f"Retrieved {len(results)} design examples (top_k={top_k})")
    return results
