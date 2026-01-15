from flask import Flask, request, jsonify
from flask_cors import CORS

from graph.workflow import create_graph

app = Flask(__name__)

# ✅ ENABLE CORS (THIS LINE IS CRITICAL)
CORS(app, resources={r"/*": {"origins": "*"}})

graph_app = create_graph()

# Simple in-memory state (single user)
state = {}

@app.route("/chat", methods=["POST"])
def chat():
    global state

    data = request.get_json(force=True)
    user_input = data.get("message", "").strip()

    if not user_input:
        return jsonify({"reply": ""})

    state["input"] = user_input

    result = graph_app.invoke(
        state,
        config={"configurable": {"thread_id": "user-1"}}
    )

    state.update(result)

    return jsonify({
        "reply": result.get("output", "")
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
