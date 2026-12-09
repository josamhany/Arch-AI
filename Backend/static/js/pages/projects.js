/* =====================================================================
   projects.js — Learner projects list with search, filter, and archive
   ===================================================================== */

import { api } from "../core/api.js";
import { clear, h, qs } from "../core/dom.js";
import { formatDate, formatPct, humanizeKey, truncate } from "../core/format.js";
import { confirmDialog, openModal } from "../core/modal.js";
import { toast } from "../core/toast.js";
import { renderEmpty } from "../components/emptyState.js";
import { renderErrorBanner } from "../components/errors.js";
import { showSkeleton } from "../components/skeleton.js";

const listEl = qs("[data-projects-list]");
const searchInput = qs("[data-project-search]");
const statusSelect = qs("[data-project-status]");

function openMembersDialog(project) {
  const content = h("div", {});
  openModal({
    title: `Manage members — ${project.title}`,
    body: content,
    wide: true,
  });
  loadProjectMembers(project, content);
}

async function loadProjectMembers(project, content) {
  clear(content);
  content.appendChild(h("p", { role: "status" }, "Loading project members…"));
  try {
    const members = await api.get(`/projects/${project.id}/members`);
    renderMemberPanel(project, content, members);
  } catch (err) {
    clear(content);
    content.appendChild(
      h("p", { className: "form-alert form-alert--error", role: "alert" }, err.message || "Could not load project members.")
    );
    content.appendChild(
      h("button", {
        type: "button",
        className: "btn btn-secondary",
        onClick: () => loadProjectMembers(project, content),
      }, "Try again")
    );
  }
}

function renderMemberPanel(project, content, members) {
  clear(content);
  if (members.length === 0) {
    content.appendChild(h("p", { className: "text-secondary", role: "status" }, "No project members yet."));
  } else {
    const list = h("ul", { "aria-label": "Project members", className: "flex flex-col gap-3" });
    for (const member of members) {
      const removeButton = member.role === "owner" ? null : h(
        "button",
        {
          type: "button",
          className: "btn btn-ghost btn-sm text-danger",
          "aria-label": `Remove ${member.user.full_name || member.user.email}`,
          onClick: async () => {
            const confirmed = await confirmDialog({
              title: "Remove project member",
              message: `Remove ${member.user.email} from this project?`,
              confirmLabel: "Remove",
              danger: true,
            });
            if (!confirmed) return;
            try {
              await api.del(`/projects/${project.id}/members/${member.user.id}`);
              toast("Project member removed.", { type: "info" });
              loadProjectMembers(project, content);
            } catch (err) {
              toast(err.message || "Could not remove project member.", { type: "error" });
            }
          },
        },
        "Remove"
      );
      list.appendChild(
        h(
          "li",
          { className: "flex items-center justify-between gap-3 flex-wrap" },
          h(
            "div",
            {},
            h("strong", {}, member.user.full_name || member.user.email),
            h("p", { className: "text-xs text-muted" }, `${member.user.email} · ${member.role}`)
          ),
          removeButton
        )
      );
    }
    content.appendChild(list);
  }

  const emailId = `member-email-${project.id}`;
  const roleId = `member-role-${project.id}`;
  const error = h("p", { className: "field-error", role: "alert", hidden: true });
  const submit = h("button", { type: "submit", className: "btn btn-primary" }, "Add member");
  const form = h(
    "form",
    {
      className: "form-group",
      style: "margin-top:var(--space-5);",
      onSubmit: async (event) => {
        event.preventDefault();
        error.hidden = true;
        submit.disabled = true;
        const formData = new FormData(form);
        try {
          await api.post(`/projects/${project.id}/members`, {
            email: formData.get("email"),
            role: formData.get("role"),
          });
          toast("Project member added.", { type: "success" });
          form.reset();
          loadProjectMembers(project, content);
        } catch (err) {
          error.textContent = err.message || "Could not add project member.";
          error.hidden = false;
        } finally {
          submit.disabled = false;
        }
      },
    },
    h("h3", { className: "card__subtitle" }, "Add a registered user"),
    h("label", { className: "form-label", for: emailId }, "Email address"),
    h("input", {
      className: "input",
      id: emailId,
      name: "email",
      type: "email",
      autocomplete: "email",
      required: true,
    }),
    h("label", { className: "form-label", for: roleId }, "Project role"),
    h(
      "select",
      { className: "select", id: roleId, name: "role", required: true },
      h("option", { value: "collaborator" }, "Collaborator"),
      h("option", { value: "reviewer" }, "Reviewer")
    ),
    error,
    submit
  );
  content.appendChild(form);
}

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
    const membersBtn = p.role === "owner"
      ? h(
          "button",
          {
            type: "button",
            className: "btn btn-secondary btn-sm",
            "aria-describedby": "project-members-help",
            onClick: () => openMembersDialog(p),
          },
          "Manage members"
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
            h("a", { className: "btn btn-secondary btn-sm", href: `/projects/${p.id}/dashboard/` }, "Progress"),
            membersBtn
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
