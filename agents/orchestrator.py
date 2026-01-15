from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

load_dotenv()

llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0
)

SYSTEM_PROMPT = """
You are an intent classifier for a medical assistant.

Your job is to classify the user's intent into ONE of these options:
- booking → user wants to book, schedule, consult, or see a doctor
- rag → user wants information, explanation, or details

Rules:
- Respond with ONLY ONE WORD: booking or rag
- Do NOT explain
- Do NOT add punctuation
"""

def orchestrator_agent(user_input: str, state: dict | None = None) -> str:
    """
    LLM-powered orchestrator.
    """

    # 🔒 Booking lock: once booking starts, never reroute
    if state and state.get("stage") not in (None, "completed"):
        return "booking"

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_input)
    ]

    response = llm.invoke(messages)
    intent = response.content.strip().lower()

    # Safety fallback
    if intent not in ("booking", "rag"):
        return "rag"

    return intent
