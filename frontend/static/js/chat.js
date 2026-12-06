/**
 * Sportify AI — Gemini Chat Interface, History Persistence, Kannada/English Switching & Controls
 */

(() => {
  const { escapeHtml, renderMarkdown, getSportIconSvg, showToast } = window.SportifyApp;

  const state = {
    sports: [],
    featuredQuestions: [],
    kannadaQuestions: [],
    conversations: [],
    activeConversationId: null,
    messages: [],
    selectedSport: "all",
    selectedLanguage: "auto",
    showKannadaStrip: false,
    isSending: false,
  };

  function getSportLabel(sportId) {
    if (!sportId || sportId === "all") return "All Sports";
    const found = state.sports.find((s) => s.id === sportId);
    return found ? `${found.name} (${found.kannada_name})` : sportId;
  }

  function updateContextBadges() {
    const sportBadge = document.getElementById("activeSportBadge");
    const langBadge = document.getElementById("activeLangBadge");
    if (sportBadge) sportBadge.textContent = getSportLabel(state.selectedSport);
    if (langBadge) {
      const langMap = {
        auto: "Auto (EN / ಕನ್ನಡ)",
        en: "English",
        kn: "ಕನ್ನಡ (Kannada)",
      };
      langBadge.textContent = langMap[state.selectedLanguage] || "Auto";
    }

    document.querySelectorAll("#languageToggle .lang-btn").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.lang === state.selectedLanguage);
    });
    document.querySelectorAll("#sidebarSportsList .sidebar-sport-btn").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.sport === state.selectedSport);
    });
  }

  function renderSidebarSports() {
    const list = document.getElementById("sidebarSportsList");
    if (!list) return;

    const items = [
      { id: "all", name: "All Sports", kannada_name: "ಎಲ್ಲಾ ಕ್ರೀಡೆಗಳು" },
      ...state.sports,
    ];
    list.innerHTML = items
      .map(
        (sp) => `
      <button type="button" class="sidebar-sport-btn ${sp.id === state.selectedSport ? "active" : ""}" data-sport="${escapeHtml(sp.id)}">
        <span>${getSportIconSvg(sp.id)}</span>
        <span>${escapeHtml(sp.name)}</span>
      </button>
    `
      )
      .join("");

    list.querySelectorAll(".sidebar-sport-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.selectedSport = btn.dataset.sport || "all";
        updateContextBadges();
        renderSuggestedChips();
        closeSidebarDrawer();
      });
    });
  }

  function renderSuggestedChips() {
    const chipsBox = document.getElementById("suggestedChips");
    const toggleBtn = document.getElementById("toggleKannadaPromptsBtn");
    if (!chipsBox) return;

    if (toggleBtn) {
      toggleBtn.textContent = state.showKannadaStrip ? "English Prompts" : "ಕನ್ನಡ Prompts";
    }

    let prompts = [];
    if (state.showKannadaStrip || state.selectedLanguage === "kn") {
      prompts = state.kannadaQuestions.map((q) => ({ text: q.text, sport: q.sport, lang: "kn" }));
      if (state.selectedSport !== "all") {
        const sp = state.sports.find((s) => s.id === state.selectedSport);
        const knQ = sp?.suggested_questions?.find((txt) => /[\u0C80-\u0CFF]/.test(txt));
        if (knQ) prompts.unshift({ text: knQ, sport: sp.id, lang: "kn" });
      }
    } else if (state.selectedSport !== "all") {
      const sp = state.sports.find((s) => s.id === state.selectedSport);
      prompts = (sp?.suggested_questions || []).map((txt) => ({ text: txt, sport: sp.id, lang: null }));
    } else {
      prompts = state.featuredQuestions.map((q) => ({ text: q.text, sport: q.sport, lang: q.language }));
    }

    chipsBox.innerHTML = prompts
      .map(
        (p) =>
          `<button type="button" class="suggested-chip" data-q="${escapeHtml(p.text)}" data-sport="${escapeHtml(p.sport || "all")}" data-lang="${escapeHtml(p.lang || "")}">${escapeHtml(p.text)}</button>`
      )
      .join("");

    chipsBox.querySelectorAll(".suggested-chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        if (chip.dataset.sport) state.selectedSport = chip.dataset.sport;
        if (chip.dataset.lang === "kn") state.selectedLanguage = "kn";
        updateContextBadges();
        sendPrompt(chip.dataset.q || "");
      });
    });
  }

  function renderHistoryList() {
    const list = document.getElementById("chatHistoryList");
    const countEl = document.getElementById("historyCount");
    if (!list) return;

    if (countEl) countEl.textContent = String(state.conversations.length);
    if (!state.conversations.length) {
      list.innerHTML = `<p class="history-empty">No saved conversations yet. Start asking!</p>`;
      return;
    }

    list.innerHTML = state.conversations
      .map(
        (c) => `
      <div class="history-item ${c.id === state.activeConversationId ? "active" : ""}" data-conv-id="${escapeHtml(c.id)}" role="button" tabindex="0">
        <div class="history-item-meta">
          <span class="history-item-title">${escapeHtml(c.title || "Sports Chat")}</span>
          <span class="history-item-sub">${escapeHtml(c.sport_category === "all" ? "All Sports" : c.sport_category)} • ${c.message_count || 0} msgs</span>
        </div>
        <button type="button" class="history-del-btn" data-del-id="${escapeHtml(c.id)}" title="Delete chat" aria-label="Delete conversation">✕</button>
      </div>
    `
      )
      .join("");

    list.querySelectorAll(".history-item").forEach((item) => {
      item.addEventListener("click", (e) => {
        if (e.target.closest(".history-del-btn")) return;
        loadConversation(item.dataset.convId);
        closeSidebarDrawer();
      });
    });

    list.querySelectorAll(".history-del-btn").forEach((btn) => {
      btn.addEventListener("click", async (e) => {
        e.stopPropagation();
        await deleteConversation(btn.dataset.delId);
      });
    });
  }

  function renderMessages() {
    const container = document.getElementById("chatMessages");
    if (!container) return;

    if (!state.messages.length) {
      const featured = state.featuredQuestions.length
        ? state.featuredQuestions
        : [
            { text: "Who is the greatest cricket player?", sport: "cricket" },
            { text: "Explain football rules.", sport: "football" },
            { text: "Tell me about the Olympics.", sport: "olympics" },
            { text: "What is the history of kabaddi?", sport: "kabaddi" },
            { text: "Who has won the most Grand Slam titles?", sport: "tennis" },
            { text: "Explain Formula 1 racing.", sport: "formula1" },
          ];

      container.innerHTML = `
        <div class="chat-welcome">
          <span class="welcome-badge">SPORTIFY AI • ENGLISH &amp; ಕನ್ನಡ</span>
          <h3>Ask Anything About World Sports</h3>
          <p>
            Select a sport category on the left, ask in English or Kannada, or try one of the popular questions below.
          </p>
          <div class="welcome-featured-grid">
            ${featured
              .map(
                (q) => `
              <button type="button" class="welcome-q-btn" data-q="${escapeHtml(q.text)}" data-sport="${escapeHtml(q.sport || "all")}">
                <span>${escapeHtml(q.text)}</span>
                <span class="prompt-arrow">→</span>
              </button>
            `
              )
              .join("")}
          </div>
        </div>
      `;

      container.querySelectorAll(".welcome-q-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.selectedSport = btn.dataset.sport || "all";
          updateContextBadges();
          renderSuggestedChips();
          sendPrompt(btn.dataset.q || "");
        });
      });
      return;
    }

    container.innerHTML = state.messages
      .map((msg, idx) => {
        const isAssistant = msg.role === "assistant";
        const bodyHtml = isAssistant
          ? `<div class="ai-markdown">${renderMarkdown(msg.content)}</div>`
          : escapeHtml(msg.content).replace(/\n/g, "<br>");

        const meta = msg.metadata || {};
        const liveBadge = meta.live_grounded
          ? `<span class="live-grounded-tag">Live Data: ${escapeHtml((meta.live_sources || []).join(", ") || "Sports API")}</span>`
          : "";
        const modelTag = isAssistant && meta.model ? `<span>${escapeHtml(meta.model)}</span>` : "";

        return `
          <div class="msg-row ${isAssistant ? "assistant" : "user"}">
            <div class="msg-bubble">${bodyHtml}</div>
            ${
              isAssistant
                ? `<div class="msg-footer">
                    <button type="button" class="copy-btn msg-copy-btn" data-msg-idx="${idx}">
                      <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
                      <span>Copy</span>
                    </button>
                    ${liveBadge}
                    ${modelTag}
                  </div>`
                : ""
            }
          </div>
        `;
      })
      .join("");

    container.querySelectorAll(".msg-copy-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const idx = Number(btn.dataset.msgIdx);
        const text = state.messages[idx]?.content || "";
        try {
          await navigator.clipboard.writeText(text);
          const span = btn.querySelector("span");
          if (span) span.textContent = "Copied!";
          showToast("Response copied to clipboard.", "success");
          setTimeout(() => {
            if (span) span.textContent = "Copy";
          }, 1800);
        } catch {
          showToast("Could not access clipboard.", "info");
        }
      });
    });

    container.scrollTop = container.scrollHeight;
  }

  function appendLoadingIndicator() {
    const container = document.getElementById("chatMessages");
    if (!container) return;
    document.getElementById("aiTypingIndicator")?.remove();
    const row = document.createElement("div");
    row.id = "aiTypingIndicator";
    row.className = "msg-row assistant";
    row.innerHTML = `
      <div class="typing-card">
        <div class="typing-dots"><span></span><span></span><span></span></div>
        <span style="font-size:0.86rem;color:#9fb0d1;">Sportify AI is analyzing stats &amp; rules...</span>
      </div>
    `;
    container.appendChild(row);
    container.scrollTop = container.scrollHeight;
  }

  function closeSidebarDrawer() {
    document.getElementById("chatSidebar")?.classList.remove("open");
    const backdrop = document.getElementById("sidebarBackdrop");
    if (backdrop) backdrop.hidden = true;
  }

  function openSidebarDrawer() {
    document.getElementById("chatSidebar")?.classList.add("open");
    const backdrop = document.getElementById("sidebarBackdrop");
    if (backdrop) backdrop.hidden = false;
  }

  function appendErrorCard(errorMessage, retryPrompt, errorCode = "") {
    const container = document.getElementById("chatMessages");
    if (!container) return;
    const row = document.createElement("div");
    row.className = "msg-row assistant";
    const setupBtnHtml =
      errorCode === "AI_NOT_CONFIGURED"
        ? `<button type="button" class="btn btn-primary btn-sm open-setup-guide-btn">Setup .env Guide</button>`
        : "";
    row.innerHTML = `
      <div class="error-bubble">
        <strong>AI Response Error</strong>
        <span>${escapeHtml(errorMessage)}</span>
        <div style="display:flex;gap:0.5rem;flex-wrap:wrap;">
          ${setupBtnHtml}
          <button type="button" class="btn btn-glass btn-sm retry-send-btn">Retry Question</button>
        </div>
      </div>
    `;
    row.querySelector(".open-setup-guide-btn")?.addEventListener("click", () => {
      window.SportifyApp.openAiSetupModal?.();
    });
    row.querySelector(".retry-send-btn")?.addEventListener("click", () => {
      row.remove();
      sendPrompt(retryPrompt);
    });
    container.appendChild(row);
    container.scrollTop = container.scrollHeight;
  }

  // ------------------------------------------------------------------
  // Server Operations
  // ------------------------------------------------------------------
  async function loadConversations() {
    try {
      const res = await fetch("/api/chat/conversations");
      const data = await res.json();
      state.conversations = data.conversations || [];
      renderHistoryList();
    } catch {
      // Non-fatal
    }
  }

  async function loadConversation(convId) {
    try {
      const res = await fetch(`/api/chat/conversations/${encodeURIComponent(convId)}`);
      if (!res.ok) return;
      const data = await res.json();
      state.activeConversationId = data.conversation.id;
      state.selectedSport = data.conversation.sport_category || "all";
      state.selectedLanguage = data.conversation.language || "auto";
      state.messages = data.messages || [];
      updateContextBadges();
      renderSuggestedChips();
      renderHistoryList();
      renderMessages();
    } catch {
      showToast("Unable to load conversation.", "info");
    }
  }

  async function startNewChat() {
    state.activeConversationId = null;
    state.messages = [];
    renderHistoryList();
    renderMessages();
    document.getElementById("chatInput")?.focus();
  }

  async function clearConversation() {
    if (!state.activeConversationId) {
      state.messages = [];
      renderMessages();
      return;
    }
    try {
      const res = await fetch(
        `/api/chat/conversations/${encodeURIComponent(state.activeConversationId)}/clear`,
        { method: "POST" }
      );
      if (res.ok) {
        state.messages = [];
        renderMessages();
        await loadConversations();
        showToast("Conversation cleared.", "success");
      }
    } catch {
      showToast("Failed to clear conversation.", "info");
    }
  }

  async function deleteConversation(convId) {
    try {
      const res = await fetch(`/api/chat/conversations/${encodeURIComponent(convId)}`, {
        method: "DELETE",
      });
      if (res.ok) {
        if (state.activeConversationId === convId) {
          state.activeConversationId = null;
          state.messages = [];
          renderMessages();
        }
        await loadConversations();
        showToast("Chat removed from history.", "info");
      }
    } catch {
      showToast("Failed to delete conversation.", "info");
    }
  }

  async function sendPrompt(rawText) {
    const message = (rawText || "").trim();
    if (!message || state.isSending) return;

    const input = document.getElementById("chatInput");
    const sendBtn = document.getElementById("sendChatBtn");
    state.isSending = true;
    if (sendBtn) sendBtn.disabled = true;

    // Optimistic UI render
    const tempMessages = [...state.messages, { role: "user", content: message, metadata: {} }];
    state.messages = tempMessages;
    renderMessages();
    appendLoadingIndicator();

    if (input) {
      input.value = "";
      input.style.height = "auto";
      const counter = document.getElementById("charCounter");
      if (counter) counter.textContent = "0 / 4000";
    }

    try {
      const res = await fetch("/api/chat/send", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          conversation_id: state.activeConversationId,
          message,
          sport_category: state.selectedSport,
          language: state.selectedLanguage,
        }),
      });
      const data = await res.json();
      document.getElementById("aiTypingIndicator")?.remove();

      if (!res.ok) {
        // Roll back optimistic user bubble if server rejected before saving
        state.messages = tempMessages.slice(0, -1);
        renderMessages();
        appendErrorCard(data.error || "Unable to generate AI response.", message, data.code || "");
        window.SportifyApp.refreshAiStatusPill?.();
        return;
      }

      window.SportifyApp.refreshAiStatusPill?.();

      state.activeConversationId = data.conversation.id;
      state.messages = [
        ...tempMessages.slice(0, -1),
        data.user_message,
        data.assistant_message,
      ];
      renderMessages();
      await loadConversations();
    } catch {
      document.getElementById("aiTypingIndicator")?.remove();
      state.messages = tempMessages.slice(0, -1);
      renderMessages();
      appendErrorCard("Network error while reaching Sportify AI.", message);
    } finally {
      state.isSending = false;
      if (sendBtn) sendBtn.disabled = false;
      input?.focus();
    }
  }

  function bindChatEvents() {
    const form = document.getElementById("chatForm");
    const input = document.getElementById("chatInput");
    const counter = document.getElementById("charCounter");

    form?.addEventListener("submit", (e) => {
      e.preventDefault();
      sendPrompt(input?.value || "");
    });

    input?.addEventListener("input", () => {
      input.style.height = "auto";
      input.style.height = `${Math.min(input.scrollHeight, 150)}px`;
      input.style.overflowY = input.scrollHeight > 150 ? "auto" : "hidden";
      if (counter) counter.textContent = `${input.value.length} / 4000`;
    });

    input?.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        sendPrompt(input.value);
      }
    });

    document.getElementById("newChatBtn")?.addEventListener("click", startNewChat);
    document.getElementById("clearChatBtn")?.addEventListener("click", clearConversation);

    document.getElementById("toggleKannadaPromptsBtn")?.addEventListener("click", () => {
      state.showKannadaStrip = !state.showKannadaStrip;
      renderSuggestedChips();
    });

    document.querySelectorAll("#languageToggle .lang-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.selectedLanguage = btn.dataset.lang || "auto";
        updateContextBadges();
        renderSuggestedChips();
      });
    });

    document.getElementById("openSidebarBtn")?.addEventListener("click", openSidebarDrawer);
    document.getElementById("closeSidebarBtn")?.addEventListener("click", closeSidebarDrawer);
    document.getElementById("sidebarBackdrop")?.addEventListener("click", closeSidebarDrawer);

    window.addEventListener("sportify:catalog-loaded", (e) => {
      state.sports = e.detail.sports || [];
      state.featuredQuestions = e.detail.featuredQuestions || [];
      state.kannadaQuestions = e.detail.kannadaQuestions || [];
      renderSidebarSports();
      renderSuggestedChips();
      updateContextBadges();
      if (!state.messages.length) renderMessages();
    });

    window.addEventListener("sportify:ask-ai", (e) => {
      const { question, sport, language } = e.detail || {};
      if (sport) state.selectedSport = sport;
      if (language) state.selectedLanguage = language;
      updateContextBadges();
      renderSuggestedChips();

      if (question) {
        sendPrompt(question);
      } else {
        document.getElementById("chatInput")?.focus();
      }
    });

    window.addEventListener("sportify:auth-changed", (e) => {
      if (!e.detail?.user) {
        state.activeConversationId = null;
        state.messages = [];
        renderMessages();
      }
      loadConversations();
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    bindChatEvents();
    renderMessages();
    loadConversations();
  });
})();
