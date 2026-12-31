/* 小云前端：原生 JS，无框架。 */

const messagesEl = document.getElementById("messages");
const inputEl = document.getElementById("input");
const sendBtn = document.getElementById("send");
const statusEl = document.getElementById("status");
const newChatBtn = document.getElementById("new-chat");

let sessionId = makeId();
let busy = false;

function makeId() {
  if (window.crypto && typeof window.crypto.randomUUID === "function") {
    return window.crypto.randomUUID();
  }
  return `s-${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

function scrollToBottom() {
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function clearWelcome() {
  const welcome = messagesEl.querySelector(".welcome");
  if (welcome) welcome.remove();
}

function addMessage(role, text = "") {
  const wrap = document.createElement("div");
  wrap.className = `message ${role}`;

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;

  wrap.appendChild(bubble);
  messagesEl.appendChild(wrap);
  scrollToBottom();
  return bubble;
}

function addToolCard(name, args) {
  clearWelcome();

  const card = document.createElement("div");
  card.className = "tool-card";

  const head = document.createElement("div");
  head.className = "tool-head";
  head.textContent = `🔧 调用工具：${name}`;

  const argEl = document.createElement("pre");
  argEl.className = "tool-args";
  argEl.textContent = args || "{}";

  const resultEl = document.createElement("div");
  resultEl.className = "tool-result";
  resultEl.textContent = "执行中…";

  card.append(head, argEl, resultEl);
  messagesEl.appendChild(card);
  scrollToBottom();
  return card;
}

function setToolResult(card, result) {
  if (!card) return;
  card.querySelector(".tool-result").textContent = result;
  scrollToBottom();
}

async function sendMessage() {
  const text = inputEl.value.trim();
  if (!text || busy) return;

  clearWelcome();
  addMessage("user", text);

  inputEl.value = "";
  autoResize();
  busy = true;
  sendBtn.disabled = true;

  const bubble = addMessage("assistant", "");
  bubble.classList.add("streaming");

  let currentTool = null;
  let receivedAny = false;

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId, message: text }),
    });

    if (!res.ok) {
      const detail = await res.text();
      throw new Error(`请求失败 ${res.status}：${detail.slice(0, 200)}`);
    }
    if (!res.body) {
      throw new Error("当前浏览器不支持流式响应");
    }

    const reader = res.body.getReader();
    const decoder = new TextDecoder("utf-8");
    let buffer = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });

      // SSE 以空行分隔事件
      const parts = buffer.split("\n\n");
      buffer = parts.pop() || "";

      for (const part of parts) {
        const line = part
          .split("\n")
          .find((l) => l.startsWith("data: "));
        if (!line) continue;

        let event;
        try {
          event = JSON.parse(line.slice(6));
        } catch {
          continue;
        }

        if (event.type === "token") {
          bubble.textContent += event.text;
          receivedAny = true;
          scrollToBottom();
        } else if (event.type === "tool_start") {
          currentTool = addToolCard(event.name, event.arguments);
        } else if (event.type === "tool_result") {
          setToolResult(currentTool, event.result);
          currentTool = null;
        } else if (event.type === "error") {
          bubble.classList.add("error");
          bubble.textContent +=
            (bubble.textContent ? "\n\n" : "") + "⚠️ " + event.message;
          scrollToBottom();
        }
      }
    }

    if (!receivedAny && !bubble.textContent) {
      bubble.textContent = "（模型没有返回内容）";
    }
  } catch (err) {
    bubble.classList.add("error");
    bubble.textContent +=
      (bubble.textContent ? "\n\n" : "") + "⚠️ " + err.message;
    scrollToBottom();
  } finally {
    bubble.classList.remove("streaming");
    busy = false;
    sendBtn.disabled = false;
    inputEl.focus();
  }
}

function autoResize() {
  inputEl.style.height = "auto";
  inputEl.style.height = Math.min(inputEl.scrollHeight, 160) + "px";
}

async function newChat() {
  try {
    await fetch("/api/reset", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId }),
    });
  } catch {
    /* 忽略网络错误，本地照样重置 */
  }

  sessionId = makeId();
  messagesEl.innerHTML = welcomeHtml;
  inputEl.focus();
}

async function checkHealth() {
  try {
    const res = await fetch("/api/health");
    const data = await res.json();
    const mode = data.mock_mode ? " · 演示模式" : "";
    statusEl.innerHTML = `<i class="dot ok"></i> 已连接${mode}`;
  } catch {
    statusEl.innerHTML = `<i class="dot bad"></i> 后端未连接`;
  }
}

const welcomeHtml = messagesEl.innerHTML;

/* ---------- 事件绑定 ---------- */

sendBtn.addEventListener("click", sendMessage);

inputEl.addEventListener("input", autoResize);

inputEl.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    sendMessage();
  }
});

// 事件委托：欢迎区的建议按钮，以及重置后重新生成的按钮都能用
messagesEl.addEventListener("click", (event) => {
  const btn = event.target.closest("button[data-q]");
  if (!btn) return;
  inputEl.value = btn.dataset.q;
  sendMessage();
});

newChatBtn.addEventListener("click", newChat);

checkHealth();
inputEl.focus();
