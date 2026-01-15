from langgraph.graph import StateGraph
from langgraph.checkpoint.memory import MemorySaver   # ✅ NEW

from agents.orchestrator import orchestrator_agent
from agents.booking_agent import booking_agent
from agents.rag_agent import rag_agent


def create_graph():
    """
    LangGraph is used ONLY for routing.
    Conversation flow is controlled by booking_agent.
    Now includes checkpointing (memory).
    """

    graph = StateGraph(dict)

    # ✅ In-memory checkpointer (conversation memory)
    checkpointer = MemorySaver()

    # -------------------------
    # Orchestrator node
    # -------------------------
    def orchestrator_node(state: dict) -> dict:
        return {
            **state,
            "route": orchestrator_agent(state["input"], state)
        }

    # -------------------------
    # Booking node
    # -------------------------
    def booking_node(state: dict) -> dict:
        result = booking_agent(state)
        return {
            **state,
            **result
        }

    # -------------------------
    # RAG node
    # -------------------------
    def rag_node(state: dict) -> dict:
        return {
            **state,
            "output": rag_agent(state["input"]),
            "stage": "completed"
        }

    # -------------------------
    # Register nodes
    # -------------------------
    graph.add_node("orchestrator", orchestrator_node)
    graph.add_node("booking", booking_node)
    graph.add_node("rag", rag_node)

    # -------------------------
    # Entry point
    # -------------------------
    graph.set_entry_point("orchestrator")

    # -------------------------
    # Routing decision
    # -------------------------
    ROUTE_MAP = {
        "booking": "booking",
        "rag": "rag",
    }

    def route_selector(state: dict) -> str:
        return state.get("route", "rag")

    graph.add_conditional_edges(
        "orchestrator",
        route_selector,
        ROUTE_MAP
    )

    # -------------------------
    # Finish points
    # -------------------------
    graph.set_finish_point("booking")
    graph.set_finish_point("rag")

    # ✅ Compile graph WITH checkpointing
    return graph.compile(checkpointer=checkpointer)
