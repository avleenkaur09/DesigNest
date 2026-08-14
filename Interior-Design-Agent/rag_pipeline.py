"""
rag_pipeline.py
End-to-end orchestration: image analysis -> hybrid multimodal retrieval
-> metadata filtering -> LLM recommendation generation.
"""

import config
from image_processing import analyze_room, load_image, resize_for_analysis
from recommendation_agent import RecommendationAgent
from retriever import hybrid_retrieve
from utils import setup_logger

logger = setup_logger(__name__)


class InteriorDesignRAGPipeline:
    """Ties image understanding, retrieval, and generation together."""

    def __init__(self):
        self._agent = None  # created lazily so import doesn't require an API key

    def _agent_instance(self) -> RecommendationAgent:
        if self._agent is None:
            self._agent = RecommendationAgent()
        return self._agent

    def run(self, image_source, user_prompt: str, filters: dict = None, top_k: int = None) -> dict:
        """
        Run the full pipeline.

        Args:
            image_source: path, bytes, or PIL.Image of the uploaded room photo
            user_prompt: the user's natural-language design brief
            filters: optional dict with room_type / style / max_budget
            top_k: override the number of retrieved reference examples

        Returns:
            dict with keys: room_analysis, retrieved_examples, recommendation
        """
        image = resize_for_analysis(load_image(image_source))

        logger.info("Step 1/3: analyzing uploaded room image")
        room_analysis = analyze_room(image)

        logger.info("Step 2/3: hybrid multimodal retrieval")
        retrieved_examples = hybrid_retrieve(
            image=image,
            prompt=user_prompt,
            top_k=top_k or config.TOP_K,
            filters=filters,
        )

        logger.info("Step 3/3: generating recommendation")
        recommendation = self._agent_instance().generate(
            user_prompt=user_prompt,
            room_analysis=room_analysis,
            retrieved_examples=retrieved_examples,
        )

        return {
            "room_analysis": room_analysis,
            "retrieved_examples": retrieved_examples,
            "recommendation": recommendation,
        }
