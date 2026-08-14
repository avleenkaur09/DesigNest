"""
embeddings.py
Generates image embeddings (OpenCLIP) and text embeddings
(Sentence-Transformers) used for multimodal retrieval.
"""

from functools import lru_cache

import numpy as np
import open_clip
import torch
from PIL import Image
from sentence_transformers import SentenceTransformer

import config
from utils import setup_logger

logger = setup_logger(__name__)

_DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


@lru_cache(maxsize=1)
def get_text_embedder() -> SentenceTransformer:
    logger.info(f"Loading text embedder: {config.TEXT_EMBEDDING_MODEL}")
    return SentenceTransformer(config.TEXT_EMBEDDING_MODEL, device=_DEVICE)


@lru_cache(maxsize=1)
def get_clip_model():
    logger.info(
        f"Loading CLIP model: {config.CLIP_MODEL_NAME} ({config.CLIP_PRETRAINED})"
    )
    model, _, preprocess = open_clip.create_model_and_transforms(
        config.CLIP_MODEL_NAME, pretrained=config.CLIP_PRETRAINED, device=_DEVICE
    )
    model.eval()
    return model, preprocess


def embed_text(text: str) -> list:
    """Return a list[float] embedding for a piece of text."""
    embedder = get_text_embedder()
    vector = embedder.encode(text, normalize_embeddings=True)
    return vector.tolist()


def embed_image(image: Image.Image) -> list:
    """Return a list[float] CLIP embedding for a PIL image."""
    model, preprocess = get_clip_model()
    tensor = preprocess(image.convert("RGB")).unsqueeze(0).to(_DEVICE)
    with torch.no_grad():
        vector = model.encode_image(tensor)
        vector = vector / vector.norm(dim=-1, keepdim=True)
    return vector.squeeze(0).cpu().numpy().astype(np.float32).tolist()


def record_text(row: dict) -> str:
    """
    Build the text representation of a knowledge-base row that gets
    embedded for text-side retrieval (caption + style + furniture, etc).
    """
    return (
        f"{row.get('caption', '')}. "
        f"Style: {row.get('style', '')}. "
        f"Room type: {row.get('room_type', '')}. "
        f"Furniture: {row.get('furniture', '')}. "
        f"Materials: {row.get('materials', '')}. "
        f"Color palette: {row.get('color_palette', '')}. "
        f"Lighting: {row.get('lighting', '')}."
    )
