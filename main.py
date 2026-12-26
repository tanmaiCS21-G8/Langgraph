import re
from typing import TypedDict, Literal
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END

from knowledge_base import retrieve_documents
from tools import lookup_order_status, policy_check

load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0
)


# State Schema
class SupportTicketState(TypedDict):
    ticket_id: str
    message: str
    category: Literal["billing", "bug", "access", "other"]
    priority: str
    retrieved_docs: list
    draft_reply: str
    critique: str
    attempts: int
    status: str
    audit_trail: list
    test_retry_once: bool


# 1. Classify Ticket
def classify_ticket(state: SupportTicketState):

    prompt = f"""
    Classify this support ticket.

    Message: {state['message']}

    Category must be one of: billing, bug, access, other.
    Priority must be one of: low, medium, high.

    Return:
    Category: <category>
    Priority: <priority>
    """

    result = llm.invoke(prompt).content.lower()

    category_match = re.search(
        r"category:\s*(billing|bug|access|other)", result
    )
    priority_match = re.search(
        r"priority:\s*(low|medium|high)", result
    )

    category = category_match.group(1) if category_match else "other"
    priority = priority_match.group(1) if priority_match else "medium"

    risk_words = [
        "fraud",
        "unauthorized access",
        "account hacked",
        "account stolen",
        "someone hacked",
        "stolen account"
    ]

    message = state["message"].lower()

    if any(word in message for word in risk_words):
        priority = "high"
    elif priority == "high":
        priority = "medium"

    return {
        "category": category,
        "priority": priority,
        "audit_trail": state["audit_trail"] + [
            f"Ticket classified as {category}, priority {priority}"
        ]
    }


# 2. Retrieve Context
def retrieve_context(state: SupportTicketState):

    docs = retrieve_documents(
        state["category"],
        state["message"],
        limit=3
    )

    # Check for an order ID
    words = state["message"].upper().split()

    for word in words:
        order_id = re.sub(r"[^A-Z0-9]", "", word)

        if re.fullmatch(r"ORD\d+", order_id):
            docs.append({
                "id": "ORDER",
                "content": lookup_order_status(order_id)
            })
            break

    return {
        "retrieved_docs": docs,
        "audit_trail": state["audit_trail"] + [
            f"Retrieved {len(docs)} documents"
        ]
    }


# 3. Draft Reply
def draft_reply(state: SupportTicketState):

    context = "\n".join(
        doc["content"] for doc in state["retrieved_docs"]
    )

    prompt = f"""
    You are a professional customer support agent.

    Ticket ID: {state['ticket_id']}
    Customer Message: {state['message']}
    Category: {state['category']}

    Knowledge Base:
    {context}

    Previous Critique:
    {state['critique']}

    Write a clear, polite and helpful reply.
    Use only the provided information.
    Do not promise an immediate or guaranteed refund.
    Include the ticket ID in the reply.
    """

    reply = llm.invoke(prompt).content

    attempt = state["attempts"] + 1

    return {
        "draft_reply": reply,
        "attempts": attempt,
        "audit_trail": state["audit_trail"] + [
            f"Draft reply generated. Attempt {attempt}"
        ]
    }


