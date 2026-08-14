"""
prompt_templates.py
All prompt strings/templates used by the vision analysis step and the
recommendation-generation step.
"""

from langchain_core.prompts import ChatPromptTemplate

ROOM_ANALYSIS_SYSTEM_PROMPT = """You are an interior-design vision analyst.
Look at the attached room photo and return ONLY a JSON object (no prose,
no markdown fences) with these exact keys:

{
  "room_type": "living room | bedroom | kitchen | office | other",
  "existing_furniture": ["..."],
  "flooring": "short description",
  "wall_color": "short description",
  "lighting": "short description",
  "empty_spaces": "short description of unused/open areas",
  "layout_summary": "1-2 sentence summary of the room's layout",
  "detected_style": "closest existing interior style label"
}

Be concise and factual. If something isn't visible, say so rather than
guessing."""


RECOMMENDATION_PROMPT = ChatPromptTemplate.from_template(
    """You are an expert interior designer producing a personalized,
explainable redesign recommendation.

USER REQUEST:
{user_prompt}

ROOM ANALYSIS (from the uploaded photo):
{room_analysis}

RETRIEVED REFERENCE DESIGNS (similar rooms from the knowledge base —
use these as grounding evidence for your suggestions; stay consistent
with their style, materials, and budget range where they fit the
user's request):
{retrieved_examples}

Return ONLY a JSON object (no prose, no markdown fences) with exactly
this shape:

{{
  "room_type": "...",
  "detected_style": "...",
  "recommended_style": "...",
  "estimated_budget": "...",
  "recommendations": [
    {{
      "category": "Furniture | Lighting | Walls | Flooring | Decor | Materials",
      "suggestion": "one concrete, actionable suggestion",
      "reason": "why this fits the room, the request, and the budget"
    }}
  ]
}}

Produce 5 to 8 recommendation items covering a mix of the categories
above. Keep every suggestion concrete and grounded in the room analysis
and reference designs — do not invent details that contradict them."""
)
