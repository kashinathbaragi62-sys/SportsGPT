/**
 * Sportify AI — Core App Bootstrap, Auth, Safe Markdown Renderer, and Sport Icons
 */

(() => {
  const SPORT_ICONS = {
    all: `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M3.6 9h16.8M3.6 15h16.8M12 3a14 14 0 0 0 0 18M12 3a14 14 0 0 1 0 18"/></svg>`,
    cricket: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 19l8.5-8.5m-1.5-4L17.5 12l-3 3L9 9.5l3-3z"/><circle cx="18" cy="18" r="2.5"/></svg>`,
    football: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><polygon points="12 7 15.5 9.8 14.2 14 9.8 14 8.5 9.8"/><path d="M12 3v4M20.5 9.5l-5 .3M17.5 19l-3.3-5M6.5 19l3.3-5M3.5 9.5l5 .3"/></svg>`,
    basketball: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3v18M5.8 5.8c3.2 3.2 3.2 9.2 0 12.4M18.2 5.8c-3.2 3.2-3.2 9.2 0 12.4"/></svg>`,
    volleyball: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M12 12c0-4 2.5-7 6-8.5M12 12c-3.5 2-7.5 1.5-9-1M12 12c1 4 0 7.5-2 9"/></svg>`,
    kabaddi: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2"><circle cx="9" cy="6" r="2"/><circle cx="16" cy="7" r="2"/><path d="M5 20l3-6 3 2 2 4M14 13l4-1 2 6M8 10l5 2 3-2"/></svg>`,
    badminton: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2"><ellipse cx="14.5" cy="8.5" rx="4.5" ry="5.5" transform="rotate(45 14.5 8.5)"/><path d="M10.5 12.5L4 19M12.5 5.5l4 4M10.5 7.5l4 4"/></svg>`,
    tennis: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M6.5 4.8a8.5 8.5 0 0 1 0 14.4M17.5 4.8a8.5 8.5 0 0 0 0 14.4"/></svg>`,
    hockey: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2"><path d="M6 4v12a3 3 0 0 0 3 3h5"/><circle cx="18" cy="18" r="2"/></svg>`,
    athletics: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2"><circle cx="14" cy="5" r="2"/><path d="M7 21l3-6 3 2 2 4M9 11l4-2 4 3 3-1"/></svg>`,
    formula1: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 14h15l3-2-3-2h-4l-2-2H8l-2 2H3z"/><circle cx="7" cy="16" r="2"/><circle cx="17" cy="16" r="2"/></svg>`,
    chess: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2"><path d="M8 20h8M9 17h6l-1-6 3-3-2-4h-6l-2 4 3 3-1 6z"/><circle cx="12" cy="3" r="1"/></svg>`,
    baseball: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M7 5.5c2 2.5 2 10.5 0 13M17 5.5c-2 2.5-2 10.5 0 13"/></svg>`,
    rugby: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2"><ellipse cx="12" cy="12" rx="9" ry="5.5" transform="rotate(-35 12 12)"/><path d="M9.5 14.5l5-5M10.5 11.5l2 2"/></svg>`,
    wrestling: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2"><circle cx="8" cy="7" r="2"/><circle cx="16" cy="7" r="2"/><path d="M5 19l3-7 4 2 4-2 3 7"/></svg>`,
    boxing: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2"><path d="M7 10a5 5 0 0 1 10 0v4a4 4 0 0 1-4 4h-2a4 4 0 0 1-4-4v-4z"/><path d="M7 12h4M9 18v3h6v-3"/></svg>`,
    swimming: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2"><circle cx="15" cy="7" r="2"/><path d="M4 16c2 1.5 4 1.5 6 0s4-1.5 6 0 4 1.5 4 0M4 20c2 1.5 4 1.5 6 0s4-1.5 6 0 4 1.5 4 0M7 13l5-3 4 3"/></svg>`,
    olympics: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="6.5" cy="9.5" r="3"/><circle cx="12" cy="9.5" r="3"/><circle cx="17.5" cy="9.5" r="3"/><circle cx="9.2" cy="13.5" r="3"/><circle cx="14.8" cy="13.5" r="3"/></svg>`,
    esports: `<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="7" width="18" height="10" rx="4"/><path d="M7 12h4M9 10v4"/><circle cx="15.5" cy="11" r="1"/><circle cx="17.5" cy="13" r="1"/></svg>`,
  };

  function escapeHtml(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function renderInlineMarkdown(escapedLine) {
    return escapedLine
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/\*([^*]+)\*/g, "<em>$1</em>");
  }

  /**
   * Lightweight XSS-safe Markdown renderer supporting headings, lists, blockquotes, and tables.
   */
  function renderMarkdown(rawText) {
    const lines = String(rawText ?? "").replace(/\r\n/g, "\n").split("\n");
    const out = [];
    let i = 0;

    while (i < lines.length) {
      const line = lines[i];
      const trimmed = line.trim();

      if (!trimmed) {
        i++;
        continue;
      }

      // Markdown table detection
      if (trimmed.startsWith("|") && i + 1 < lines.length && /^\|?[\s:-]+\|/.test(lines[i + 1].trim())) {
        const parseRow = (rowStr) =>
          rowStr
            .trim()
            .replace(/^\|/, "")
            .replace(/\|$/, "")
            .split("|")
            .map((cell) => renderInlineMarkdown(escapeHtml(cell.trim())));

        const headers = parseRow(trimmed);
        i += 2; // Skip separator row
        const bodyRows = [];
        while (i < lines.length && lines[i].trim().startsWith("|")) {
          bodyRows.push(parseRow(lines[i]));
          i++;
        }
        out.push("<table><thead><tr>" + headers.map((h) => `<th>${h}</th>`).join("") + "</tr></thead><tbody>");
        for (const r of bodyRows) {
          out.push("<tr>" + r.map((c) => `<td>${c}</td>`).join("") + "</tr>");
        }
        out.push("</tbody></table>");
        continue;
      }

      // Horizontal rule
      if (/^[-*_]{3,}$/.test(trimmed)) {
        out.push("<hr>");
        i++;
        continue;
      }

      // Headings
      const hMatch = /^(#{1,4})\s+(.+)$/.exec(trimmed);
      if (hMatch) {
        const level = hMatch[1].length;
        out.push(`<h${level}>${renderInlineMarkdown(escapeHtml(hMatch[2]))}</h${level}>`);
        i++;
        continue;
      }

      // Blockquote
      if (trimmed.startsWith(">")) {
        const quoteLines = [];
        while (i < lines.length && lines[i].trim().startsWith(">")) {
          quoteLines.push(renderInlineMarkdown(escapeHtml(lines[i].trim().replace(/^>\s?/, ""))));
          i++;
        }
        out.push(`<blockquote>${quoteLines.join("<br>")}</blockquote>`);
        continue;
      }

      // Unordered list
      if (/^[-*•]\s+/.test(trimmed)) {
        const items = [];
        while (i < lines.length && /^[-*•]\s+/.test(lines[i].trim())) {
          items.push(`<li>${renderInlineMarkdown(escapeHtml(lines[i].trim().replace(/^[-*•]\s+/, "")))}</li>`);
          i++;
        }
        out.push(`<ul>${items.join("")}</ul>`);
        continue;
      }

      // Ordered list
      if (/^\d+\.\s+/.test(trimmed)) {
        const items = [];
        while (i < lines.length && /^\d+\.\s+/.test(lines[i].trim())) {
          items.push(`<li>${renderInlineMarkdown(escapeHtml(lines[i].trim().replace(/^\d+\.\s+/, "")))}</li>`);
          i++;
        }
        out.push(`<ol>${items.join("")}</ol>`);
        continue;
      }

      // Paragraph
      const paraLines = [];
      while (
        i < lines.length &&
        lines[i].trim() &&
        !/^[-*_]{3,}$/.test(lines[i].trim()) &&
        !/^(#{1,4})\s+/.test(lines[i].trim()) &&
        !/^[-*•]\s+/.test(lines[i].trim()) &&
        !/^\d+\.\s+/.test(lines[i].trim()) &&
        !lines[i].trim().startsWith(">") &&
        !lines[i].trim().startsWith("|")
      ) {
        paraLines.push(renderInlineMarkdown(escapeHtml(lines[i].trim())));
        i++;
      }
      out.push(`<p>${paraLines.join("<br>")}</p>`);
    }

    return out.join("");
  }

  function showToast(message, type = "info") {
    const container = document.getElementById("toastContainer");
    if (!container) return;
    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(() => {
      toast.remove();
    }, 3400);
  }

  function getSportIconSvg(sportId) {
    return SPORT_ICONS[sportId] || SPORT_ICONS.all;
  }

  // ------------------------------------------------------------------
  // Authentication Modal & Session State
  // ------------------------------------------------------------------
  let authMode = "login";
  let currentUser = null;

  function renderAuthArea() {
    const area = document.getElementById("authArea");
    if (!area) return;

    if (currentUser) {
      const initial = (currentUser.name || "U").charAt(0).toUpperCase();
      area.innerHTML = `
        <div class="user-pill">
          <span class="user-avatar">${escapeHtml(initial)}</span>
          <span>${escapeHtml(currentUser.name)}</span>
          <button type="button" class="btn btn-glass btn-sm" id="logoutBtn">Logout</button>
        </div>
      `;
      document.getElementById("logoutBtn")?.addEventListener("click", handleLogout);
    } else {
      area.innerHTML = `<button type="button" class="btn btn-glass btn-sm" id="openAuthBtn">Login / Signup</button>`;
      document.getElementById("openAuthBtn")?.addEventListener("click", () => openAuthModal("login"));
    }
  }

  function setAuthMode(mode) {
    authMode = mode;
    const isSignup = mode === "signup";
    document.querySelectorAll(".auth-tab").forEach((tab) => {
      tab.classList.toggle("active", tab.dataset.authMode === mode);
    });
    const nameGroup = document.getElementById("authNameGroup");
    const langGroup = document.getElementById("authLangGroup");
    const submitBtn = document.getElementById("authSubmitBtn");
    const nameInput = document.getElementById("authName");
    const errorBox = document.getElementById("authErrorBox");

    if (nameGroup) nameGroup.hidden = !isSignup;
    if (langGroup) langGroup.hidden = !isSignup;
    if (nameInput) nameInput.required = isSignup;
    if (submitBtn) submitBtn.textContent = isSignup ? "Create Sportify Account" : "Login";
    if (errorBox) errorBox.hidden = true;
  }

  function openAuthModal(mode = "login") {
    const modal = document.getElementById("authModal");
    if (!modal) return;
    setAuthMode(mode);
    modal.hidden = false;
    document.getElementById("authEmail")?.focus();
  }

  function closeAuthModal() {
    const modal = document.getElementById("authModal");
    if (modal) modal.hidden = true;
  }

  async function refreshAuthStatus() {
    try {
      const res = await fetch("/api/auth/me");
      const data = await res.json();
      currentUser = data.authenticated ? data.user : null;
      renderAuthArea();
    } catch {
      currentUser = null;
      renderAuthArea();
    }
  }

  async function handleLogout() {
    try {
      await fetch("/api/auth/logout", { method: "POST" });
      currentUser = null;
      renderAuthArea();
      showToast("Signed out cleanly.", "info");
      window.dispatchEvent(new CustomEvent("sportify:auth-changed", { detail: { user: null } }));
    } catch {
      showToast("Could not sign out right now.", "info");
    }
  }

  async function handleAuthSubmit(evt) {
    evt.preventDefault();
    const errorBox = document.getElementById("authErrorBox");
    const submitBtn = document.getElementById("authSubmitBtn");
    const email = document.getElementById("authEmail")?.value.trim() || "";
    const password = document.getElementById("authPassword")?.value || "";
    const name = document.getElementById("authName")?.value.trim() || "";
    const preferred_language = document.getElementById("authLanguage")?.value || "auto";

    if (errorBox) errorBox.hidden = true;
    if (submitBtn) submitBtn.disabled = true;

    const endpoint = authMode === "signup" ? "/api/auth/signup" : "/api/auth/login";
    const body =
      authMode === "signup"
        ? { name, email, password, preferred_language }
        : { email, password };

    try {
      const res = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const data = await res.json();
      if (!res.ok) {
        if (errorBox) {
          errorBox.textContent = data.error || "Authentication failed.";
          errorBox.hidden = false;
        }
        return;
      }

      currentUser = data.user;
      renderAuthArea();
      closeAuthModal();
      document.getElementById("authForm")?.reset();
      showToast(`Welcome, ${currentUser.name}!`, "success");
      window.dispatchEvent(new CustomEvent("sportify:auth-changed", { detail: { user: currentUser } }));
    } catch {
      if (errorBox) {
        errorBox.textContent = "Network error while contacting server.";
        errorBox.hidden = false;
      }
    } finally {
      if (submitBtn) submitBtn.disabled = false;
    }
  }

  function jumpToChat(question = "", sport = "all", language = null) {
    const chatSection = document.getElementById("chat-workspace");
    if (chatSection) {
      chatSection.scrollIntoView({ behavior: "smooth", block: "start" });
    }
    window.dispatchEvent(
      new CustomEvent("sportify:ask-ai", {
        detail: { question, sport, language },
      })
    );
  }

  function initNavigation() {
    const toggle = document.getElementById("mobileNavToggle");
    const nav = document.getElementById("mainNav");
    const navLinks = Array.from(nav?.querySelectorAll("a.nav-link") || []);

    const setActiveNav = (hash) => {
      navLinks.forEach((link) => {
        link.classList.toggle("active", link.getAttribute("href") === hash);
      });
    };

    toggle?.addEventListener("click", () => {
      const open = nav?.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });

    navLinks.forEach((link) => {
      link.addEventListener("click", () => {
        setActiveNav(link.getAttribute("href"));
        nav?.classList.remove("open");
        toggle?.setAttribute("aria-expanded", "false");
      });
    });

    const sectionIds = ["home", "explore-sports", "chat-workspace", "live-scores", "about-us"];
    const sections = sectionIds.map((id) => document.getElementById(id)).filter(Boolean);

    const updateActiveFromScroll = () => {
      const scrollMarker = window.scrollY + 140;
      let currentId = "home";
      for (const sec of sections) {
        if (sec.offsetTop <= scrollMarker) {
          currentId = sec.id;
        }
      }
      setActiveNav(`#${currentId}`);
    };

    window.addEventListener("scroll", updateActiveFromScroll, { passive: true });
    updateActiveFromScroll();

    document.getElementById("heroStartChatBtn")?.addEventListener("click", () => jumpToChat());
    document.getElementById("aboutStartChatBtn")?.addEventListener("click", () => jumpToChat());

    document.querySelectorAll("#heroQuickPrompts .showcase-prompt-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        jumpToChat(btn.dataset.question || "", btn.dataset.sport || "all", btn.dataset.lang || null);
      });
    });
  }

  function openAiSetupModal() {
    const m = document.getElementById("aiSetupModal");
    if (m) m.hidden = false;
  }

  function closeAiSetupModal() {
    const m = document.getElementById("aiSetupModal");
    if (m) m.hidden = true;
  }

  function initModals() {
    document.querySelectorAll(".auth-tab").forEach((tab) => {
      tab.addEventListener("click", () => setAuthMode(tab.dataset.authMode));
    });
    document.getElementById("closeAuthModalBtn")?.addEventListener("click", closeAuthModal);
    document.getElementById("authModal")?.addEventListener("click", (e) => {
      if (e.target.id === "authModal") closeAuthModal();
    });
    document.getElementById("authForm")?.addEventListener("submit", handleAuthSubmit);

    document.getElementById("closeAiSetupModalBtn")?.addEventListener("click", closeAiSetupModal);
    document.getElementById("aiSetupModal")?.addEventListener("click", (e) => {
      if (e.target.id === "aiSetupModal") closeAiSetupModal();
    });
    document.getElementById("copyEnvSnippetBtn")?.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText("GEMINI_API_KEY=");
        showToast("Copied GEMINI_API_KEY= to clipboard.", "success");
      } catch {
        showToast("Open .env and set GEMINI_API_KEY=your_key", "info");
      }
    });
    document.getElementById("verifyAiSetupBtn")?.addEventListener("click", async () => {
      const health = await refreshAiStatusPill();
      if (health?.ai_configured) {
        closeAiSetupModal();
        showToast("Google Gemini API key verified! You can start chatting now.", "success");
      } else {
        showToast("GEMINI_API_KEY is still empty in .env. Paste your key and save .env first.", "info");
      }
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        closeAuthModal();
        closeAiSetupModal();
        const sportModal = document.getElementById("sportModal");
        if (sportModal) sportModal.hidden = true;
      }
    });
  }

  async function refreshAiStatusPill() {
    const pill = document.getElementById("aiStatusPill");
    if (!pill) return null;
    try {
      const res = await fetch("/api/health");
      const data = await res.json();
      const dot = pill.querySelector(".status-dot");
      const label = pill.querySelector(".status-label");
      if (dot) {
        dot.classList.toggle("online", Boolean(data.ai_configured));
        dot.classList.toggle("warn", !data.ai_configured);
      }
      if (label) {
        label.textContent = data.ai_configured ? "Gemini Ready" : "API Key Needed";
      }
      return data;
    } catch {
      return null;
    }
  }

  window.SportifyApp = {
    escapeHtml,
    renderMarkdown,
    showToast,
    getSportIconSvg,
    jumpToChat,
    openAuthModal,
    refreshAiStatusPill,
    openAiSetupModal,
  };

  document.addEventListener("DOMContentLoaded", () => {
    initNavigation();
    initModals();
    renderAuthArea();
    refreshAuthStatus();
    refreshAiStatusPill();
    document.getElementById("aiStatusPill")?.addEventListener("click", async () => {
      const health = await refreshAiStatusPill();
      if (health?.ai_configured) {
        showToast("Google Gemini AI is configured and ready!", "success");
      } else {
        openAiSetupModal();
      }
    });
  });
})();
