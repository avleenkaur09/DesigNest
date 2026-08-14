"""
chat_agent.py
Follow-up chat agent for DesignNest.

Lets the user ask questions about the room analysis + design
recommendation that was just generated, grounded in that specific
result (not a generic chatbot).

Used by app.py as:

    st.session_state.chat_agent = DesignChatAgent(
        room_analysis=analysis,
        recommendation=rec,
        retrieved_examples=examples,
    )
    answer = st.session_state.chat_agent.ask(user_question)
"""

import json

import google.generativeai as genai

import config
from utils import setup_logger

logger = setup_logger(__name__)

# Falls back to a sensible default if config.py doesn't define a chat model name
_MODEL_NAME = getattr(config, "CHAT_MODEL", None) or getattr(
    config, "GEMINI_MODEL", "gemini-2.0-flash"
)


class DesignChatAgent:
    """
    A lightweight chat agent grounded in one generated design result.

    Each instance is scoped to a single room_analysis + recommendation +
    retrieved_examples payload, so answers stay specific to what the
    user actually got back — not a generic Q&A bot.
    """

    def __init__(self, room_analysis: dict, recommendation: dict, retrieved_examples: list):
        self.room_analysis = room_analysis or {}
        self.recommendation = recommendation or {}
        self.retrieved_examples = retrieved_examples or []
        self._history = []  # list of {"role": "user"/"model", "parts": [text]}

        if not config.GOOGLE_API_KEY:
            logger.warning("DesignChatAgent created without a GOOGLE_API_KEY set.")
        else:
            genai.configure(api_key=config.GOOGLE_API_KEY)

        self._model = genai.GenerativeModel(
            model_name=_MODEL_NAME,
            system_instruction=self._build_system_prompt(),
        )
        self._chat = self._model.start_chat(history=[])

    def _build_system_prompt(self) -> str:
        return (
            "You are DesignNest's interior design assistant. You are helping "
            "a user understand and refine a redesign recommendation that was "
            "just generated for their room. Answer only using the context "
            "below — the room analysis, the recommendation, and the reference "
            "designs it was grounded in. If the user asks something the "
            "context doesn't cover (e.g. a totally different room or product "
            "not mentioned), say so honestly instead of inventing details. "
            "Keep answers concise, practical, and specific to their design.\n\n"
            f"ROOM ANALYSIS:\n{json.dumps(self.room_analysis, indent=2)}\n\n"
            f"RECOMMENDATION:\n{json.dumps(self.recommendation, indent=2)}\n\n"
            f"REFERENCE DESIGNS USED:\n{json.dumps(self.retrieved_examples, indent=2)}"
        )

    def ask(self, user_question: str) -> str:
        """Send a follow-up question and return the assistant's answer as text."""
        if not user_question or not user_question.strip():
            return "Please ask a question about your design."

        try:
            response = self._chat.send_message(user_question)
            return response.text.strip()
        except Exception as exc:
            logger.exception("DesignChatAgent.ask failed")
            return f"Sorry, I couldn't process that question: {exc}"