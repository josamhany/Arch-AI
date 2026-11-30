/* =====================================================================
   discovery.js — Proposal upload (drag & drop), mentor discovery, brief confirm
   ===================================================================== */

import { api } from "../core/api.js";
import { clear, getBootstrap, h, qs } from "../core/dom.js";
import { formatBytes, humanizeKey } from "../core/format.js";
import { showXpToast, toast } from "../core/toast.js";
import { renderErrorBanner } from "../components/errors.js";
import { showSkeleton } from "../components/skeleton.js";

const bootstrap = getBootstrap();
const projectId = bootstrap.projectId;

const ideaInput = qs("#discovery-idea");
const dropzone = qs("[data-dropzone]");
const fileInput = qs("#discovery-file-input");
const fileListEl = qs("[data-file-list]");
const uploadProgressWrap = qs("[data-upload-progress]");
const uploadProgressBar = qs("[data-upload-progress-bar]");
const startBtn = qs("[data-start-discovery]");
const discoveryOut = qs("[data-discovery-output]");
const briefRoot = qs("[data-brief-root]");

let currentFiles = [];
let currentBrief = null;
let briefConfirmed = false;

function renderFiles() {
  if (!fileListEl) return;
  clear(fileListEl);
  if (currentFiles.length === 0) {
    fileListEl.appendChild(
      h("p", { className: "text-xs text-muted", style: "margin-top:var(--space-3);" }, "No proposal files uploaded yet.")
    );
    return;
  }
  for (const f of currentFiles) {
    fileListEl.appendChild(
      h(
        "div",
        { className: "file-item" },
        h(
          "div",
          { className: "file-item__meta" },
          h("div", { className: "file-item__name truncate" }, f.original_name),
          h("div", { className: "file-item__sub" }, `${formatBytes(f.size_bytes)} · ${humanizeKey(f.extraction_status)}`)
        ),
        h(
          "div",
          { className: "flex items-center gap-2" },
          h("a", { className: "btn btn-ghost btn-sm", href: f.download_url }, "Download"),
          h(
            "button",
            {
              type: "button",
              className: "btn btn-danger btn-sm",
              onClick: async () => {
                try {
                  await api.del(`/projects/${projectId}/files/${f.id}`);
                  toast("File removed.", { type: "info" });
                  await loadFiles();
                } catch (err) {
                  toast(err.message || "Could not delete file.", { type: "error" });
                }
              },
            },
            "Remove"
          )
        )
      )
    );
  }
}

async function handleFileUpload(file) {
  if (!file) return;
  const allowed = [".pdf", ".docx", ".txt", ".md"];
  const ext = file.name.slice(file.name.lastIndexOf(".")).toLowerCase();
  if (!allowed.includes(ext)) {
    toast("Unsupported file type. Upload PDF, DOCX, TXT, or MD.", { type: "error" });
    return;
  }
  if (file.size > 10 * 1024 * 1024) {
    toast("File exceeds 10 MB limit.", { type: "error" });
    return;
  }

  const fd = new FormData();
  fd.append("file", file);

  if (uploadProgressWrap) uploadProgressWrap.hidden = false;
  if (uploadProgressBar) uploadProgressBar.style.width = "10%";

  try {
    await api.upload(`/projects/${projectId}/files`, fd, (pct) => {
      if (uploadProgressBar) uploadProgressBar.style.width = `${pct}%`;
    });
    toast(`Uploaded ${file.name}`, { type: "success" });
    await loadFiles();
  } catch (err) {
    toast(err.message || "Upload failed.", { type: "error" });
  } finally {
    if (uploadProgressWrap) uploadProgressWrap.hidden = true;
    if (fileInput) fileInput.value = "";
  }
}

if (dropzone && fileInput) {
  dropzone.addEventListener("click", () => fileInput.click());
  dropzone.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      fileInput.click();
    }
  });
  dropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropzone.classList.add("is-dragover");
  });
  dropzone.addEventListener("dragleave", () => {
    dropzone.classList.remove("is-dragover");
  });
  dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropzone.classList.remove("is-dragover");
    const files = e.dataTransfer?.files;
    if (files && files[0]) handleFileUpload(files[0]);
  });
  fileInput.addEventListener("change", () => {
    if (fileInput.files && fileInput.files[0]) handleFileUpload(fileInput.files[0]);
  });
}

function renderDiscoveryOutput(res) {
  if (!discoveryOut) return;
  clear(discoveryOut);
  if (!res) return;

  if (res.questions && res.questions.length > 0) {
    const qList = h("ul", { style: "margin-top:var(--space-2);" },
      res.questions.map((q) => h("li", { className: "text-sm" }, q))
    );
    discoveryOut.appendChild(
      h(
        "div",
        { className: "form-alert form-alert--info", style: "flex-direction:column;align-items:stretch;" },
        h("div", { className: "font-semibold" }, "Mentor Clarifying Questions"),
        qList,
        h("p", { className: "text-xs", style: "margin-top:var(--space-2);margin-bottom:0;" }, "Update your idea above with answers and click Run Discovery again to generate the Project Brief.")
      )
    );
  }
}

