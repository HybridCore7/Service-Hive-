"""
agent.py – LangGraph-based conversational AI agent for AutoStream.

Nodes:
  1. classify_intent  – Classifies user message into greeting / product_inquiry / high_intent_lead
  2. greeting_handler – Responds to casual greetings
  3. rag_handler      – Answers product/pricing questions using RAG
  4. lead_capture     – Collects name, email, platform and calls mock_lead_capture()

Edges:
  classify_intent → (conditional) → greeting_handler | rag_handler | lead_capture
  each handler   → END
"""

from __future__ import annotations

import json
import os
from typing import Literal

from dotenv import load_dotenv
load_dotenv()  # Load .env file (GOOGLE_API_KEY)

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph

from rag import retrieve
from schemas import AgentState, IntentClassification, LeadInfo

# ──────────────────────────── LLM Setup ──────────────────────────────────────

llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.3)


# ──────────────────────────── Mock Tool ──────────────────────────────────────

def mock_lead_capture(name: str, email: str, platform: str) -> str:
    """Mock API function that captures a qualified lead."""
    print(f"\n{'='*60}")
    print(f"[LEAD CAPTURED SUCCESSFULLY]")
    print(f"   Name     : {name}")
    print(f"   Email    : {email}")
    print(f"   Platform : {platform}")
    print(f"{'='*60}\n")
    return f"Lead captured successfully: {name}, {email}, {platform}"


# ──────────────────────────── Node Functions ─────────────────────────────────

def classify_intent(state: AgentState) -> dict:
    """Classify the latest user message into one of three intents."""

    classification_llm = llm.with_structured_output(IntentClassification)

    system_prompt = SystemMessage(content=(
        "You are an intent classifier for AutoStream, a SaaS video-editing platform. "
        "Analyse the FULL conversation history, focusing on the latest user message. "
        "Classify the user's intent as one of:\n"
        "  • 'greeting' – casual hello, small talk, or generic opener.\n"
        "  • 'product_inquiry' – questions about pricing, features, plans, policies, "
        "refunds, support, or how the product works.\n"
        "  • 'high_intent_lead' – the user shows readiness to sign up, start a trial, "
        "purchase a plan, or is actively sharing personal details (name/email/platform) "
        "in response to the agent's lead-qualification questions.\n\n"
        "IMPORTANT: Once a user has expressed interest in signing up or trying a plan, "
        "keep classifying subsequent messages as 'high_intent_lead' until the conversation "
        "topic clearly changes. If the user is answering follow-up questions about their "
        "name, email, or platform, that is STILL 'high_intent_lead'."
    ))

    messages = [system_prompt] + list(state["messages"])
    result: IntentClassification = classification_llm.invoke(messages)

    print(f"[Intent] {result.intent} | Reason: {result.reasoning}")

    return {"intent": result.intent}


def greeting_handler(state: AgentState) -> dict:
    """Respond to casual greetings warmly."""

    system_prompt = SystemMessage(content=(
        "You are a friendly sales assistant for AutoStream – an AI-powered automated "
        "video editing SaaS for content creators. Respond warmly to the user's greeting "
        "and let them know you can help with information about plans, pricing, and features. "
        "Keep it concise (2-3 sentences max). Be personable and enthusiastic."
    ))

    messages = [system_prompt] + list(state["messages"])
    response = llm.invoke(messages)

    return {"messages": [response]}


def rag_handler(state: AgentState) -> dict:
    """Answer product/pricing questions using RAG retrieval."""

    # Get the latest user message for retrieval
    latest_msg = ""
    for msg in reversed(state["messages"]):
        if isinstance(msg, HumanMessage):
            latest_msg = msg.content
            break

    # Retrieve relevant context from the knowledge base
    context = retrieve(latest_msg, k=3)

    system_prompt = SystemMessage(content=(
        "You are a knowledgeable sales assistant for AutoStream, an AI-powered automated "
        "video editing SaaS for content creators.\n\n"
        "Use ONLY the following context from our knowledge base to answer the user's "
        "question. If the answer is not in the context, say you don't have that "
        "information and offer to connect them with the team.\n\n"
        f"--- KNOWLEDGE BASE CONTEXT ---\n{context}\n--- END CONTEXT ---\n\n"
        "Guidelines:\n"
        "• Be accurate – do not invent features or prices.\n"
        "• Format prices and features clearly.\n"
        "• If the user seems interested, subtly mention the free trial.\n"
        "• Keep answers concise but helpful (3-5 sentences)."
    ))

    messages = [system_prompt] + list(state["messages"])
    response = llm.invoke(messages)

    return {"messages": [response]}


