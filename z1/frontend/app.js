const messages = document.getElementById("messages");
const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message");
const sendButton = document.getElementById("send");
const statusEl = document.getElementById("status");
const learnForm = document.getElementById("learn-form");
const learnResult = document.getElementById("learn-result");

function addMessage(role, text, source = "") {
  const article = document.createElement("article");
  article.className = "message " + role;
  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = role === "bot" ? "Z1" : "YOU";
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  const heading = document.createElement("strong");
  heading.textContent = role === "bot" ? "Z1" + (source ? " · " + source : "") : "YOU";
  const paragraph = document.createElement("p");
  paragraph.textContent = text;
  bubble.append(heading, paragraph);
  article.append(avatar, bubble);
  messages.append(article);
  messages.scrollTop = messages.scrollHeight;
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || "Request failed: " + response.status);
  }
  return response.json();
}

async function checkHealth() {
  try {
    const result = await api("/api/health");
    statusEl.classList.add("online");
    statusEl.lastChild.textContent = result.gemini_enabled ? " Online · AI enabled" : " Online · local mode";
  } catch {
    statusEl.classList.remove("online");
    statusEl.lastChild.textContent = " Backend unavailable";
  }
}

chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = messageInput.value.trim();
  if (!message) return;
  addMessage("user", message);
  messageInput.value = "";
  sendButton.disabled = true;
  sendButton.textContent = "Thinking...";
  try {
    const result = await api("/api/chat", {
      method: "POST",
      body: JSON.stringify({ message })
    });
    const sourceNames = { local_memory: "local memory", gemini: "Gemini AI", fallback: "offline fallback" };
    addMessage("bot", result.answer, sourceNames[result.source] || result.source);
  } catch (error) {
    addMessage("bot", "I could not reach the backend. Check that the Python server is running. " + error.message);
  } finally {
    sendButton.disabled = false;
    sendButton.textContent = "Send ↗";
    messageInput.focus();
  }
});

learnForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = document.getElementById("learn-question").value.trim();
  const answer = document.getElementById("learn-answer").value.trim();
  if (!question || !answer) return;
  learnResult.textContent = "Saving...";
  try {
    const result = await api("/api/learn", {
      method: "POST",
      body: JSON.stringify({ question, answer })
    });
    learnResult.textContent = result.message;
    learnForm.reset();
  } catch (error) {
    learnResult.textContent = "Could not save: " + error.message;
  }
});

checkHealth();