# 4. Verify Reply
def verify_reply(state: SupportTicketState):

    # Test mode: first attempt fails, second attempt passes
    if state.get("test_retry_once", False):

        if state["attempts"] == 1:
            return {
                "critique": "Test: Reply needs improvement.",
                "status": "rejected",
                "audit_trail": state["audit_trail"] + [
                    "Test verification failed. Retrying."
                ]
            }

        return {
            "critique": "Test: Reply approved on retry.",
            "status": "approved",
            "audit_trail": state["audit_trail"] + [
                "Test verification passed on attempt 2"
            ]
        }

    # Normal LLM verification
    prompt = f"""
    Verify this customer support reply.

    Ticket ID: {state['ticket_id']}
    Category: {state['category']}
    Knowledge Base: {state['retrieved_docs']}
    Reply: {state['draft_reply']}

    Check:
    1. Is the reply grounded in the documents?
    2. Is the tone professional?
    3. Does it avoid unsupported refund promises?
    4. Does it include the ticket ID?

    Return:
    Approved: Yes or No
    Critique: Your reason
    """

    result = llm.invoke(prompt).content

    approved = bool(
        re.search(
            r"(?m)^\s*approved:\s*yes\b",
            result,
            re.IGNORECASE
        )
    )

    reply = state["draft_reply"].lower()

    if state["ticket_id"].lower() not in reply:
        approved = False
        result += "\nCritique: Ticket ID is missing."

    if "immediate refund" in reply or "guaranteed refund" in reply:
        approved = False
        result += "\nCritique: Unsupported refund promise."

    if not state["retrieved_docs"]:
        approved = False
        result += "\nCritique: No supporting documents found."

    if not policy_check(state["category"]):
        approved = False
        result += "\nCritique: Invalid ticket category."

    status = "approved" if approved else "rejected"

    return {
        "critique": result,
        "status": status,
        "audit_trail": state["audit_trail"] + [
            f"Verification {'passed' if approved else 'failed'} "
            f"on attempt {state['attempts']}"
        ]
    }


# 5. Escalate to Human
def escalate_human(state: SupportTicketState):

    return {
        "status": "escalated",
        "audit_trail": state["audit_trail"] + [
            "Ticket escalated to human support"
        ]
    }


# Routing after classification
def route_after_classification(state: SupportTicketState):

    if state["priority"] == "high":
        return "escalate"

    return "retrieve"


# Routing after verification
def route_after_verification(state: SupportTicketState):

    if state["status"] == "approved":
        return "approved"

    if state["attempts"] < 2:
        return "retry"

    return "escalate"


# Build LangGraph
graph = StateGraph(SupportTicketState)

graph.add_node("classify_ticket", classify_ticket)
graph.add_node("retrieve_context", retrieve_context)
graph.add_node("draft_reply", draft_reply)
graph.add_node("verify_reply", verify_reply)
graph.add_node("escalate_human", escalate_human)

graph.add_edge(START, "classify_ticket")

graph.add_conditional_edges(
    "classify_ticket",
    route_after_classification,
    {
        "retrieve": "retrieve_context",
        "escalate": "escalate_human"
    }
)

graph.add_edge("retrieve_context", "draft_reply")
graph.add_edge("draft_reply", "verify_reply")

graph.add_conditional_edges(
    "verify_reply",
    route_after_verification,
    {
        "approved": END,
        "retry": "draft_reply",
        "escalate": "escalate_human"
    }
)

graph.add_edge("escalate_human", END)

app = graph.compile()


# Run Ticket
def run_ticket(ticket_id, message):

    initial_state = {
        "ticket_id": ticket_id,
        "message": message,
        "category": "other",
        "priority": "medium",
        "retrieved_docs": [],
        "draft_reply": "",
        "critique": "",
        "attempts": 0,
        "status": "pending",
        "audit_trail": [],
        "test_retry_once": False
    }

    result = app.invoke(initial_state)

    print("\n========== SUPPORT TICKET RESULT ==========")
    print("Ticket ID:", result["ticket_id"])
    print("Category:", result["category"])
    print("Priority:", result["priority"])
    print("Retrieved Documents:", len(result["retrieved_docs"]))
    print("Attempts:", result["attempts"])
    print("Status:", result["status"])

    print("\nFinal Reply:")
    if result["status"] == "approved":
        print(result["draft_reply"])
    else:
        print("No automatic reply generated. Human review required.")

    print("\n========== AUDIT TRAIL ==========")
    for entry in result["audit_trail"]:
        print("-", entry)


# CLI
if __name__ == "__main__":

    ticket_id = input("Enter Ticket ID: ")
    message = input("Enter Customer Message: ")

    run_ticket(ticket_id, message)