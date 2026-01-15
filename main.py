import warnings
warnings.filterwarnings("ignore")

from graph.workflow import create_graph

# Create the LangGraph app
app = create_graph()

print("🩺 Doctor Appointment AI Assistant")
print("Type 'exit' to quit.\n")

# Shared conversation state
state = {}  # <-- IMPORTANT

# ✅ Thread ID (same for whole conversation)
THREAD_ID = "user-1"

while True:
    user_input = input("👤 You: ").strip()

    if user_input.lower() == "exit":
        print("👋 Goodbye!")
        break

    # Put user input into state
    state["input"] = user_input   # <-- IMPORTANT

    # ✅ Invoke graph WITH thread_id (THIS IS THE KEY CHANGE)
    result = app.invoke(
        state,
        config={
            "configurable": {
                "thread_id": THREAD_ID
            }
        }
    )

    # Update state with returned values
    state.update(result)          # <-- IMPORTANT

    print("\n🤖 Assistant:\n")
    print(result.get("output", ""))
    print()
