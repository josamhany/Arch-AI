/* =====================================================================
   workspace.js — 3-region workspace: Stage Map, Mentor Chat, Decisions & Artifacts
   ===================================================================== */

import { api } from "../core/api.js";
import { clear, getBootstrap, h, qs } from "../core/dom.js";
import { formatDateTime, humanizeKey } from "../core/format.js";
import { renderMarkdown } from "../core/markdown.js";
import { openModal } from "../core/modal.js";
import { showXpToast, toast } from "../core/toast.js";
import { renderEmpty } from "../components/emptyState.js";
import { renderErrorBanner } from "../components/errors.js";
import { showSkeleton } from "../components/skeleton.js";

const bootstrap = getBootstrap();
const projectId = bootstrap.projectId;

const titleEl = qs("[data-workspace-title]");
const degradedEl = qs("[data-workspace-degraded]");
const stageMapEl = qs("[data-stage-map]");
const chatLogEl = qs("[data-chat-log]");
const loadEarlierBtn = qs("[data-load-earlier]");
const chatForm = qs("[data-chat-form]");
const chatInput = qs("[data-chat-input]");
const modeSelect = qs("[data-mentor-mode]");
const decisionsEl = qs("[data-decisions-list]");
const artifactsEl = qs("[data-artifacts-list]");
const decisionsCountEl = qs("[data-decisions-count]");
const artifactsCountEl = qs("[data-artifacts-count]");
const exportBtn = qs("[data-export-zip]");

const state = {
  project: null,
  stages: [],
  messages: [],
  hasMoreMessages: false,
  decisions: [],
  artifacts: [],
  mode: "learn",
  activeSideTab: "decisions",
  activeMobileRegion: "chat",
};

function setupTabs() {
  // Desktop/side panel tabs (Decisions vs Artifacts)
  document.querySelectorAll("[data-side-tab]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.activeSideTab = btn.dataset.sideTab;
      document.querySelectorAll("[data-side-tab]").forEach((b) => {
        const active = b.dataset.sideTab === state.activeSideTab;
        b.classList.toggle("active", active);
        b.setAttribute("aria-selected", String(active));
      });
      if (decisionsEl) decisionsEl.hidden = state.activeSideTab !== "decisions";
      if (artifactsEl) artifactsEl.hidden = state.activeSideTab !== "artifacts";
    });
  });

  // Mobile region tabs (Stages, Chat, Decisions & Artifacts)
  document.querySelectorAll("[data-mobile-region]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.activeMobileRegion = btn.dataset.mobileRegion;
      document.querySelectorAll("[data-mobile-region]").forEach((b) => {
        b.classList.toggle("active", b.dataset.mobileRegion === state.activeMobileRegion);
      });
      document.querySelectorAll("[data-region-panel]").forEach((panel) => {
        panel.classList.toggle(
          "is-mobile-active",
          panel.dataset.regionPanel === state.activeMobileRegion
        );
      });
    });
  });
}

