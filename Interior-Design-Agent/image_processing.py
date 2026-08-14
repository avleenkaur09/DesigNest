"""
image_processing.py
Loads and analyzes a user's room photo:
- basic image loading/normalization (Pillow)
- dominant color extraction (cheap, local, no API call — OpenCV k-means)
- full room understanding (type, furniture, layout, lighting, style)
  via a vision-capable LLM
- generating a visual "after" preview via a free Hugging Face image model
"""

import base64
import io
import time
from pathlib import Path
from typing import Union

import cv2
import numpy as np
from huggingface_hub import InferenceClient
from PIL import Image
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI

import config
from prompt_templates import ROOM_ANALYSIS_SYSTEM_PROMPT
from utils import safe_json_parse, setup_logger

logger = setup_logger(__name__)


def load_image(source: Union[str, Path, bytes, Image.Image]) -> Image.Image:
    """Load an image from a path, raw bytes, or an existing PIL Image."""
    if isinstance(source, Image.Image):
        return source.convert("RGB")
    if isinstance(source, (str, Path)):
        return Image.open(source).convert("RGB")
    if isinstance(source, (bytes, bytearray)):
        return Image.open(io.BytesIO(source)).convert("RGB")
    raise TypeError(f"Unsupported image source type: {type(source)}")


def resize_for_analysis(image: Image.Image, max_side: int = 1024) -> Image.Image:
    """Downscale large uploads before sending to embeddings / the LLM."""
    w, h = image.size
    if max(w, h) <= max_side:
        return image
    scale = max_side / max(w, h)
    return image.resize((int(w * scale), int(h * scale)))


def dominant_colors(image: Image.Image, k: int = 5) -> list:
    """Cheap local dominant-color extraction via k-means (no API call)."""
    small = image.copy()
    small.thumbnail((200, 200))
    arr = np.array(small.convert("RGB"))
    pixels = arr.reshape(-1, 3).astype(np.float32)

    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    _, labels, centers = cv2.kmeans(
        pixels, k, None, criteria, 5, cv2.KMEANS_RANDOM_CENTERS
    )
    counts = np.bincount(labels.flatten())
    order = np.argsort(-counts)
    return [
        "#{:02x}{:02x}{:02x}".format(*centers[i].astype(int).clip(0, 255))
        for i in order
    ]


def _image_to_base64(image: Image.Image) -> str:
    buf = io.BytesIO()
    image.save(buf, format="JPEG", quality=88)
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def analyze_room(image: Image.Image) -> dict:
    """
    Full room understanding via a vision-capable LLM. Returns a dict with
    keys: room_type, existing_furniture, flooring, wall_color, lighting,
    empty_spaces, layout_summary, detected_style, dominant_colors.
    """
    config.validate_config()
    image = resize_for_analysis(image)
    b64 = _image_to_base64(image)

    llm = ChatGoogleGenerativeAI(
        model=config.VISION_MODEL,
        temperature=0,
        google_api_key=config.GOOGLE_API_KEY,
    )

    message = HumanMessage(
        content=[
            {"type": "text", "text": ROOM_ANALYSIS_SYSTEM_PROMPT},
            {
                "type": "image_url",
                "image_url": f"data:image/jpeg;base64,{b64}",
            },
        ]
    )

    logger.info("Sending room image to vision model for analysis...")
    response = llm.invoke([message])
    analysis = safe_json_parse(response.content)
    analysis["dominant_colors"] = dominant_colors(image)
    return analysis


def generate_redesign_image(image: Image.Image, recommendation: dict) -> Image.Image:
    if not config.HF_API_TOKEN:
        raise EnvironmentError(
            "Missing HF_API_TOKEN. Get a free token at "
            "https://huggingface.co/settings/tokens and add it to your .env."
        )

    image = resize_for_analysis(image)

    room_type = recommendation.get("room_type", "room")
    edit_instructions = "; ".join(
        item.get("suggestion", "") for item in recommendation.get("recommendations", [])
    )
    prompt = (
        f"Transform this {room_type} photo into a {recommendation.get('recommended_style', 'redesigned')} "
        f"style {room_type}, keeping the same room layout, camera angle, and room type. "
        f"Do not change it into a different type of room. Apply these changes: "
        f"{edit_instructions}. Make it photorealistic."
    )

    client = InferenceClient(
        provider=config.HF_IMAGE_PROVIDER,
        model=config.HF_IMAGE_MODEL,
        token=config.HF_API_TOKEN,
    )

    logger.info("Generating visual redesign preview via HF (%s / %s)...", config.HF_IMAGE_PROVIDER, config.HF_IMAGE_MODEL)
    try:
        return client.image_to_image(image=image, prompt=prompt)
    except Exception as exc:
        message = str(exc).lower()
        if "loading" in message or "503" in message:
            logger.info("Model is cold-starting, retrying in 20s...")
            time.sleep(20)
            return client.image_to_image(image=image, prompt=prompt)
        raise