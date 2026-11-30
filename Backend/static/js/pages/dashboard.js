/* =====================================================================
   dashboard.js — Learner Dashboard (/me/) & Project Progress (/projects/<id>/dashboard/)
   ===================================================================== */

import { api } from "../core/api.js";
import { clear, getBootstrap, h, qs } from "../core/dom.js";
import { formatDate, formatPct, humanizeKey } from "../core/format.js";
import { renderProgressRing } from "../components/charts.js";
import { renderEmpty } from "../components/emptyState.js";
import { renderErrorBanner } from "../components/errors.js";
import { showSkeleton } from "../components/skeleton.js";

const bootstrap = getBootstrap();
const root = qs("[data-dashboard-root]");

function renderXpCard(xp) {
  const total = xp?.total_xp || 0;
  const level = xp?.level || 1;
  const into = xp?.xp_into_level || 0;
  const forNext = xp?.xp_for_next || 100;
  const pct = Math.min(100, Math.round((into / Math.max(1, forNext)) * 100));

  return h(
    "div",
    { className: "card" },
    h(
      "div",
      { className: "flex items-center justify-between", style: "margin-bottom:var(--space-3);" },
      h("div", {},
        h("div", { className: "stat-card__label" }, "Experience & Level"),
        h("div", { className: "stat-card__value" }, `Level ${level}`)
      ),
      h("span", { className: "badge badge--primary" }, `${total} Total XP`)
    ),
    h(
      "div",
      { className: "progress-track", style: "margin-bottom:var(--space-2);" },
      h("div", { className: "progress-fill", style: `width:${pct}%` })
    ),
    h("div", { className: "flex justify-between text-xs text-muted" },
      h("span", {}, `${into} / ${forNext} XP to Level ${level + 1}`),
      h("a", { href: "/me/achievements/" }, "View all badges →")
    )
  );
}

function renderRecentBadges(achievements) {
  const list = achievements || [];
  return h(
    "div",
    { className: "card" },
    h("div", { className: "card__header" },
      h("h3", { className: "card__title" }, "Recent Badges"),
      h("a", { className: "text-sm", href: "/me/achievements/" }, "All badges")
    ),
    list.length === 0
      ? h("p", { className: "text-sm text-muted" }, "Complete onboarding, confirm briefs, and pass decisions to earn badges.")
      : h("div", { className: "flex flex-wrap gap-2" },
          list.map((a) => h("span", { className: "badge badge--success", title: a.description }, `★ ${a.name}`))
        )
  );
}

function renderLearnerDashboard(data) {
  clear(root);

  const projects = data.projects || [];
  const activeCount = projects.filter((p) => p.status === "active").length;
  const completedCount = projects.filter((p) => p.status === "completed").length;

  root.appendChild(
    h(
      "div",
      { className: "grid grid-3", style: "margin-bottom:var(--space-6);" },
      h("div", { className: "stat-card" },
        h("div", { className: "stat-card__label" }, "Total XP"),
        h("div", { className: "stat-card__value text-primary" }, String(data.xp?.total_xp || 0)),
        h("div", { className: "stat-card__sub" }, `Level ${data.xp?.level || 1}`)
      ),
      h("div", { className: "stat-card" },
        h("div", { className: "stat-card__label" }, "Active Projects"),
        h("div", { className: "stat-card__value" }, String(activeCount)),
        h("div", { className: "stat-card__sub" }, `${projects.length} total projects`)
      ),
      h("div", { className: "stat-card" },
        h("div", { className: "stat-card__label" }, "Completed"),
        h("div", { className: "stat-card__value text-success" }, String(completedCount)),
        h("div", { className: "stat-card__sub" }, data.onboarding_completed ? "Onboarding complete" : "Onboarding pending")
      )
    )
  );

  root.appendChild(
    h(
      "div",
      { className: "grid grid-2", style: "margin-bottom:var(--space-6);" },
      renderXpCard(data.xp),
      renderRecentBadges(data.achievements_recent)
    )
  );

  const projCard = h("div", { className: "card" },
    h("div", { className: "card__header" },
      h("h3", { className: "card__title" }, "Your Projects"),
      h("a", { className: "btn btn-primary btn-sm", href: "/projects/new/" }, "+ New Project")
    )
  );

  if (projects.length === 0) {
    const emptyWrap = h("div");
    renderEmpty(emptyWrap, {
      title: "No projects yet",
      text: "Create your first AI product project to start earning XP and building architecture artifacts.",
      actionLabel: "Create Project",
      actionHref: "/projects/new/",
    });
    projCard.appendChild(emptyWrap);
  } else {
    const rows = h("div", { className: "flex flex-col gap-3" });
    for (const p of projects) {
      const pct = p.cached_progress_pct || 0;
      rows.appendChild(
        h(
          "div",
          { className: "file-item", style: "margin-top:0;" },
          h("div", { className: "file-item__meta" },
            h("div", { className: "font-semibold text-sm" }, p.title),
            h("div", { className: "text-xs text-muted" }, `${humanizeKey(p.status)} · ${p.cached_stage_key ? humanizeKey(p.cached_stage_key) : "Discovery"} · Updated ${formatDate(p.updated_at)}`)
          ),
          h("div", { className: "flex items-center gap-3" },
            h("span", { className: "badge badge--primary" }, formatPct(pct)),
            h("a", { className: "btn btn-secondary btn-sm", href: `/projects/${p.id}/dashboard/` }, "Details"),
            h("a", { className: "btn btn-primary btn-sm", href: p.status === "active" ? `/projects/${p.id}/workspace/` : `/projects/${p.id}/discovery/` }, "Open")
          )
        )
      );
    }
    projCard.appendChild(rows);
  }
  root.appendChild(projCard);
}