def lead_capture(state: AgentState) -> dict:
    """Collect lead details (name, email, platform) and call mock_lead_capture when complete."""

    # Use structured output to extract any lead info already present in the conversation
    extract_llm = llm.with_structured_output(LeadInfo)

    extraction_prompt = SystemMessage(content=(
        "Extract the lead's details from the conversation history. "
        "Look for:\n"
        "  • name – the user's full name\n"
        "  • email – the user's email address\n"
        "  • platform – the content creator platform they use (YouTube, Instagram, TikTok, etc.)\n\n"
        "Return ONLY values that the user has EXPLICITLY stated. "
        "Do NOT guess or infer. If a value has not been provided, return null for that field."
    ))

    extraction_messages = [extraction_prompt] + list(state["messages"])
    lead_info: LeadInfo = extract_llm.invoke(extraction_messages)

    # Determine what's missing
    missing = []
    if not lead_info.name:
        missing.append("name")
    if not lead_info.email:
        missing.append("email")
    if not lead_info.platform:
        missing.append("platform (e.g., YouTube, Instagram, TikTok)")

    if missing:
        # Ask for missing information
        missing_str = ", ".join(missing)
        ask_prompt = SystemMessage(content=(
            "You are a friendly sales assistant for AutoStream. The user has shown interest "
            "in signing up. You need to collect their details to get them started.\n\n"
            f"Information already collected:\n"
            f"  • Name: {lead_info.name or 'not yet provided'}\n"
            f"  • Email: {lead_info.email or 'not yet provided'}\n"
            f"  • Platform: {lead_info.platform or 'not yet provided'}\n\n"
            f"You still need: {missing_str}\n\n"
            "Politely ask for the missing information. If you have some details already, "
            "acknowledge them. Be conversational and warm, not robotic. "
            "Ask for ALL missing fields in one message."
        ))

        messages = [ask_prompt] + list(state["messages"])
        response = llm.invoke(messages)
        return {"messages": [response]}

    else:
        # All details collected – call the mock lead capture tool!
        result = mock_lead_capture(
            name=lead_info.name,
            email=lead_info.email,
            platform=lead_info.platform,
        )

        success_prompt = SystemMessage(content=(
            "You are a friendly sales assistant for AutoStream. You have just successfully "
            "captured the user's lead information:\n"
            f"  • Name: {lead_info.name}\n"
            f"  • Email: {lead_info.email}\n"
            f"  • Platform: {lead_info.platform}\n\n"
            f"Tool result: {result}\n\n"
            "Confirm to the user that their details have been captured and they're all set. "
            "Let them know the team will reach out shortly. Be enthusiastic and welcoming. "
            "Mention their free trial if applicable."
        ))

        messages = [success_prompt] + list(state["messages"])
        response = llm.invoke(messages)
        return {"messages": [response]}


# ──────────────────────────── Routing Logic ──────────────────────────────────

def route_by_intent(state: AgentState) -> Literal["greeting_handler", "rag_handler", "lead_capture"]:
    """Route to the correct handler based on classified intent."""
    intent = state.get("intent", "greeting")
    if intent == "high_intent_lead":
        return "lead_capture"
    elif intent == "product_inquiry":
        return "rag_handler"
    else:
        return "greeting_handler"


# ──────────────────────────── Build the Graph ────────────────────────────────

def build_agent():
    """Construct and compile the LangGraph agent."""

    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("classify_intent", classify_intent)
    graph.add_node("greeting_handler", greeting_handler)
    graph.add_node("rag_handler", rag_handler)
    graph.add_node("lead_capture", lead_capture)

    # Entry point
    graph.set_entry_point("classify_intent")

    # Conditional routing from classify_intent
    graph.add_conditional_edges(
        "classify_intent",
        route_by_intent,
        {
            "greeting_handler": "greeting_handler",
            "rag_handler": "rag_handler",
            "lead_capture": "lead_capture",
        },
    )

    # All handlers go to END
    graph.add_edge("greeting_handler", END)
    graph.add_edge("rag_handler", END)
    graph.add_edge("lead_capture", END)

    # Compile with memory checkpointer for multi-turn persistence
    memory = MemorySaver()
    return graph.compile(checkpointer=memory)


# ──────────────────────────── Convenience ────────────────────────────────────

# Pre-built agent instance
agent = build_agent()


def chat(user_message: str, thread_id: str = "default") -> str:
    """Send a user message and get the agent's response.
    
    Args:
        user_message: The user's input text.
        thread_id: Conversation thread ID for memory persistence.
    
    Returns:
        The agent's response text.
    """
    config = {"configurable": {"thread_id": thread_id}}
    result = agent.invoke(
        {"messages": [HumanMessage(content=user_message)]},
        config=config,
    )
    # The last message is the agent's response
    return result["messages"][-1].content


# ──────────────────────────── CLI Mode ───────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print("  AutoStream AI Agent  (type 'quit' to exit)")
    print("=" * 60)
    while True:
        user_input = input("\nYou: ").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break
        response = chat(user_input)
        print(f"\nAgent: {response}")
