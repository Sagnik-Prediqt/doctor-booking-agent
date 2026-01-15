const chatBody = document.getElementById("chatBody");
const userInput = document.getElementById("userInput");

// Add message to UI
function addMessage(text, sender) {
    const msg = document.createElement("div");
    msg.classList.add("message", sender);

    const bubble = document.createElement("div");
    bubble.classList.add("bubble");
    bubble.innerText = text;

    msg.appendChild(bubble);
    chatBody.appendChild(msg);

    chatBody.scrollTop = chatBody.scrollHeight;
}

// Send message to backend
async function sendMessage() {
    const text = userInput.value.trim();
    if (!text) return;

    // Show user message
    addMessage(text, "user");
    userInput.value = "";

    // Show typing indicator
    const typingMsg = document.createElement("div");
    typingMsg.classList.add("message", "bot");
    typingMsg.innerHTML = `<div class="bubble">Typing...</div>`;
    chatBody.appendChild(typingMsg);
    chatBody.scrollTop = chatBody.scrollHeight;

    try {
        const response = await fetch("http://127.0.0.1:5000/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({ message: text }),
        });

        const data = await response.json();

        // Remove typing indicator
        chatBody.removeChild(typingMsg);

        // Show bot response
        addMessage(data.reply, "bot");

    } catch (error) {
        chatBody.removeChild(typingMsg);
        addMessage("⚠️ Server not responding.", "bot");
        console.error(error);
    }
}

// Enter key support
userInput.addEventListener("keypress", function (e) {
    if (e.key === "Enter") {
        sendMessage();
    }
});
