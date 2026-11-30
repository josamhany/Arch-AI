/* =====================================================================
   instructorLearners.js — Assigned learners table & project drill-down
   ===================================================================== */

import { api } from "../core/api.js";
import { clear, h, qs } from "../core/dom.js";
import { formatDate, formatPct, humanizeKey } from "../core/format.js";
import { openModal } from "../core/modal.js";
import { toast } from "../core/toast.js";
import { renderEmpty } from "../components/emptyState.js";
import { renderErrorBanner } from "../components/errors.js";
import { showSkeleton } from "../components/skeleton.js";

const root = qs("[data-instructor-learners]");
const searchInput = qs("[data-learner-search]");
const orderingSelect = qs("[data-learner-ordering]");

async function openLearnerProjects(learner) {
  try {
    const res = await api.get(`/instructor/learners/${learner.id}/projects`);
    const projects = res.projects || [];
    const body =
      projects.length === 0
        ? h("p", { className: "text-sm text-muted" }, "This learner has not created any projects yet.")
        : h(
            "div",
            { className: "flex flex-col gap-3" },
            projects.map((p) =>
              h(
                "div",
                { className: "file-item", style: "margin-top:0;" },
                h(
                  "div",
                  { className: "file-item__meta" },
                  h("div", { className: "font-semibold text-sm" }, p.title),
                  h("div", { className: "text-xs text-muted" }, `${humanizeKey(p.status)} · ${formatPct(p.cached_progress_pct)} · Updated ${formatDate(p.updated_at)}`)
                ),
                h("a", { className: "btn btn-primary btn-sm", href: `/instructor/projects/${p.id}/` }, "View Report →")
              )
            )
          );

    openModal({
      title: `${learner.full_name || learner.email} — Projects`,
      body,
      actions: [{ label: "Close", className: "btn-secondary" }],
    });
  } catch (err) {
    toast(err.message || "Could not load learner projects.", { type: "error" });
  }
}

function renderLearners(rows) {
  clear(root);
  if (!rows || rows.length === 0) {
    renderEmpty(root, {
      title: "No assigned learners",
      text: "Once an administrator assigns learners to you, their progress and project reports will appear here.",
    });
    return;
  }

  root.appendChild(
    h(
      "div",
      { className: "table-wrap" },
      h(
        "table",
        {},
        h(
          "thead",
          {},
          h("tr", {},
            h("th", {}, "Learner"),
            h("th", {}, "Level"),
            h("th", {}, "Projects"),
            h("th", {}, "Avg Progress"),
            h("th", {}, "XP"),
            h("th", {}, "Last Activity"),
            h("th", {}, "")
          )
        ),
        h(
          "tbody",
          {},
          rows.map((row) =>
            h(
              "tr",
              {},
              h("td", {},
                h("div", { className: "font-semibold text-sm" }, row.learner.full_name || row.learner.email),
                h("div", { className: "text-xs text-muted" }, row.learner.email)
              ),
              h("td", {}, h("span", { className: "badge badge--primary" }, humanizeKey(row.level))),
              h("td", { className: "text-sm" }, String(row.project_count)),
              h("td", { className: "text-sm font-semibold" }, formatPct(row.avg_progress_pct)),
              h("td", { className: "text-sm" }, `${row.total_xp} XP`),
              h("td", { className: "text-xs text-muted" }, formatDate(row.last_activity)),
              h("td", { style: "text-align:right;" },
                h(
                  "button",
                  {
                    type: "button",
                    className: "btn btn-secondary btn-sm",
                    onClick: () => openLearnerProjects(row.learner),
                  },
                  "Projects"
                )
              )
            )
          )
        )
      )
    )
  );
}

let timer = null;
async function loadLearners() {
  if (!root) return;
  showSkeleton(root, "lines", 6);
  try {
    const res = await api.get("/instructor/learners", {
      search: searchInput ? searchInput.value.trim() : "",
      ordering: orderingSelect ? orderingSelect.value : "learner.full_name",
    });
    renderLearners(res.results || []);
  } catch (err) {
    renderErrorBanner(root, err, loadLearners);
  }
}

if (searchInput) {
  searchInput.addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(loadLearners, 250);
  });
}
if (orderingSelect) {
  orderingSelect.addEventListener("change", loadLearners);
}

loadLearners();
