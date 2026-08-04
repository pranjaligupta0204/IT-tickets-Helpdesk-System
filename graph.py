from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Any
from .llm import analyze_ticket
from .mongo import get_user_profile, get_recent_tickets
from .redis_chat import get_history
# from IPython.display import Image, display
HISTORY_LIMIT = 15

# STATE over every NODE
class HelpdeskState(TypedDict,total = False):
    employee_id :str
    email :str
    thread_id : str
    message : str

    is_it_related: bool
    needs_clarification: bool
    clarification_question:str
    category: str
    subcategory : str
    priority : str
    summary : str
    description : str

    user_profile : dict[str,Any]
    recent_tickets : list[dict[str,Any]]
    chat_history : list[dict[str,Any]]

    draft :dict[str,Any]
    final_response : str

# 1. context define
def context_node(state: HelpdeskState):
    user_profile = get_user_profile(state["employee_id"]) or {
        "employee_id": state["employee_id"],
        "email": state["email"],
        "department": "Unknown",
        "role": "Employee",
    }
    recent_tickets = get_recent_tickets(state["employee_id"], limit=3)

    chat_history =[]
    if state.get("thread_id"):
        chat_history = get_history(
            state["employee_id"], state["thread_id"], limit = HISTORY_LIMIT + 1
        ) #for last message 
        if(
            chat_history
            and chat_history[-1].get("role") == "user"
            and chat_history[-1].get("content") == state.get("message")
        ):
            chat_history = chat_history[:-1]
        chat_history = chat_history[-HISTORY_LIMIT:]
    return {"user_profile": user_profile, "recent_tickets": recent_tickets, "chat_history":chat_history,}

# 2. analyze 
def analyze_node(state: HelpdeskState):
    result = analyze_ticket(
        message=state["message"],
        user_profile=state["user_profile"],
        recent_tickets=state["recent_tickets"],
        chat_history = state.get("chat_history",[]),
    )
    return result.model_dump()

# if more clarification needed or reject
def route_after_analyze(state:HelpdeskState):
    if not state.get("is_it_related",False):
        return "reject"
    if state.get("needs_clarification",False):
        return "clarify"
    return "finalize"

#3. Clarify Node
def clarify_node(state:HelpdeskState):
    return {
        "final_response": state.get(
            "clarification_question",
            "Could you share a little more detail about the issue?"
        )
    }

#4. Reject Node
def reject_node(state:HelpdeskState):
    return {
        "final_response": "This looks unrelated to IT support, so I cannot create a ticket for it."
    }

#5. finalize Node
def finalize_node(state : HelpdeskState):
    draft = {
        "category" : state["category"],
        "subcategory" : state["subcategory"],
        "priority" : state["priority"],
        "summary" : state["summary"],
        "description":state["description"],
    }
    return {
        "draft": draft,
        "final_response": (
            f"Here's your ticket:\n\n"
            f"**Category:** {draft['category']}\n\n"
            f"**Sub-category:** {draft['subcategory']}\n\n"
            f"**Priority:** {draft['priority']}\n\n"
            f"**Summary:** {draft['summary']}\n\n"
            f"Should I generate this ticket? (yes / no)"
        )
    }


builder = StateGraph(HelpdeskState)

# NODES
builder.add_node("context",context_node)
builder.add_node("analyze",analyze_node)
builder.add_node("clarify",clarify_node)
builder.add_node("reject",reject_node)
builder.add_node("finalize",finalize_node)

# flow
builder.add_edge(START,"context")
builder.add_edge("context","analyze")
builder.add_conditional_edges("analyze",
    route_after_analyze,
    {
        "reject":"reject",
        "clarify":"clarify",
        "finalize": "finalize",
    },
)
builder.add_edge("clarify",END)
builder.add_edge("reject",END)
builder.add_edge("finalize",END)

compiled_graph = builder.compile()

# png_data = compiled_graph.get_graph().draw_mermaid_png()


# with open("langgraph_flow.png", "wb") as f:
#     f.write(png_data)


# print("Saved to langgraph_flow.png")