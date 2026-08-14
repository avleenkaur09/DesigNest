"""
recommendation_agent.py
The LangChain-powered agent that turns (user prompt + room analysis +
retrieved examples) into a structured, explainable recommendation.
"""

from langchain_google_genai import ChatGoogleGenerativeAI

import config
from prompt_templates import RECOMMENDATION_PROMPT
from utils import safe_json_parse, setup_logger

logger = setup_logger(__name__)


class RecommendationAgent:
    """Wraps the LLM chain that generates the final recommendation JSON."""

    def __init__(self, model: str = None, temperature: float = None):
        config.validate_config()
        self.llm = ChatGoogleGenerativeAI(
            model=model or config.LLM_MODEL,
            temperature=config.LLM_TEMPERATURE if temperature is None else temperature,
            google_api_key=config.GOOGLE_API_KEY,
        )
        self.chain = RECOMMENDATION_PROMPT | self.llm

    def generate(self, user_prompt: str, room_analysis: dict, retrieved_examples: list) -> dict:
        """Run the chain and return a parsed recommendation dict."""
        logger.info("Generating recommendation from LLM...")
        response = self.chain.invoke(
            {
                "user_prompt": user_prompt,
                "room_analysis": room_analysis,
                "retrieved_examples": retrieved_examples,
            }
        )
        return safe_json_parse(response.content)