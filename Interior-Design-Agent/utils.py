"""
utils.py
Shared helper functions used across the pipeline: logging setup,
metadata loading, safe JSON parsing of LLM output, and small
formatting helpers.
"""

import json
import logging
import re
from pathlib import Path

import pandas as pd

import config


def setup_logger(name: str = "interior_agent") -> logging.Logger:
    """Return a configured logger, reusing handlers if already set up."""
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(config.LOG_LEVEL)
    handler = logging.StreamHandler()
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%H:%M:%S",
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.propagate = False
    return logger


logger = setup_logger()

REQUIRED_METADATA_COLUMNS = {
    "id",
    "image_path",
    "caption",
    "room_type",
    "style",
    "color_palette",
    "furniture",
    "materials",
    "lighting",
    "budget",
}


def load_metadata(csv_path: Path = None) -> pd.DataFrame:
    """Load the interior-design knowledge base metadata as a DataFrame."""
    csv_path = Path(csv_path) if csv_path else config.METADATA_CSV
    if not csv_path.exists():
        raise FileNotFoundError(
            f"Metadata file not found at {csv_path}. "
            "Add your dataset at data/metadata.csv before building the index."
        )
    df = pd.read_csv(csv_path)
    missing = REQUIRED_METADATA_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"metadata.csv is missing required column(s): {missing}")
    return df


def _stringify_content(content) -> str:
    """
    Normalize an LLM response's .content into plain text. Some providers
    (including Gemini via langchain_google_genai) return a list of content
    blocks instead of a single string, e.g. [{"type": "text", "text": "..."}],
    sometimes mixed with non-text blocks like "thinking" segments.
    """
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                if item.get("type", "text") == "text" and "text" in item:
                    parts.append(item["text"])
        return "".join(parts)
    return str(content)


def safe_json_parse(text) -> dict:
    """
    Extract and parse a JSON object from an LLM response, even if the
    model wrapped it in markdown fences, added stray text around it, or
    returned a list of content blocks instead of a plain string.
    """
    cleaned = _stringify_content(text).strip()
    cleaned = re.sub(r"^```(json)?", "", cleaned).strip()
    cleaned = re.sub(r"```$", "", cleaned).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        raise ValueError(f"Could not parse JSON from model output:\n{cleaned}")


def format_budget(amount) -> str:
    """Render a numeric budget as a rupee-formatted string."""
    try:
        return f"\u20b9{float(amount):,.0f}"
    except (TypeError, ValueError):
        return str(amount)