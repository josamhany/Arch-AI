/* =====================================================================
   instructorReport.js — Instructor project report with SVG charts & justifications
   ===================================================================== */

import { api } from "../core/api.js";
import { clear, getBootstrap, h, qs } from "../core/dom.js";
import { formatDateTime, humanizeKey } from "../core/format.js";
import { renderContributionChart, renderProgressRing, renderSkillBarChart } from "../components/charts.js";
import { renderErrorBanner } from "../components/errors.js";
import { showSkeleton } from "../components/skeleton.js";

const bootstrap = getBootstrap();
const projectId = bootstrap.projectId;
const root = qs("[data-instructor-report]");

function renderReport(data) {
  clear(root);

  if (data.degraded && data.degraded.length > 0) {
    root.appendChild(
      h("div", { className: "form-alert form-alert--warning" }, `Some report sections could not be loaded: ${data.degraded.join(", ")}.`)
    );
  }

  // Header summary
  root.appendChild(
    h(
      "div",
      { className: "card", style: "margin-bottom:var(--space-6);" },
      h("div", { className: "flex items-center justify-between flex-wrap gap-3" },
        h("div", {},
          h("span", { className: "badge badge--primary" }, humanizeKey(data.project?.status)),
          h("h2", { style: "margin-top:var(--space-2);" }, data.project?.title || "Project Report"),
          h("p", { className: "text-sm text-secondary", style: "margin-top:4px;margin-bottom:0;" },
            `Learner: ${data.learner?.full_name || "—"} · Level: ${humanizeKey(data.learner?.level)}`
          )
        ),
        h("a", { className: "btn btn-secondary btn-sm", href: "/instructor/" }, "← Back to Learners")
      )
    )
  );

  // Charts row: Progress Ring + AI Contribution + Competency
  const ringEl = h("div", { className: "flex items-center justify-center" });
  if (data.progress) {
    renderProgressRing(ringEl, data.progress.percent_complete, "Completed");
  } else {
    ringEl.appendChild(h("p", { className: "text-sm text-muted" }, "Progress unavailable."));
  }

  const contribEl = h("div");
  if (data.ai_contribution) {
    renderContributionChart(contribEl, data.ai_contribution);
  } else {
    contribEl.appendChild(h("p", { className: "text-sm text-muted" }, "AI contribution metrics unavailable."));
  }

  const compEl = h("div");
  if (data.competency) {
    renderSkillBarChart(compEl, data.competency);
  } else {
    compEl.appendChild(h("p", { className: "text-sm text-muted" }, "Competency data unavailable."));
  }

  root.appendChild(
    h(
      "div",
      { className: "grid grid-2", style: "margin-bottom:var(--space-6);" },
      h("div", { className: "card flex flex-col items-center justify-center" },
        h("h3", { className: "card__title", style: "margin-bottom:var(--space-4);align-self:flex-start;" }, "Overall Progress"),
        ringEl
      ),
      h("div", { className: "card" },
        h("h3", { className: "card__title", style: "margin-bottom:var(--space-4);" }, "AI vs Learner Contribution"),
        contribEl
      )
    )
  );

  root.appendChild(
    h(
      "div",
      { className: "card", style: "margin-bottom:var(--space-6);" },
      h("h3", { className: "card__title", style: "margin-bottom:var(--space-4);" }, "Competency Breakdown"),
      compEl
    )
  );

  // Decisions & justifications
  const decCard = h("div", { className: "card" },
    h("h3", { className: "card__title", style: "margin-bottom:var(--space-4);" }, "Recorded Decisions & Justifications")
  );
  const decisions = data.decisions || [];
  if (!data.decisions) {
    decCard.appendChild(h("p", { className: "text-sm text-muted" }, "Decisions unavailable."));
  } else if (decisions.length === 0) {
    decCard.appendChild(h("p", { className: "text-sm text-muted" }, "No decisions recorded yet."));
  } else {
    for (const d of decisions) {
      decCard.appendChild(
        h(
          "div",
          { className: "decision-card" },
          h("div", { className: "flex items-center justify-between gap-2", style: "margin-bottom:var(--space-2);" },
            h("span", { className: "text-xs text-muted" }, `${humanizeKey(d.stage_key)} · Attempts: ${d.attempts}`),
            h("span", { className: `badge ${d.status === "approved" ? "badge--success" : "badge--warning"}` }, humanizeKey(d.status))
          ),
          h("h4", { style: "font-size:var(--font-base);margin-bottom:var(--space-2);" }, d.question),
          h("p", { className: "text-sm text-secondary", style: "margin-bottom:var(--space-2);" },
            h("strong", {}, "Justification: "),
            d.justification || "—"
          ),
          d.feedback
            ? h("p", { className: "text-xs text-info", style: "margin-bottom:0;" },
                h("strong", {}, "Mentor Feedback: "),
                d.feedback
              )
            : null,
          d.decided_at ? h("div", { className: "text-xs text-muted", style: "margin-top:4px;" }, `Decided ${formatDateTime(d.decided_at)}`) : null
        )
      );
    }
  }
  root.appendChild(decCard);
}

async function init() {
  if (!root || !projectId) return;
  showSkeleton(root, "cards", 4);
  try {
    const data = await api.get(`/instructor/projects/${projectId}/report`);
    renderReport(data);
  } catch (err) {
    renderErrorBanner(root, err, init);
  }
}

init();