function renderProjectProgress(data) {
  clear(root);

  if (data.degraded && data.degraded.length > 0) {
    root.appendChild(
      h("div", { className: "form-alert form-alert--warning" }, `Some data is temporarily unavailable: ${data.degraded.join(", ")}.`)
    );
  }

  const ringWrap = h("div", { className: "flex items-center justify-center", style: "padding:var(--space-2);" });
  renderProgressRing(ringWrap, data.percent_complete, "Completed");

  const ds = data.decisions_summary || {};
  root.appendChild(
    h(
      "div",
      { className: "grid grid-3", style: "margin-bottom:var(--space-6);" },
      h("div", { className: "card flex items-center justify-center" }, ringWrap),
      h(
        "div",
        { className: "card" },
        h("div", { className: "stat-card__label", style: "margin-bottom:var(--space-3);" }, "Decisions Summary"),
        h("div", { className: "grid grid-2 gap-2 text-sm" },
          h("div", {}, h("span", { className: "badge badge--success" }, `Approved: ${ds.approved || 0}`)),
          h("div", {}, h("span", { className: "badge badge--warning" }, `Needs Rev: ${ds.needs_revision || 0}`)),
          h("div", {}, h("span", { className: "badge badge--primary" }, `Open: ${ds.open || 0}`)),
          h("div", {}, h("span", { className: "badge badge--neutral" }, `Total: ${ds.total || 0}`))
        )
      ),
      renderXpCard(data.xp)
    )
  );

  // Stages list
  const stageCard = h(
    "div",
    { className: "card", style: "margin-bottom:var(--space-6);" },
    h("div", { className: "card__header" },
      h("h3", { className: "card__title" }, "Stage Progression"),
      h("a", { className: "btn btn-primary btn-sm", href: `/projects/${data.project_id}/workspace/` }, "Open Workspace →")
    )
  );
  const stageList = h("div", { className: "grid grid-2 gap-3" });
  for (const st of data.stages || []) {
    stageList.appendChild(
      h(
        "div",
        { className: `stage-item stage-item--${st.status}`, style: "border:1px solid var(--color-border);margin:0;" },
        h("div", { className: `stage-dot stage-dot--${st.status}` }, st.status === "completed" ? "✓" : st.order),
        h("div", {},
          h("div", { className: "text-sm font-semibold" }, st.title),
          h("div", { className: "text-xs text-muted" }, humanizeKey(st.status))
        )
      )
    );
  }
  stageCard.appendChild(stageList);
  root.appendChild(stageCard);

  // Blockers
  const blockers = data.blockers || [];
  const blockerCard = h("div", { className: "card" },
    h("div", { className: "card__header" }, h("h3", { className: "card__title" }, "Current Blockers"))
  );
  if (blockers.length === 0) {
    blockerCard.appendChild(h("p", { className: "text-sm text-success" }, "No blockers! You are clear to proceed."));
  } else {
    blockerCard.appendChild(
      h("div", { className: "flex flex-col gap-2" },
        blockers.map((b) =>
          h("div", { className: "form-alert form-alert--warning", style: "margin-bottom:0;" },
            h("div", { style: "flex:1;" },
              h("strong", {}, `${humanizeKey(b.stage_key)}: `),
              b.text
            ),
            h("a", { className: "btn btn-secondary btn-sm", href: `/projects/${data.project_id}/workspace/` }, "Resolve")
          )
        )
      )
    );
  }
  root.appendChild(blockerCard);
}

async function init() {
  if (!root) return;
  showSkeleton(root, "cards", 3);
  try {
    if (bootstrap.projectId) {
      const data = await api.get(`/projects/${bootstrap.projectId}/progress`);
      renderProjectProgress(data);
    } else {
      const data = await api.get("/me/dashboard");
      renderLearnerDashboard(data);
    }
  } catch (err) {
    renderErrorBanner(root, err, init);
  }
}

init();