function renderStages() {
  if (!stageMapEl) return;
  clear(stageMapEl);

  if (!state.stages.length) {
    renderEmpty(stageMapEl, {
      title: "Stages unavailable",
      text: "Could not load the stage map right now.",
    });
    return;
  }

  for (const st of state.stages) {
    const iconChar =
      st.status === "completed"
        ? "✓"
        : st.status === "current"
        ? st.order
        : st.status === "in_review"
        ? "…"
        : "🔒";

    const condHint =
      st.status === "locked" && st.entry_conditions && st.entry_conditions.length
        ? `Requires: ${st.entry_conditions.join(", ")}`
        : st.description || "";

    const item = h(
      "div",
      {
        className: `stage-item stage-item--${st.status}`,
        tabIndex: "0",
        role: "button",
        "aria-current": st.status === "current" ? "step" : null,
        title: condHint,
        onClick: () => {
          openModal({
            title: `${st.order}. ${st.title}`,
            body: h(
              "div",
              {},
              h("div", { style: "margin-bottom:var(--space-3);" }, h("span", { className: "badge badge--primary" }, humanizeKey(st.status))),
              st.description ? h("p", { className: "text-sm" }, st.description) : null,
              st.entry_conditions?.length
                ? h("div", { style: "margin-top:var(--space-4);" },
                    h("div", { className: "text-xs font-semibold text-muted", style: "margin-bottom:4px;" }, "ENTRY CONDITIONS"),
                    h("ul", { className: "text-sm" }, st.entry_conditions.map((c) => h("li", {}, c)))
                  )
                : null,
              st.exit_conditions?.length
                ? h("div", { style: "margin-top:var(--space-4);" },
                    h("div", { className: "text-xs font-semibold text-muted", style: "margin-bottom:4px;" }, "EXIT CONDITIONS"),
                    h("ul", { className: "text-sm" }, st.exit_conditions.map((c) => h("li", {}, c)))
                  )
                : null
            ),
            actions: [{ label: "Close", className: "btn-secondary" }],
          });
        },
      },
      h("div", { className: `stage-dot stage-dot--${st.status}`, "aria-hidden": "true" }, iconChar),
      h(
        "div",
        { style: "min-width:0;flex:1;" },
        h("div", { className: "text-sm font-semibold" }, st.title),
        h("div", { className: "text-xs text-muted" }, humanizeKey(st.status))
      )
    );
    stageMapEl.appendChild(item);
  }
}

function renderMessageBubble(msg) {
  const isUser = msg.role === "user";
  const bodyEl = h("div");
  if (isUser) {
    bodyEl.textContent = msg.content_md || "";
  } else {
    renderMarkdown(bodyEl, msg.content_md || "");
  }

  const sourcesEl =
    !isUser && msg.sources && msg.sources.length > 0
      ? h(
          "div",
          { className: "flex flex-wrap gap-2", style: "margin-top:var(--space-2);padding-top:var(--space-2);border-top:1px solid var(--color-border);" },
          msg.sources.map((s) =>
            h("span", { className: "badge badge--neutral", title: s.version ? `v${s.version}` : "" }, s.title)
          )
        )
      : null;

  return h(
    "div",
    { className: `chat-bubble chat-bubble--${isUser ? "user" : "mentor"}` },
    h(
      "div",
      { className: "chat-bubble__meta" },
      h("span", {}, isUser ? "You" : `ArchAI Mentor (${humanizeKey(msg.mode || state.mode)})`),
      msg.created_at ? h("span", {}, formatDateTime(msg.created_at)) : null
    ),
    bodyEl,
    sourcesEl
  );
}

function renderMessages({ scrollToBottom = true } = {}) {
  if (!chatLogEl) return;
  clear(chatLogEl);

  if (loadEarlierBtn) loadEarlierBtn.hidden = !state.hasMoreMessages;

  if (!state.messages.length) {
    renderEmpty(chatLogEl, {
      title: "Start a conversation with your AI Tech Lead",
      text: "Ask questions, discuss trade-offs, or share your architectural thoughts for the current stage.",
    });
    return;
  }

  for (const m of state.messages) {
    chatLogEl.appendChild(renderMessageBubble(m));
  }

  if (scrollToBottom) {
    chatLogEl.scrollTop = chatLogEl.scrollHeight;
  }
}

function decisionBadge(status) {
  switch (status) {
    case "approved": return "badge--success";
    case "needs_revision": return "badge--warning";
    case "submitted": return "badge--info";
    default: return "badge--primary";
  }
}

