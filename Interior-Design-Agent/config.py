"""
config.py
Centralized configuration and environment management for the
Multimodal RAG Interior Design Recommendation Agent.

All values can be overridden via a .env file in the project root
(copy .env.example to .env and fill in your own values).
"""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
IMAGES_DIR = DATA_DIR / "images"
METADATA_CSV = DATA_DIR / "metadata.csv"
CHROMA_DIR = str(BASE_DIR / os.getenv("CHROMA_DIR", "chroma_db"))
ASSETS_DIR = BASE_DIR / "assets"

# ---------------------------------------------------------------------------
# API keys / LLM (Google Gemini)
# ---------------------------------------------------------------------------
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-3.5-flash")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.4"))
VISION_MODEL = os.getenv("VISION_MODEL", LLM_MODEL)

# ---------------------------------------------------------------------------
# Chat agent (OpenRouter — used by chat_agent.py for follow-up Q&A)
# ---------------------------------------------------------------------------
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")

# ---------------------------------------------------------------------------
# Visual preview generation (Hugging Face — free, no billing required)
# ---------------------------------------------------------------------------
HF_API_TOKEN = os.getenv("HF_API_TOKEN", "")
HF_IMAGE_MODEL = os.getenv("HF_IMAGE_MODEL", "black-forest-labs/FLUX.1-Kontext-dev")
HF_IMAGE_PROVIDER = os.getenv("HF_IMAGE_PROVIDER", "fal-ai")
# ---------------------------------------------------------------------------
# Embeddings
# ---------------------------------------------------------------------------
TEXT_EMBEDDING_MODEL = os.getenv("TEXT_EMBEDDING_MODEL", "all-MiniLM-L6-v2")
CLIP_MODEL_NAME = os.getenv("CLIP_MODEL_NAME", "ViT-B-32")
CLIP_PRETRAINED = os.getenv("CLIP_PRETRAINED", "openai")

# ---------------------------------------------------------------------------
# Retrieval
# ---------------------------------------------------------------------------
TOP_K = int(os.getenv("TOP_K", "5"))
IMAGE_COLLECTION_NAME = "design_images"
TEXT_COLLECTION_NAME = "design_text"
IMAGE_WEIGHT = float(os.getenv("IMAGE_WEIGHT", "0.5"))
TEXT_WEIGHT = float(os.getenv("TEXT_WEIGHT", "0.5"))

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")


def validate_config():
    """Raise a clear, early error if required settings are missing."""
    missing = []
    if not GOOGLE_API_KEY:
        missing.append("GOOGLE_API_KEY")
    if not OPENROUTER_API_KEY:
        missing.append("OPENROUTER_API_KEY")
    if missing:
        raise EnvironmentError(
            f"Missing required environment variable(s): {', '.join(missing)}. "
            "Copy .env.example to .env and fill in your values."
        )