import json
import re
from typing import TypedDict, List
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, START, END
from src.config import CHAT_MODEL, require_api_key
from src.rag import retrieve_context
from src.tools import calculate_remaining_leaves

class AssistantState(TypedDict, total=False):
    question: str
    route: str
    context: str
    calculation: str
    answer: str
    sources: List[str]

def to_text(content):
    """Convert a Gemini response (str or list of content blocks) into plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and block.get("type", "text") == "text":
                parts.append(str(block.get("text", "")))
        return "".join(parts).strip()
    return str(content)

def model():
    require_api_key()
    return ChatGoogleGenerativeAI(model=CHAT_MODEL, temperature=0)

def fallback_route(question):
    q = question.lower()
    calc = any(w in q for w in ["calculate", "remaining", "left", "used", "subtract"])
    policy = any(w in q for w in ["policy", "leave", "holiday", "work from home", "wfh", "company", "sick"])
    if calc and policy:
        return "both"
    if calc:
        return "calculator"
    if policy:
        return "rag"
    return "general"

def classify(state):
    prompt = (
        'Choose a route and return only JSON: {"route":"rag|calculator|both|general"}. '
        'rag means company-document question; calculator means leave calculation; '
        'both means policy plus calculation; general means other. '
        f"Question: {state['question']}"
    )
    route = fallback_route(state["question"])
    try:
        response = model().invoke([HumanMessage(content=prompt)])
        raw = to_text(response.content)
        match = re.search(r"\{.*?\}", raw, re.S)
        if match:
            candidate = json.loads(match.group()).get("route", "")
            if candidate in {"rag", "calculator", "both", "general"}:
                route = candidate
    except Exception:
        pass
    return {"route": route}

def retrieve_node(state):
    context, sources = retrieve_context(state["question"])
    return {"context": context, "sources": sources}

def calculator_node(state):
    prompt = (
        'Extract total_leaves and used_leaves. Return only JSON like '
        '{"total_leaves":12,"used_leaves":5}. If values are missing, return {}. '
        f"Question: {state['question']}"
    )
    response = model().invoke([HumanMessage(content=prompt)])
    raw = to_text(response.content)
    match = re.search(r"\{.*?\}", raw, re.S)
    if not match:
        return {"calculation": "I could not identify the numbers for this calculation."}
    data = json.loads(match.group())
    if "total_leaves" not in data or "used_leaves" not in data:
        return {"calculation": "Please provide the total leaves and used leaves."}
    result = calculate_remaining_leaves.invoke({
        "total_leaves": int(data["total_leaves"]),
        "used_leaves": int(data["used_leaves"]),
    })
    return {"calculation": f"Remaining leaves: {result}"}

def answer_node(state):
    system = (
        "You are a company knowledge assistant. Use only the supplied context for company facts. "
        "If the context does not contain the answer, say it was not found in the available documents. "
        "Do not invent company rules. Include the calculation result if supplied."
    )
    user = (
        f"Question: {state['question']}\n\n"
        f"Retrieved context:\n{state.get('context', 'No company context retrieved.')}\n\n"
        f"Tool result:\n{state.get('calculation', 'No calculation performed.')}"
    )
    response = model().invoke([SystemMessage(content=system), HumanMessage(content=user)])
    return {"answer": to_text(response.content)}

def general_node(state):
    response = model().invoke([HumanMessage(content=state["question"])])
    return {"answer": to_text(response.content)}

def next_route(state):
    return state.get("route", "general")

def after_retrieval(state):
    # "both" = policy question + calculation: retrieve first, then calculate
    return "calculate" if state.get("route") == "both" else "answer"

def build_workflow():
    graph = StateGraph(AssistantState)
    graph.add_node("classify", classify)
    graph.add_node("retrieve", retrieve_node)
    graph.add_node("calculate", calculator_node)
    graph.add_node("answer", answer_node)
    graph.add_node("general", general_node)
    graph.add_edge(START, "classify")
    graph.add_conditional_edges(
        "classify", next_route,
        {"rag": "retrieve", "calculator": "calculate", "both": "retrieve", "general": "general"}
    )
    graph.add_conditional_edges(
        "retrieve", after_retrieval,
        {"calculate": "calculate", "answer": "answer"}
    )
    graph.add_edge("calculate", "answer")
    graph.add_edge("answer", END)
    graph.add_edge("general", END)
    return graph.compile()