function renderDecisions() {
  if (!decisionsEl) return;
  clear(decisionsEl);
  if (decisionsCountEl) {
    const openCount = state.decisions.filter((d) => d.status !== "approved").length;
    decisionsCountEl.textContent = String(openCount);
  }

  if (!state.decisions.length) {
    renderEmpty(decisionsEl, {
      title: "No decision cards yet",
      text: "Chat with the mentor in the current stage to unlock architectural decision cards.",
    });
    return;
  }

  for (const dec of state.decisions) {
    const isClosed = dec.status === "approved" || dec.status === "submitted";
    let selectedOpt = dec.selected_option_id || (dec.options[0] ? dec.options[0].id : "");

    const optContainer = h("div", { role: "radiogroup", "aria-label": dec.question });
    const renderOptions = () => {
      clear(optContainer);
      for (const opt of dec.options || []) {
        const active = selectedOpt === opt.id;
        const radio = h("input", {
          type: "radio",
          name: `dec_${dec.id}`,
          value: opt.id,
          checked: active,
          disabled: isClosed,
          onChange: () => {
            selectedOpt = opt.id;
            renderOptions();
          },
        });
        optContainer.appendChild(
          h(
            "label",
            { className: `decision-option ${active ? "is-selected" : ""}`, style: "display:block;" },
            h("div", { className: "flex items-center gap-2" }, radio, h("span", { className: "text-sm font-semibold" }, opt.label)),
            h(
              "div",
              { className: "pros-cons" },
              h("div", { className: "text-success" }, (opt.pros || []).map((p) => `+ ${p}`).join(" · ") || ""),
              h("div", { className: "text-danger" }, (opt.cons || []).map((c) => `- ${c}`).join(" · ") || "")
            )
          )
        );
      }
    };
    renderOptions();

    const justInput = h("textarea", {
      className: "textarea",
      style: "min-height:84px;",
      placeholder: "Justify your choice (explain trade-offs, min 40 characters)...",
      disabled: isClosed,
    });
    justInput.value = dec.justification || "";

    const counterEl = h("div", { className: "text-xs text-muted", style: "margin-top:4px;" });
    const updateCounter = () => {
      const len = justInput.value.trim().length;
      counterEl.textContent = `${len} / 40 min characters`;
      counterEl.className = `text-xs ${len >= 40 ? "text-success" : "text-muted"}`;
    };
    updateCounter();
    justInput.addEventListener("input", updateCounter);

    const submitBtn = !isClosed
      ? h(
          "button",
          {
            type: "button",
            className: "btn btn-primary btn-sm",
            onClick: async () => {
              const justification = justInput.value.trim();
              if (!selectedOpt) {
                toast("Select an option first.", { type: "warning" });
                return;
              }
              if (justification.length < 40 || justification.length > 4000) {
                toast("Justification must contain 40 to 4000 characters.", { type: "warning" });
                justInput.focus();
                return;
              }
              submitBtn.classList.add("is-loading");
              submitBtn.disabled = true;
              try {
                const res = await api.post(`/projects/${projectId}/decisions/${dec.id}/submit`, {
                  option_id: selectedOpt,
                  justification,
                });
                showXpToast(res.xp_awarded, res.new_achievements);
                if (res.decision.status === "approved") {
                  toast("Decision approved! Stage advanced.", { type: "success" });
                } else if (res.decision.status === "needs_revision") {
                  toast("Mentor requested a stronger justification.", { type: "warning" });
                }
                await refreshWorkspaceData();
              } catch (err) {
                toast(err.message || "Could not submit decision.", { type: "error" });
              } finally {
                submitBtn.classList.remove("is-loading");
                submitBtn.disabled = false;
              }
            },
          },
          "Submit Decision"
        )
      : null;

    decisionsEl.appendChild(
      h(
        "div",
        { className: "decision-card" },
        h(
          "div",
          { className: "flex items-center justify-between gap-2", style: "margin-bottom:var(--space-2);" },
          h("span", { className: "text-xs text-muted" }, humanizeKey(dec.stage_key)),
          h("span", { className: `badge ${decisionBadge(dec.status)}` }, humanizeKey(dec.status))
        ),
        h("h4", { style: "font-size:var(--font-base);margin-bottom:var(--space-3);" }, dec.question),
        dec.feedback
          ? h("div", { className: "form-alert form-alert--warning", style: "margin-bottom:var(--space-3);padding:var(--space-2) var(--space-3);" }, dec.feedback)
          : null,
        optContainer,
        h("div", { style: "margin-top:var(--space-3);" }, justInput, counterEl),
        submitBtn
          ? h("div", { className: "flex justify-end", style: "margin-top:var(--space-3);" }, submitBtn)
          : null
      )
    );
  }
}

