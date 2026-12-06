/**
 * Sportify AI — 18 Sports Encyclopedia Cards, Sport Dossier Modal & Live Sports Hub
 */

(() => {
  const { escapeHtml, getSportIconSvg, jumpToChat, showToast } = window.SportifyApp;

  let allSports = [];
  let activeGroup = "all";
  let searchQuery = "";
  let activeLiveSport = "all";
  let activeStandingSport = "football";
  let modalSportId = null;

  async function loadSportsCatalog() {
    try {
      const res = await fetch("/api/sports");
      const data = await res.json();
      allSports = data.sports || [];
      renderSportsGrid();
      window.dispatchEvent(
        new CustomEvent("sportify:catalog-loaded", {
          detail: {
            sports: allSports,
            featuredQuestions: data.featured_questions || [],
            kannadaQuestions: data.kannada_questions || [],
          },
        })
      );
    } catch {
      showToast("Unable to load sports catalog.", "info");
    }
  }

  function renderSportsGrid() {
    const grid = document.getElementById("sportsCardsGrid");
    if (!grid) return;

    const q = searchQuery.toLowerCase();
    const filtered = allSports.filter((sp) => {
      const matchesGroup = activeGroup === "all" || sp.group === activeGroup;
      const matchesQuery =
        !q ||
        sp.name.toLowerCase().includes(q) ||
        sp.kannada_name.includes(q) ||
        sp.tagline.toLowerCase().includes(q) ||
        sp.group.toLowerCase().includes(q);
      return matchesGroup && matchesQuery;
    });

    if (!filtered.length) {
      grid.innerHTML = `<p class="muted-hint">No sports match "${escapeHtml(searchQuery)}". Try clearing your filter.</p>`;
      return;
    }

    grid.innerHTML = filtered
      .map(
        (sp) => `
      <article class="sport-card" data-sport-id="${escapeHtml(sp.id)}">
        <div class="sport-card-head">
          <div class="sport-icon-box">${getSportIconSvg(sp.id)}</div>
          <span class="sport-group-tag">${escapeHtml(sp.group)}</span>
        </div>
        <div>
          <h3>${escapeHtml(sp.name)}</h3>
          <span class="sport-kn">${escapeHtml(sp.kannada_name)}</span>
        </div>
        <p class="sport-tagline">${escapeHtml(sp.tagline)}</p>
        <div class="sport-card-actions">
          <button type="button" class="btn btn-glass btn-sm sport-guide-btn" data-id="${escapeHtml(sp.id)}">Explore Guide</button>
          <button type="button" class="btn btn-primary btn-sm sport-chat-btn" data-id="${escapeHtml(sp.id)}">Ask AI →</button>
        </div>
      </article>
    `
      )
      .join("");

    grid.querySelectorAll(".sport-guide-btn").forEach((btn) => {
      btn.addEventListener("click", () => openSportModal(btn.dataset.id));
    });
    grid.querySelectorAll(".sport-chat-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const sp = allSports.find((item) => item.id === btn.dataset.id);
        const prompt = sp?.suggested_questions?.[0] || "";
        jumpToChat(prompt, btn.dataset.id);
      });
    });
  }

  async function openSportModal(sportId) {
    const modal = document.getElementById("sportModal");
    const body = document.getElementById("sportModalBody");
    const title = document.getElementById("sportModalTitle");
    const sub = document.getElementById("sportModalSub");
    const iconEl = document.getElementById("sportModalIcon");
    if (!modal || !body) return;

    modalSportId = sportId;
    modal.hidden = false;
    body.innerHTML = `<p class="muted-hint">Loading knowledge dossier...</p>`;

    try {
      const res = await fetch(`/api/sports/${encodeURIComponent(sportId)}`);
      const data = await res.json();
      const sp = data.sport;
      if (!sp) throw new Error("Not found");

      if (iconEl) iconEl.innerHTML = getSportIconSvg(sp.id);
      if (title) title.textContent = `${sp.name} (${sp.kannada_name})`;
      if (sub) sub.textContent = `${sp.governing_body} • ${sp.origin}`;

      body.innerHTML = `
        <div class="dossier-section">
          <h4>Overview</h4>
          <p>${escapeHtml(sp.overview)}</p>
        </div>
        <div class="dossier-section">
          <h4>Key Rules &amp; Format</h4>
          <ul class="dossier-list">
            ${(sp.rules_summary || []).map((r) => `<li>${escapeHtml(r)}</li>`).join("")}
          </ul>
        </div>
        <div class="dossier-section">
          <h4>Famous Players &amp; Achievements</h4>
          <ul class="dossier-list">
            ${(sp.famous_players || [])
              .map((p) => `<li><strong>${escapeHtml(p.name)}</strong> (${escapeHtml(p.country)}) — ${escapeHtml(p.highlight)}</li>`)
              .join("")}
          </ul>
        </div>
        <div class="dossier-section">
          <h4>Notable World Records</h4>
          <ul class="dossier-list">
            ${(sp.world_records || []).map((w) => `<li>${escapeHtml(w)}</li>`).join("")}
          </ul>
        </div>
        <div class="dossier-section">
          <h4>Major Tournaments</h4>
          <div class="dossier-tags">
            ${(sp.major_tournaments || []).map((t) => `<span class="dossier-tag">${escapeHtml(t)}</span>`).join("")}
          </div>
        </div>
        <div class="dossier-section">
          <h4>Leading Nations</h4>
          <div class="dossier-tags">
            ${(sp.top_countries || []).map((c) => `<span class="dossier-tag">${escapeHtml(c)}</span>`).join("")}
          </div>
        </div>
        <div class="dossier-section">
          <h4>Ask Sportify AI</h4>
          <div class="dossier-tags">
            ${(sp.suggested_questions || [])
              .map(
                (q) =>
                  `<button type="button" class="suggested-chip modal-q-chip" data-q="${escapeHtml(q)}">${escapeHtml(q)}</button>`
              )
              .join("")}
          </div>
        </div>
      `;

      body.querySelectorAll(".modal-q-chip").forEach((chip) => {
        chip.addEventListener("click", () => {
          modal.hidden = true;
          jumpToChat(chip.dataset.q || "", sp.id);
        });
      });
    } catch {
      body.innerHTML = `<p class="form-error">Could not load details for this sport.</p>`;
    }
  }

  // ------------------------------------------------------------------
  // Live Sports Hub (Scores, Standings, Entity Lookup)
  // ------------------------------------------------------------------
  async function loadLiveScores(sport = activeLiveSport) {
    activeLiveSport = sport;
    const grid = document.getElementById("liveMatchesGrid");
    const warningsBox = document.getElementById("liveFeedWarnings");
    const updatedTag = document.getElementById("liveUpdatedTag");
    if (!grid) return;

    grid.innerHTML = `<p class="muted-hint">Fetching live sports scores &amp; schedules...</p>`;
    if (warningsBox) warningsBox.hidden = true;

    try {
      const res = await fetch(`/api/sports/live?sport=${encodeURIComponent(sport)}`);
      const data = await res.json();

      if (updatedTag && data.updated_at) {
        const dt = new Date(data.updated_at);
        updatedTag.textContent = `Updated ${dt.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}`;
      }

      if (warningsBox && data.warnings?.length) {
        warningsBox.textContent = data.warnings.join(" • ");
        warningsBox.hidden = false;
      }

      const matches = data.matches || [];
      if (!matches.length) {
        grid.innerHTML = `
          <div class="glass-card match-card" style="grid-column: 1 / -1;">
            <p class="muted-hint">No live or upcoming matches returned right now for this category. You can ask Sportify AI about upcoming tournament dates or try another sport filter above.</p>
          </div>
        `;
        return;
      }

      grid.innerHTML = matches
        .map(
          (m) => `
        <article class="match-card">
          <div class="match-card-top">
            <span class="match-league">${escapeHtml(m.league)}</span>
            <span class="match-state-pill ${escapeHtml(m.state)}">${escapeHtml(m.state)}</span>
          </div>
          <div class="match-teams">
            <div class="team-row">
              <span class="team-name">${escapeHtml(m.away.name)}</span>
              <span class="team-score">${escapeHtml(m.away.score)}</span>
            </div>
            <div class="team-row">
              <span class="team-name">${escapeHtml(m.home.name)}</span>
              <span class="team-score">${escapeHtml(m.home.score)}</span>
            </div>
          </div>
          <div class="match-card-foot">
            <span>${escapeHtml(m.status_text)}${m.venue ? ` • ${escapeHtml(m.venue)}` : ""}</span>
            <button type="button" class="copy-btn ask-match-btn" data-sport="${escapeHtml(m.sport)}" data-title="${escapeHtml(m.title)}">Ask AI</button>
          </div>
        </article>
      `
        )
        .join("");

      grid.querySelectorAll(".ask-match-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          jumpToChat(`Give me insights and key context on ${btn.dataset.title} (${btn.dataset.sport}).`, btn.dataset.sport);
        });
      });
    } catch {
      grid.innerHTML = `<p class="form-error">Failed to fetch live scores from server.</p>`;
    }
  }

  async function loadStandings(sport = activeStandingSport) {
    activeStandingSport = sport;
    const titleEl = document.getElementById("standingsTitle");
    const sourceEl = document.getElementById("standingsSource");
    const wrap = document.getElementById("standingsTableWrap");
    if (!wrap) return;

    wrap.innerHTML = `<p class="muted-hint">Loading standings...</p>`;
    try {
      const res = await fetch(`/api/sports/standings?sport=${encodeURIComponent(sport)}`);
      const data = await res.json();
      if (titleEl) titleEl.textContent = data.title || "Standings";
      if (sourceEl) sourceEl.textContent = data.source || "Live Feed";

      if (!data.rows?.length) {
        wrap.innerHTML = `<p class="muted-hint">${escapeHtml(data.note || "No standings available right now.")}</p>`;
        return;
      }

      const cols = data.columns || ["Rank", "Team", "Code", "GP", "Pts"];
      wrap.innerHTML = `
        <table class="standings-table">
          <thead><tr>${cols.map((c) => `<th>${escapeHtml(c)}</th>`).join("")}</tr></thead>
          <tbody>
            ${data.rows
              .map(
                (r) => `
              <tr>
                <td><strong>${escapeHtml(r.rank)}</strong></td>
                <td>${escapeHtml(r.name)}</td>
                <td>${escapeHtml(r.team)}</td>
                <td>${escapeHtml(r.played)}</td>
                <td><strong>${escapeHtml(r.points)}</strong></td>
              </tr>
            `
              )
              .join("")}
          </tbody>
        </table>
      `;
    } catch {
      wrap.innerHTML = `<p class="form-error">Could not load standings right now.</p>`;
    }
  }

  async function handleEntitySearch(evt) {
    evt.preventDefault();
    const input = document.getElementById("entitySearchInput");
    const container = document.getElementById("entitySearchResults");
    const query = input?.value.trim() || "";
    if (!query || !container) return;

    container.innerHTML = `<p class="muted-hint">Searching players, teams, and sports legends for "${escapeHtml(query)}"...</p>`;
    try {
      const res = await fetch(`/api/sports/search?q=${encodeURIComponent(query)}`);
      const data = await res.json();
      if (!res.ok) {
        container.innerHTML = `<p class="form-error">${escapeHtml(data.error || "Search failed.")}</p>`;
        return;
      }

      const cards = [];

      for (const leg of data.legends || []) {
        cards.push(`
          <article class="entity-card">
            <div class="match-card-top">
              <span class="match-league">${escapeHtml(leg.sport)} • Hall of Legends</span>
              <span class="match-state-pill live">Verified</span>
            </div>
            <h4>${escapeHtml(leg.name)}</h4>
            <p class="sport-tagline">${escapeHtml(leg.country)} — ${escapeHtml(leg.highlight)}</p>
            <div>
              <button type="button" class="btn btn-glass btn-sm entity-ask-btn" data-name="${escapeHtml(leg.name)}" data-sport="${escapeHtml(leg.sport_id)}">Ask AI About ${escapeHtml(leg.name)}</button>
            </div>
          </article>
        `);
      }

      for (const p of data.players || []) {
        cards.push(`
          <article class="entity-card">
            <div class="entity-head">
              ${p.thumb ? `<img src="${escapeHtml(p.thumb)}" alt="${escapeHtml(p.name)}" class="entity-thumb" loading="lazy">` : ""}
              <div>
                <h4>${escapeHtml(p.name)}</h4>
                <span class="sport-kn">${escapeHtml(p.sport)} • ${escapeHtml(p.team)}</span>
              </div>
            </div>
            <p class="sport-tagline">${escapeHtml(p.nationality)} ${p.position ? `• ${escapeHtml(p.position)}` : ""}</p>
            ${p.bio ? `<p class="sport-tagline">${escapeHtml(p.bio)}...</p>` : ""}
            <div>
              <button type="button" class="btn btn-glass btn-sm entity-ask-btn" data-name="${escapeHtml(p.name)}" data-sport="all">Ask AI Stats &amp; Career</button>
            </div>
          </article>
        `);
      }

      for (const t of data.teams || []) {
        cards.push(`
          <article class="entity-card">
            <div class="entity-head">
              ${t.badge ? `<img src="${escapeHtml(t.badge)}" alt="${escapeHtml(t.name)}" class="entity-thumb" loading="lazy">` : ""}
              <div>
                <h4>${escapeHtml(t.name)}</h4>
                <span class="sport-kn">${escapeHtml(t.sport)} • ${escapeHtml(t.league)}</span>
              </div>
            </div>
            <p class="sport-tagline">${escapeHtml(t.country)} ${t.stadium ? `• ${escapeHtml(t.stadium)}` : ""}</p>
            <div>
              <button type="button" class="btn btn-glass btn-sm entity-ask-btn" data-name="${escapeHtml(t.name)}" data-sport="all">Ask AI About Team</button>
            </div>
          </article>
        `);
      }

      if (!cards.length) {
        container.innerHTML = `<p class="muted-hint">No direct database match for "${escapeHtml(query)}". Try asking Sportify AI directly in the chat studio!</p>`;
        return;
      }

      container.innerHTML = cards.join("");
      container.querySelectorAll(".entity-ask-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          jumpToChat(`Tell me detailed career achievements, records, and stats for ${btn.dataset.name}.`, btn.dataset.sport || "all");
        });
      });
    } catch {
      container.innerHTML = `<p class="form-error">Search failed due to a network error.</p>`;
    }
  }

  function bindEvents() {
    document.querySelectorAll("#sportGroupPills .filter-pill").forEach((pill) => {
      pill.addEventListener("click", () => {
        document.querySelectorAll("#sportGroupPills .filter-pill").forEach((p) => p.classList.remove("active"));
        pill.classList.add("active");
        activeGroup = pill.dataset.group || "all";
        renderSportsGrid();
      });
    });

    document.getElementById("sportSearchInput")?.addEventListener("input", (e) => {
      searchQuery = e.target.value.trim();
      renderSportsGrid();
    });

    const closeModal = () => {
      const m = document.getElementById("sportModal");
      if (m) m.hidden = true;
    };
    document.getElementById("closeSportModalBtn")?.addEventListener("click", closeModal);
    document.getElementById("sportModalCloseFooter")?.addEventListener("click", closeModal);
    document.getElementById("sportModal")?.addEventListener("click", (e) => {
      if (e.target.id === "sportModal") closeModal();
    });
    document.getElementById("sportModalAskAiBtn")?.addEventListener("click", () => {
      closeModal();
      if (modalSportId) jumpToChat("", modalSportId);
    });

    // Live Hub Tabs
    document.querySelectorAll(".hub-tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        document.querySelectorAll(".hub-tab").forEach((t) => t.classList.remove("active"));
        tab.classList.add("active");
        const target = tab.dataset.tab;
        document.querySelectorAll(".hub-panel").forEach((panel) => {
          panel.hidden = panel.id !== `panel-${target}`;
        });
        if (target === "standings") loadStandings(activeStandingSport);
      });
    });

    document.querySelectorAll("#liveSportFilter .filter-pill").forEach((pill) => {
      pill.addEventListener("click", () => {
        document.querySelectorAll("#liveSportFilter .filter-pill").forEach((p) => p.classList.remove("active"));
        pill.classList.add("active");
        loadLiveScores(pill.dataset.liveSport || "all");
      });
    });

    document.querySelectorAll("#standingsSportFilter .filter-pill").forEach((pill) => {
      pill.addEventListener("click", () => {
        document.querySelectorAll("#standingsSportFilter .filter-pill").forEach((p) => p.classList.remove("active"));
        pill.classList.add("active");
        loadStandings(pill.dataset.standingSport || "football");
      });
    });

    document.getElementById("refreshLiveBtn")?.addEventListener("click", () => {
      loadLiveScores(activeLiveSport);
      loadStandings(activeStandingSport);
      showToast("Refreshing live sports feeds...", "info");
    });

    document.getElementById("entitySearchForm")?.addEventListener("submit", handleEntitySearch);
  }

  document.addEventListener("DOMContentLoaded", () => {
    bindEvents();
    loadSportsCatalog();
    loadLiveScores("all");
  });
})();
