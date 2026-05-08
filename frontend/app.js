const chatForm = document.querySelector("#chatForm");
const questionInput = document.querySelector("#question");
const sendButton = document.querySelector("#sendButton");
const messagesEl = document.querySelector("#messages");
const promptButtons = document.querySelectorAll(".prompt-chip");

function escapeHtml(value) {
  return value
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

function renderSourceLinks(sources) {
  if (!sources || !sources.length) {
    return "";
  }

  const links = sources
    .map((source) => {
      const safeSource = escapeHtml(source);
      return `知识库内容来源：<a href="${safeSource}" target="_blank" rel="noopener noreferrer">${safeSource}</a>`;
    })
    .join("<br />");
  return `<div class="sources">${links}</div>`;
}

function appendMessage(role, text, sources = []) {
  const message = document.createElement("article");
  message.className = `message ${role}`;
  const avatarText = role === "user" ? "你" : "AI";
  message.innerHTML = `
    <div class="avatar">${avatarText}</div>
    <div class="bubble">
      <div class="message-text">${escapeHtml(text)}</div>
      ${renderSourceLinks(sources)}
    </div>
  `;
  messagesEl.appendChild(message);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return message;
}

function updateAssistantMessage(message, text, sources = []) {
  const textEl = message.querySelector(".message-text");
  const bubble = message.querySelector(".bubble");
  textEl.textContent = text;
  const oldSources = bubble.querySelector(".sources");
  if (oldSources) {
    oldSources.remove();
  }
  if (sources && sources.length) {
    bubble.insertAdjacentHTML("beforeend", renderSourceLinks(sources));
  }
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function resizeInput() {
  questionInput.style.height = "auto";
  questionInput.style.height = `${Math.min(questionInput.scrollHeight, 160)}px`;
}

async function askQuestion(question) {
  const finalQuestion = question.trim();
  if (!finalQuestion) {
    return;
  }

  appendMessage("user", finalQuestion);
  questionInput.value = "";
  resizeInput();

  sendButton.disabled = true;
  sendButton.textContent = "生成中";
  const pendingMessage = appendMessage("assistant", "正在检索知识库并生成回答，请稍等。");

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: finalQuestion }),
    });
    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.detail || "问答服务暂时不可用。");
    }
    updateAssistantMessage(pendingMessage, payload.answer, payload.sources);
  } catch (error) {
    updateAssistantMessage(pendingMessage, error.message || "请求失败，请稍后再试。");
  } finally {
    sendButton.disabled = false;
    sendButton.textContent = "发送";
    questionInput.focus();
  }
}

chatForm.addEventListener("submit", (event) => {
  event.preventDefault();
  askQuestion(questionInput.value);
});

questionInput.addEventListener("input", resizeInput);
questionInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    askQuestion(questionInput.value);
  }
});

promptButtons.forEach((button) => {
  button.addEventListener("click", () => {
    askQuestion(button.dataset.question || button.textContent);
  });
});
