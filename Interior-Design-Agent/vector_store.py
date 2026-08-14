"""
vector_store.py
ChromaDB-backed storage for the interior-design knowledge base.

Two collections are kept in sync by shared record id:
  - design_images -> OpenCLIP image embeddings
  - design_text   -> Sentence-Transformer text embeddings

Run this file directly to (re)build both collections from
data/metadata.csv:

    python vector_store.py
"""

from pathlib import Path

import chromadb

import config
from embeddings import embed_image, embed_text, record_text
from image_processing import load_image
from utils import load_metadata, setup_logger

logger = setup_logger(__name__)


def get_client() -> "chromadb.PersistentClient":
    return chromadb.PersistentClient(path=config.CHROMA_DIR)


def get_collections():
    client = get_client()
    image_collection = client.get_or_create_collection(
        name=config.IMAGE_COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
    )
    text_collection = client.get_or_create_collection(
        name=config.TEXT_COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
    )
    return image_collection, text_collection


def _row_metadata(row) -> dict:
    return {
        "room_type": str(row["room_type"]),
        "style": str(row["style"]),
        "color_palette": str(row["color_palette"]),
        "furniture": str(row["furniture"]),
        "materials": str(row["materials"]),
        "lighting": str(row["lighting"]),
        "budget": float(row["budget"]),
        "caption": str(row["caption"]),
        "image_path": str(row["image_path"]),
    }


def build_index():
    """Ingest data/metadata.csv into both Chroma collections."""
    df = load_metadata()
    image_collection, text_collection = get_collections()

    text_ids, text_embeds, text_docs, text_metas = [], [], [], []
    image_ids, image_embeds, image_metas = [], [], []

    for _, row in df.iterrows():
        row_id = str(row["id"])
        meta = _row_metadata(row)

        text_doc = record_text(row)
        text_ids.append(row_id)
        text_embeds.append(embed_text(text_doc))
        text_docs.append(text_doc)
        text_metas.append(meta)

        image_path = Path(config.IMAGES_DIR) / row["image_path"]
        if image_path.exists():
            image = load_image(image_path)
            image_ids.append(row_id)
            image_embeds.append(embed_image(image))
            image_metas.append(meta)
        else:
            logger.warning(
                f"Skipping image embedding for id={row_id}: {image_path} not found"
            )

    if text_ids:
        text_collection.upsert(
            ids=text_ids,
            embeddings=text_embeds,
            documents=text_docs,
            metadatas=text_metas,
        )
        logger.info(
            f"Indexed {len(text_ids)} records into '{config.TEXT_COLLECTION_NAME}'"
        )

    if image_ids:
        image_collection.upsert(
            ids=image_ids, embeddings=image_embeds, metadatas=image_metas
        )
        logger.info(
            f"Indexed {len(image_ids)} records into '{config.IMAGE_COLLECTION_NAME}'"
        )
    else:
        logger.warning(
            "No images were indexed. Add photos to data/images/ matching "
            "the image_path column in metadata.csv, then re-run this script. "
            "Text-only retrieval will still work in the meantime."
        )


if __name__ == "__main__":
    build_index()
