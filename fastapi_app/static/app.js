const messagesEl = document.getElementById("messages");
const chatForm = document.getElementById("chat-form");
const chatInput = document.getElementById("chat-input");
const chatSubmit = document.getElementById("chat-submit");

const history = [];
let sessionId = crypto.randomUUID();
let sessionEnded = false;

const renderMessage = (role, content) => {
  const bubble = document.createElement("div");
  bubble.className = `bubble ${role}`;
  bubble.textContent = content;
  messagesEl.appendChild(bubble);
  messagesEl.scrollTop = messagesEl.scrollHeight;
};

const toggleChatLoading = (loading) => {
  chatSubmit.disabled = loading;
  chatSubmit.textContent = loading ? "응답 생성 중..." : "AI에게 전송";
};

chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = chatInput.value.trim();
  if (!message) return;

  renderMessage("user", message);
  history.push({ role: "user", content: message });
  chatInput.value = "";
  toggleChatLoading(true);

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId, message, history }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || data.error || "알 수 없는 오류");

    if (data.session_id) {
      sessionId = data.session_id;
    }

    renderMessage("assistant", data.reply);
    history.push({ role: "assistant", content: data.reply });
  } catch (error) {
    renderMessage("assistant", `⚠️ ${error.message}`);
  } finally {
    toggleChatLoading(false);
  }
});

// 세션 종료 함수
const endSession = async () => {
  if (sessionEnded || history.length === 0) return;
  
  sessionEnded = true;
  
  try {
    // navigator.sendBeacon을 사용하여 페이지 종료 시에도 요청이 전송되도록
    const response = await fetch("/api/chat/end-session", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId }),
      keepalive: true, // 페이지 종료 후에도 요청 완료 보장
    });
    
    if (response.ok) {
      const data = await response.json();
      console.log("세션 분석 완료:", data);
    }
  } catch (error) {
    console.warn("세션 종료 요청 실패:", error);
  }
};

// 페이지를 떠날 때 세션 종료
window.addEventListener("beforeunload", (event) => {
  // beforeunload에서는 async 함수를 기다릴 수 없으므로
  // navigator.sendBeacon을 사용 (Content-Type을 명시하기 위해 Blob 사용)
  if (!sessionEnded && history.length > 0) {
    const blob = new Blob(
      [JSON.stringify({ session_id: sessionId })],
      { type: "application/json" }
    );
    navigator.sendBeacon("/api/chat/end-session", blob);
  }
});

// 페이지 숨김 이벤트 (탭 전환 등)
document.addEventListener("visibilitychange", () => {
  if (document.hidden && !sessionEnded && history.length > 0) {
    endSession();
  }
});

