import json
import re
from typing import TypedDict, List, Union

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage

from langgraph.graph import StateGraph, END

from config import (
    OPENAI_API_KEY,
    MODEL_NAME,
    TEMPERATURE,
    INTENTS,
    REQUIRED_LEAD_FIELDS,
    KNOWLEDGE_BASE_PATH
)

from tools import safe_lead_capture, validate_email


class AgentState(TypedDict):
    messages: List[Union[HumanMessage, AIMessage]]
    intent: Union[str, None]
    user_details: dict
    knowledge_base: dict
    waiting_for: Union[str, None]
    has_greeted: bool
    lead_completed: bool   # 👈 ADD THIS




def load_knowledge_base():
    with open(KNOWLEDGE_BASE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def extract_email(text: str):
    match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    return match.group(0) if match else None


def extract_name(text: str):
    text = text.lower().strip()
    prefixes = ["my name is ", "i am ", "i'm "]

    for p in prefixes:
        if text.startswith(p):
            return text.replace(p, "").title()

    if text.replace(" ", "").isalpha() and len(text.split()) <= 3:
        return text.title()

    return None


llm = ChatOpenAI(
    model=MODEL_NAME,
    temperature=TEMPERATURE,
    openai_api_key=OPENAI_API_KEY
)


def classify_intent(state: AgentState):
    if state.get("intent") == INTENTS["HIGH_INTENT"]:
        return state

    last_message = state["messages"][-1].content.lower()

    if any(w in last_message for w in ["hi", "hello", "hey"]):
        state["intent"] = INTENTS["GREETING"]

    elif any(w in last_message for w in ["sign", "start", "join", "buy", "subscribe"]):
        state["intent"] = INTENTS["HIGH_INTENT"]
        state["waiting_for"] = "name"

    else:
        state["intent"] = INTENTS["INQUIRY"]

    return state


def greeting_node(state: AgentState):
    if not state.get("has_greeted", False):
        state["messages"].append(
            AIMessage(content="Hi! 👋 How can I help you today with AutoStream?")
        )
        state["has_greeted"] = True
    return state


def rag_node(state: AgentState):
    question = state["messages"][-1].content.lower()
    kb = state["knowledge_base"]

    # ✅ NEW: Handle repeated greetings gracefully
    if question in ["hi", "hello", "hello there", "hey"]:
        state["messages"].append(
            AIMessage(
                content="Hello again 🙂 How can I help you with AutoStream today?"
            )
        )
        return state

    pricing = kb["pricing"]
    basic = pricing["basic_plan"]
    pro = pricing["pro_plan"]

    if "pro" in question and any(w in question for w in ["include", "included", "features"]):
        response = (
            "Here’s what’s included in the **Pro Plan**:\n\n"
            + "\n".join([f"• {feature}" for feature in pro["features"]])
        )

    elif "feature" in question or "included" in question:
        response = (
            "Here’s what each plan includes:\n\n"
            f"**Basic Plan**:\n"
            + "\n".join([f"• {f}" for f in basic["features"]])
            + "\n\n**Pro Plan**:\n"
            + "\n".join([f"• {f}" for f in pro["features"]])
        )

    elif "price" in question or "pricing" in question or "cost" in question:
        response = (
            "Sure 🙂 Here’s a quick overview of our pricing:\n\n"
            f"• **Basic Plan** – {basic['price']}\n"
            f"• **Pro Plan** – {pro['price']} (7-day free trial)\n\n"
            "Let me know if you’d like help choosing the right plan."
        )

    elif "refund" in question:
        response = kb["policies"]["refund_policy"]

    elif "support" in question:
        response = (
            f"Basic Support: {kb['policies']['support']['basic']}\n"
            f"Pro Support: {kb['policies']['support']['pro']}"
        )

    else:
        response = "I can help with pricing, plans, features, or getting started."

    state["messages"].append(AIMessage(content=response))
    return state





def collect_lead_info(state: AgentState):
    user_input = state["messages"][-1].content.strip()
    details = state.get("user_details", {})

    if state.get("waiting_for") == "name":
        name = extract_name(user_input)
        if name:
            details["name"] = name
            state["waiting_for"] = "email"
            state["messages"].append(
                AIMessage(content=f"Nice to meet you, {name}! What’s your email address?")
            )
        else:
            state["messages"].append(
                AIMessage(content="Could you please tell me your name?")
            )

    elif state.get("waiting_for") == "email":
        email = extract_email(user_input)
        if email and validate_email(email):
            details["email"] = email
            state["waiting_for"] = "platform"
            state["messages"].append(
                AIMessage(content="Thanks! Which platform do you create content for?")
            )
        else:
            state["messages"].append(
                AIMessage(content="That doesn’t look like a valid email. Please try again.")
            )

    elif state.get("waiting_for") == "platform":
        details["platform"] = user_input
        state["waiting_for"] = None
        state["messages"].append(
            AIMessage(content="Perfect 👍 Completing your signup now.")
        )

    state["user_details"] = details
    return state


def capture_node(state: AgentState):
    safe_lead_capture(state["user_details"])
    state["messages"].append(
        AIMessage(content="✅ You’re all set! Our team will reach out to you shortly.")
    )
    return state


def route_by_intent(state: AgentState):
    # Greet ONLY once
    if state["intent"] == INTENTS["GREETING"]:
        if state["has_greeted"]:
            return "rag"     # 👈 IMPORTANT
        return "greet"

    if state["intent"] == INTENTS["INQUIRY"]:
        return "rag"

    return "collect"



def route_after_collection(state: AgentState):
    # 🚫 ABSOLUTE GUARD: capture ONLY for high-intent leads
    if (
        state["intent"] == INTENTS["HIGH_INTENT"]
        and state["waiting_for"] is None
    ):
        return "capture"

    return END



def build_graph():
    g = StateGraph(AgentState)

    g.add_node("classify", classify_intent)
    g.add_node("greet", greeting_node)
    g.add_node("rag", rag_node)
    g.add_node("collect", collect_lead_info)
    g.add_node("capture", capture_node)

    g.set_entry_point("classify")

    g.add_conditional_edges(
        "classify",
        route_by_intent,
        {"greet": "greet", "rag": "rag", "collect": "collect"}
    )

    g.add_edge("greet", END)
    g.add_edge("rag", END)

    g.add_conditional_edges(
        "collect",
        route_after_collection,
        {"capture": "capture", END: END}
    )

    g.add_edge("capture", END)

    return g.compile()

class AutoStreamAgent:
    def __init__(self):
        self.graph = build_graph()
        self.state: AgentState = {
            "messages": [],
            "intent": None,
            "user_details": {},
            "knowledge_base": load_knowledge_base(),
            "waiting_for": None,
            "has_greeted": False
        }

    def chat(self, user_input: str):
        self.state["messages"].append(HumanMessage(content=user_input))
        self.state = self.graph.invoke(self.state)

        for msg in reversed(self.state["messages"]):
            if isinstance(msg, AIMessage):
                return msg.content
