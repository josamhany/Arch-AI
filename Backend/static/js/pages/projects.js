/* =====================================================================
   projects.js — Learner projects list with search, filter, and archive
   ===================================================================== */

import { api } from "../core/api.js";
import { clear, h, qs } from "../core/dom.js";
import { formatDate, formatPct, humanizeKey, truncate } from "../core/format.js";
import { confirmDialog } from "../core/modal.js";
import { toast } from "../core/toast.js";
import { renderEmpty } from "../components/emptyState.js";
import { renderErrorBanner } from "../components/errors.js";
import { showSkeleton } from "../components/skeleton.js";

const listEl = qs("[data-projects-list]");
const searchInput = qs("[data-project-search]");
const statusSelect = qs("[data-project-status]");

function statusBadgeClass(status) {
  switch (status) {
    case "active": return "badge--primary";
    case "completed": return "badge--success";
    case "discovery": return "badge--warning";
    case "archived": return "badge--neutral";
    default: return "badge--info";
  }
}

function renderProjects(items) {
  if (!listEl) return;
  clear(listEl);

  if (!items || items.length === 0) {
    renderEmpty(listEl, {
      title: "No projects found",
      text: "Start a new AI product project and work through discovery, architecture, and delivery with your AI tech lead.",
      actionLabel: "Create New Project",
      actionHref: "/projects/new/",
    });
    return;
  }

  const grid = h("div", { className: "grid grid-auto" });
  for (const p of items) {
    const isWorkspaceReady = p.status === "active" || p.status === "completed";
    const primaryHref = isWorkspaceReady
      ? `/projects/${p.id}/workspace/`
      : `/projects/${p.id}/discovery/`;
    const primaryLabel = isWorkspaceReady ? "Open Workspace" : "Resume Discovery";

    const archiveBtn =
      p.role === "owner" && p.status !== "archived"
        ? h(
            "button",
            {
              type: "button",
              className: "btn btn-ghost btn-sm text-danger",
              onClick: async () => {
                const ok = await confirmDialog({
                  title: "Archive project",
                  message: `Are you sure you want to archive "${p.title}"?`,
                  confirmLabel: "Archive",
                  danger: true,
                });
                if (!ok) return;
                try {
                  await api.del(`/projects/${p.id}`);
                  toast("Project archived.", { type: "info" });
                  loadProjects();
                } catch (err) {
                  toast(err.message || "Could not archive project.", { type: "error" });
                }
              },
            },
            "Archive"
          )
        : null;

    const pct = p.cached_progress_pct || 0;

    grid.appendChild(
      h(
        "article",
        { className: "card card--interactive flex flex-col justify-between" },
        h(
          "div",
          {},
          h(
            "div",
            { className: "flex items-center justify-between gap-2", style: "margin-bottom:var(--space-3);" },
            h("span", { className: `badge ${statusBadgeClass(p.status)}` }, humanizeKey(p.status)),
            h("span", { className: "text-xs text-muted" }, `Updated ${formatDate(p.updated_at)}`)
          ),
          h("h3", { className: "card__title", style: "margin-bottom:var(--space-2);" }, p.title),
          h(
            "p",
            { className: "text-sm text-secondary", style: "margin-bottom:var(--space-5);min-height:42px;" },
            truncate(p.idea_text || "No idea summary added yet.", 110)
          ),
          h(
            "div",
            { style: "margin-bottom:var(--space-5);" },
            h(
              "div",
              { className: "flex justify-between text-xs text-secondary", style: "margin-bottom:var(--space-1);" },
              h("span", {}, p.cached_stage_key ? `Stage: ${humanizeKey(p.cached_stage_key)}` : "Discovery"),
              h("span", { className: "font-semibold" }, formatPct(pct))
            ),
            h(
              "div",
              { className: "progress-track" },
              h("div", { className: "progress-fill", style: `width:${pct}%` })
            )
          )
        ),
        h(
          "div",
          { className: "flex items-center justify-between gap-2 flex-wrap", style: "padding-top:var(--space-3);border-top:1px solid var(--color-border-subtle);" },
          h(
            "div",
            { className: "flex items-center gap-2" },
            h("a", { className: "btn btn-primary btn-sm", href: primaryHref }, primaryLabel),
            h("a", { className: "btn btn-secondary btn-sm", href: `/projects/${p.id}/dashboard/` }, "Progress")
          ),
          archiveBtn
        )
      )
    );
  }
  listEl.appendChild(grid);
}

let searchTimer = null;
async function loadProjects() {
  if (!listEl) return;
  showSkeleton(listEl, "cards", 3);
  try {
    const data = await api.get("/projects", {
      search: searchInput ? searchInput.value.trim() : "",
      status: statusSelect ? statusSelect.value : "",
    });
    renderProjects(data.results || []);
  } catch (err) {
    renderErrorBanner(listEl, err, loadProjects);
  }
}

if (searchInput) {
  searchInput.addEventListener("input", () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(loadProjects, 250);
  });
}
if (statusSelect) {
  statusSelect.addEventListener("change", loadProjects);
}

loadProjects();
