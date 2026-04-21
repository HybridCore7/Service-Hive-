"""
schemas.py – Pydantic models and LangGraph state definition
for the AutoStream Social-to-Lead agent.
"""

from __future__ import annotations

import operator
from typing import Annotated, Literal, Optional, Sequence

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field
from typing_extensions import TypedDict


# ──────────────────────────── LangGraph State ────────────────────────────────

class AgentState(TypedDict):
    """Shared state that flows through the LangGraph workflow."""

    # Full conversation history – LangGraph's `add_messages` reducer appends
    # new messages while de-duplicating by ID.
    messages: Annotated[Sequence[BaseMessage], add_messages]

    # Latest classified intent (set by the classify_intent node).
    intent: str


# ────────────────────── Structured-Output Schemas ────────────────────────────

class IntentClassification(BaseModel):
    """Schema returned by the LLM when classifying user intent."""

    intent: Literal["greeting", "product_inquiry", "high_intent_lead"] = Field(
        description=(
            "The detected intent of the user's latest message. "
            "'greeting' for casual hellos; "
            "'product_inquiry' for questions about pricing, features, or policies; "
            "'high_intent_lead' when the user shows readiness to sign up, "
            "start a trial, buy a plan, or has already begun sharing personal details."
        )
    )
    reasoning: str = Field(
        description="Brief one-line explanation of why this intent was chosen."
    )


class LeadInfo(BaseModel):
    """Extracted lead information from the conversation."""

    name: Optional[str] = Field(default=None, description="The user's full name.")
    email: Optional[str] = Field(default=None, description="The user's email address.")
    platform: Optional[str] = Field(
        default=None,
        description="The creator platform the user is on (e.g. YouTube, Instagram, TikTok).",
    )