async function openArtifactModal(artifactId) {
  try {
    const art = await api.get(`/projects/${projectId}/artifacts/${artifactId}`);
    const contentEl = h("div");
    if (art.format === "markdown") {
      renderMarkdown(contentEl, art.content || "");
    } else {
      contentEl.appendChild(h("pre", {}, h("code", {}, art.content || "")));
    }

    const actions = [{ label: "Close", className: "btn-secondary" }];
    if (art.status !== "approved" && state.project?.role === "owner") {
      actions.unshift({
        label: "Approve Artifact",
        className: "btn-primary",
        onClick: async () => {
          try {
            await api.post(`/projects/${projectId}/artifacts/${art.id}/approve`);
            toast("Artifact approved!", { type: "success" });
            await refreshWorkspaceData();
          } catch (err) {
            toast(err.message || "Could not approve artifact.", { type: "error" });
          }
        },
      });
    }

    openModal({
      title: `${art.title} (v${art.version})`,
      body: h(
        "div",
        {},
        h("div", { className: "flex items-center gap-2", style: "margin-bottom:var(--space-4);" },
          h("span", { className: "badge badge--primary" }, humanizeKey(art.type)),
          h("span", { className: `badge ${art.status === "approved" ? "badge--success" : "badge--warning"}` }, humanizeKey(art.status))
        ),
        contentEl
      ),
      actions,
      wide: true,
    });
  } catch (err) {
    toast(err.message || "Could not load artifact.", { type: "error" });
  }
}

function renderArtifacts() {
  if (!artifactsEl) return;
  clear(artifactsEl);
  if (artifactsCountEl) artifactsCountEl.textContent = String(state.artifacts.length);

  if (!state.artifacts.length) {
    renderEmpty(artifactsEl, {
      title: "No artifacts generated yet",
      text: "Complete stages and approve decisions to generate requirements, architecture diagrams, and schemas.",
    });
    return;
  }

  for (const art of state.artifacts) {
    artifactsEl.appendChild(
      h(
        "div",
        { className: "decision-card flex items-center justify-between gap-3" },
        h(
          "div",
          { style: "min-width:0;flex:1;" },
          h("div", { className: "text-sm font-semibold truncate" }, art.title),
          h("div", { className: "text-xs text-muted" }, `${humanizeKey(art.format)} · v${art.version} · ${humanizeKey(art.status)}`)
        ),
        h(
          "button",
          {
            type: "button",
            className: "btn btn-secondary btn-sm",
            onClick: () => openArtifactModal(art.id),
          },
          "View"
        )
      )
    );
  }
}

async function refreshWorkspaceData() {
  const [ws, decRes, artRes] = await Promise.all([
    api.get(`/projects/${projectId}/workspace`),
    api.get(`/projects/${projectId}/decisions`),
    api.get(`/projects/${projectId}/artifacts`),
  ]);
  state.project = ws.project;
  state.stages = ws.stages || [];
  state.mode = ws.mode || "learn";
  state.decisions = decRes.decisions || [];
  state.artifacts = artRes.artifacts || [];

  if (titleEl && state.project) titleEl.textContent = state.project.title;
  if (modeSelect) modeSelect.value = state.mode;
  if (degradedEl) {
    const deg = ws.degraded || [];
    if (deg.length > 0) {
      degradedEl.hidden = false;
      degradedEl.textContent = `Some sections are temporarily degraded: ${deg.join(", ")}.`;
    } else {
      degradedEl.hidden = true;
    }
  }

  renderStages();
  renderDecisions();
  renderArtifacts();
}

if (modeSelect) {
  modeSelect.addEventListener("change", async () => {
    try {
      const res = await api.post(`/projects/${projectId}/mentor/mode`, { mode: modeSelect.value });
      state.mode = res.mode;
      toast(`Mentor mode switched to ${humanizeKey(res.mode)}`, { type: "info" });
    } catch (err) {
      toast(err.message || "Could not change mode.", { type: "error" });
    }
  });
}

