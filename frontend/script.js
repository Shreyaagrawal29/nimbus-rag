
const API_URL = "http://127.0.0.1:8000";

const chatArea = document.getElementById("chatArea");
const questionInput = document.getElementById("questionInput");
const sendBtn = document.getElementById("sendBtn");
const syncBtn = document.getElementById("syncBtn");
const welcome = document.getElementById("welcome");

function scrollToBottom() {
    chatArea.scrollTop = chatArea.scrollHeight;
}

function addMessage(role, text, sources = []) {
    const isUser = role === "user";

    const message = document.createElement("div");
    message.className = "message";

    const avatar = document.createElement("div");
    avatar.className = `avatar ${isUser ? "user-avatar" : "ai-avatar"}`;
    avatar.textContent = isUser ? "Y" : "N";

    const content = document.createElement("div");
    content.className = "message-content";

    const label = document.createElement("div");
    label.className = "message-label";
    label.textContent = isUser ? "You" : "Nimbus AI";

    const messageText = document.createElement("div");
    messageText.className = "message-text";
    messageText.textContent = text;

    content.appendChild(label);
    content.appendChild(messageText);

    if (!isUser && sources.length > 0) {
        const sourceBox = document.createElement("div");
        sourceBox.className = "sources";

        const heading = document.createElement("h4");
        heading.textContent = "📄 SOURCES";
        sourceBox.appendChild(heading);

        sources.forEach(source => {
            const item = document.createElement("div");
            item.className = "source-item";
            item.textContent = "• " + source;
            sourceBox.appendChild(item);
        });

        content.appendChild(sourceBox);
    }

    message.appendChild(avatar);
    message.appendChild(content);

    chatArea.appendChild(message);
    scrollToBottom();
}

async function askQuestion() {
    const question = questionInput.value.trim();

    if (!question) return;

    if (welcome) welcome.remove();

    addMessage("user", question);
    questionInput.value = "";

    sendBtn.disabled = true;

    const loading = document.createElement("div");
    loading.className = "message";

    const loadingContent = document.createElement("div");
    loadingContent.className = "loading";
    loadingContent.textContent = "Nimbus AI is searching your knowledge base...";

    loading.appendChild(loadingContent);
    chatArea.appendChild(loading);
    scrollToBottom();

    try {
        const response = await fetch(`${API_URL}/ask`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ question })
        });

        if (!response.ok) {
            throw new Error(`Server returned ${response.status}`);
        }

        const data = await response.json();

        loading.remove();

        addMessage(
            "assistant",
            data.answer || "I couldn't generate an answer.",
            data.sources || []
        );

    } catch (error) {
        loading.remove();
        addMessage(
            "assistant",
            "Unable to connect to the backend. Please make sure the FastAPI server is running."
        );
        console.error(error);
    } finally {
        sendBtn.disabled = false;
        questionInput.focus();
    }
}

sendBtn.addEventListener("click", askQuestion);

questionInput.addEventListener("keydown", event => {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        askQuestion();
    }
});

document.querySelectorAll(".suggestion").forEach(button => {
    button.addEventListener("click", () => {
        questionInput.value = button.textContent;
        askQuestion();
    });
});

syncBtn.addEventListener("click", async () => {
    syncBtn.disabled = true;
    syncBtn.textContent = "⟳ Syncing...";

    try {
        const response = await fetch(`${API_URL}/sync-drive`, {
            method: "POST"
        });

        if (!response.ok) {
            throw new Error(`Server returned ${response.status}`);
        }

        const data = await response.json();

        addMessage(
            "assistant",
            `Google Drive sync completed successfully.\n\n${JSON.stringify(data, null, 2)}`
        );

    } catch (error) {
        addMessage(
            "assistant",
            "Google Drive sync failed. Please check your backend server."
        );
        console.error(error);
    } finally {
        syncBtn.disabled = false;
        syncBtn.textContent = "↻ Sync Drive";
    }
});

document.getElementById("newChatBtn").addEventListener("click", () => {
    chatArea.innerHTML = "";
    chatArea.appendChild(welcome);
    questionInput.value = "";
});