function renderBrief() {
  if (!briefRoot) return;
  clear(briefRoot);

  if (!currentBrief) {
    briefRoot.appendChild(
      h("p", { className: "text-sm text-muted" }, "Run discovery with your project idea (at least 20 characters) to generate your Project Brief.")
    );
    return;
  }

  const problemEl = h("textarea", { id: "brief-problem", className: "textarea", disabled: briefConfirmed }, currentBrief.problem || "");
  problemEl.value = currentBrief.problem || "";

  const usersEl = h("input", { id: "brief-users", className: "input", type: "text", disabled: briefConfirmed, value: (currentBrief.target_users || []).join(", ") });
  const scopeEl = h("textarea", { id: "brief-scope", className: "textarea", disabled: briefConfirmed }, (currentBrief.scope || []).join("\n"));
  scopeEl.value = (currentBrief.scope || []).join("\n");

  const assumptionsEl = h("textarea", { id: "brief-assumptions", className: "textarea", disabled: briefConfirmed }, (currentBrief.assumptions || []).join("\n"));
  assumptionsEl.value = (currentBrief.assumptions || []).join("\n");

  const saveBtn = h(
    "button",
    {
      type: "button",
      className: "btn btn-secondary",
      disabled: briefConfirmed,
      onClick: async () => {
        saveBtn.classList.add("is-loading");
        saveBtn.disabled = true;
        try {
          const payload = {
            problem: problemEl.value.trim(),
            target_users: usersEl.value.split(",").map((s) => s.trim()).filter(Boolean),
            scope: scopeEl.value.split("\n").map((s) => s.trim()).filter(Boolean),
            assumptions: assumptionsEl.value.split("\n").map((s) => s.trim()).filter(Boolean),
          };
          const updated = await api.patch(`/projects/${projectId}/brief`, payload);
          currentBrief = updated.brief;
          toast("Brief saved.", { type: "success" });
        } catch (err) {
          toast(err.message || "Could not save brief.", { type: "error" });
        } finally {
          saveBtn.classList.remove("is-loading");
          saveBtn.disabled = briefConfirmed;
        }
      },
    },
    "Save Edits"
  );

  const confirmBtn = h(
    "button",
    {
      type: "button",
      className: "btn btn-primary",
      disabled: briefConfirmed,
      onClick: async () => {
        confirmBtn.classList.add("is-loading");
        confirmBtn.disabled = true;
        try {
          const res = await api.post(`/projects/${projectId}/brief/confirm`);
          showXpToast(res.xp_awarded, res.new_achievements);
          window.location.assign(`/projects/${projectId}/workspace/`);
        } catch (err) {
          toast(err.message || "Could not confirm brief.", { type: "error" });
          confirmBtn.classList.remove("is-loading");
          confirmBtn.disabled = false;
        }
      },
    },
    briefConfirmed ? "Brief Confirmed" : "Confirm & Unlock Workspace →"
  );

  briefRoot.appendChild(
    h(
      "div",
      {},
      briefConfirmed
        ? h("div", { className: "form-alert form-alert--success" }, "Brief is confirmed! Your workspace is unlocked.")
        : null,
      h("div", { className: "form-group" }, h("label", { className: "form-label", for: "brief-problem" }, "Problem Statement"), problemEl),
      h("div", { className: "form-group" }, h("label", { className: "form-label", for: "brief-users" }, "Target Users (comma-separated)"), usersEl),
      h("div", { className: "form-group" }, h("label", { className: "form-label", for: "brief-scope" }, "MVP Scope (one item per line)"), scopeEl),
      h("div", { className: "form-group" }, h("label", { className: "form-label", for: "brief-assumptions" }, "Assumptions (one item per line)"), assumptionsEl),
      briefConfirmed
        ? h("a", { className: "btn btn-primary", href: `/projects/${projectId}/workspace/` }, "Open Workspace →")
        : h("div", { className: "flex justify-end flex-wrap gap-3", style: "margin-top:var(--space-5);" }, saveBtn, confirmBtn)
    )
  );
}

if (startBtn) {
  startBtn.addEventListener("click", async () => {
    const idea = (ideaInput?.value || "").trim();
    if (idea.length < 20) {
      toast("Please describe your project idea in at least 20 characters.", { type: "warning" });
      return;
    }
    startBtn.classList.add("is-loading");
    startBtn.disabled = true;
    try {
      const res = await api.post(`/projects/${projectId}/discovery/start`, {
        idea_text: idea,
        file_ids: currentFiles.map((f) => f.id),
      });
      renderDiscoveryOutput(res);
      if (res.brief) {
        currentBrief = res.brief;
        renderBrief();
        toast("Project Brief generated!", { type: "success" });
      } else {
        toast("Mentor asked clarifying questions.", { type: "info" });
      }
    } catch (err) {
      renderErrorBanner(discoveryOut, err, () => startBtn.click());
    } finally {
      startBtn.classList.remove("is-loading");
      startBtn.disabled = false;
    }
  });
}

async function loadFiles() {
  currentFiles = await api.get(`/projects/${projectId}/files`);
  renderFiles();
}

async function init() {
  if (!projectId) return;
  if (briefRoot) showSkeleton(briefRoot, "lines", 5);
  try {
    const [project, files, briefRes] = await Promise.all([
      api.get(`/projects/${projectId}`),
      api.get(`/projects/${projectId}/files`),
      api.get(`/projects/${projectId}/brief`),
    ]);
    if (ideaInput && !ideaInput.value) ideaInput.value = project.idea_text || "";
    currentFiles = files || [];
    currentBrief = briefRes.brief || null;
    briefConfirmed = Boolean(briefRes.confirmed);
    renderFiles();
    renderBrief();
  } catch (err) {
    if (briefRoot) renderErrorBanner(briefRoot, err, init);
  }
}

init();