if (chatForm && chatInput) {
  chatForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const text = chatInput.value.trim();
    if (!text) return;

    const sendBtn = qs("[data-chat-send]", chatForm);
    sendBtn.classList.add("is-loading");
    sendBtn.disabled = true;
    chatInput.value = "";

    const optimisticMsg = {
      id: `tmp-${Date.now()}`,
      role: "user",
      content_md: text,
      mode: state.mode,
      created_at: new Date().toISOString(),
    };
    state.messages.push(optimisticMsg);
    renderMessages({ scrollToBottom: true });

    try {
      const res = await api.post(`/projects/${projectId}/mentor/messages`, {
        text,
        mode: state.mode,
      });
      state.messages = state.messages.filter((m) => m.id !== optimisticMsg.id);
      if (res.user_message) state.messages.push(res.user_message);
      if (res.reply) state.messages.push(res.reply);
      renderMessages({ scrollToBottom: true });
      showXpToast(res.xp_awarded, res.new_achievements);

      if (res.stage_map_changed || res.decision) {
        await refreshWorkspaceData();
        if (res.decision) {
          toast("New decision card unlocked! Check the Decisions panel.", { type: "info" });
        }
      }
    } catch (err) {
      state.messages = state.messages.filter((m) => m.id !== optimisticMsg.id);
      renderMessages({ scrollToBottom: true });
      toast(err.message || "Mentor could not respond right now.", { type: "error" });
    } finally {
      sendBtn.classList.remove("is-loading");
      sendBtn.disabled = false;
      chatInput.focus();
    }
  });

  chatInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      chatForm.requestSubmit();
    }
  });
}

if (loadEarlierBtn) {
  loadEarlierBtn.addEventListener("click", async () => {
    const oldest = state.messages[0];
    if (!oldest) return;
    loadEarlierBtn.disabled = true;
    try {
      const res = await api.get(`/projects/${projectId}/mentor/messages`, {
        before: oldest.id,
        limit: 30,
      });
      state.messages = [...(res.messages || []), ...state.messages];
      state.hasMoreMessages = Boolean(res.has_more);
      renderMessages({ scrollToBottom: false });
    } catch (err) {
      toast(err.message || "Could not load earlier messages.", { type: "error" });
    } finally {
      loadEarlierBtn.disabled = false;
    }
  });
}

if (exportBtn) {
  exportBtn.addEventListener("click", async () => {
    exportBtn.classList.add("is-loading");
    exportBtn.disabled = true;
    try {
      let exp = await api.post(`/projects/${projectId}/exports`, { kind: "zip" });
      let tries = 0;
      while (exp.status === "pending" && tries < 6) {
        await new Promise((r) => setTimeout(r, 1000));
        exp = await api.get(`/projects/${projectId}/exports/${exp.id}`);
        tries += 1;
      }
      if (exp.status === "ready" && exp.download_url) {
        toast("Export ready!", { type: "success" });
        openModal({
          title: "Project Export Ready",
          body: h("p", { className: "text-sm text-secondary" }, "Your architecture package has been prepared for download."),
          actions: [
            { label: "Close", className: "btn-secondary" },
            {
              label: "Download ZIP",
              className: "btn-primary",
              onClick: () => window.open(exp.download_url, "_blank", "noopener"),
            },
          ],
        });
      } else {
        toast("Export queued.", { type: "info" });
      }
    } catch (err) {
      toast(err.message || "Could not start export.", { type: "error" });
    } finally {
      exportBtn.classList.remove("is-loading");
      exportBtn.disabled = false;
    }
  });
}

async function init() {
  if (!projectId) return;
  setupTabs();
  if (stageMapEl) showSkeleton(stageMapEl, "lines", 6);
  if (chatLogEl) showSkeleton(chatLogEl, "lines", 5);
  try {
    await refreshWorkspaceData();
    const msgRes = await api.get(`/projects/${projectId}/mentor/messages`, { limit: 30 });
    state.messages = msgRes.messages || [];
    state.hasMoreMessages = Boolean(msgRes.has_more);
    renderMessages({ scrollToBottom: true });
  } catch (err) {
    if (chatLogEl) renderErrorBanner(chatLogEl, err, init);
  }
}

init();
