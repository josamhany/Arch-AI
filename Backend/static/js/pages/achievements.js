/* =====================================================================
   achievements.js — XP summary, recent XP ledger, and earned/locked badges
   ===================================================================== */

import { api } from "../core/api.js";
import { clear, h, qs } from "../core/dom.js";
import { formatDateTime, humanizeKey } from "../core/format.js";
import { renderErrorBanner } from "../components/errors.js";
import { showSkeleton } from "../components/skeleton.js";

const root = qs("[data-achievements-root]");

function render(xp, ach) {
  clear(root);

  const into = xp.xp_into_level || 0;
  const forNext = xp.xp_for_next || 100;
  const pct = Math.min(100, Math.round((into / Math.max(1, forNext)) * 100));

  root.appendChild(
    h(
      "div",
      { className: "card", style: "margin-bottom:var(--space-6);" },
      h("div", { className: "flex items-center justify-between flex-wrap gap-3", style: "margin-bottom:var(--space-3);" },
        h("div", {},
          h("div", { className: "stat-card__label" }, "Your Progression"),
          h("h2", { style: "margin-top:4px;" }, `Level ${xp.level} · ${xp.total_xp} XP`)
        ),
        h("span", { className: "badge badge--success" }, `${ach.total_earned} / ${(ach.earned?.length || 0) + (ach.locked?.length || 0)} Badges Earned`)
      ),
      h("div", { className: "progress-track", style: "margin-bottom:var(--space-2);" },
        h("div", { className: "progress-fill", style: `width:${pct}%` })
      ),
      h("div", { className: "text-xs text-muted" }, `${into} / ${forNext} XP towards Level ${xp.level + 1}`)
    )
  );

  const allBadges = [...(ach.earned || []), ...(ach.locked || [])];
  root.appendChild(h("h3", { style: "margin-bottom:var(--space-4);" }, "Badges Catalog"));
  const grid = h("div", { className: "badge-grid", style: "margin-bottom:var(--space-7);" });
  for (const b of allBadges) {
    grid.appendChild(
      h(
        "div",
        { className: `achievement-card ${b.earned ? "achievement-card--earned" : "achievement-card--locked"}` },
        h("div", { className: "achievement-card__icon", "aria-hidden": "true" }, b.earned ? "★" : "🔒"),
        h("div", { className: "font-semibold text-sm", style: "margin-bottom:4px;" }, b.name),
        h("p", { className: "text-xs text-secondary", style: "margin-bottom:var(--space-3);" }, b.description),
        h("span", { className: `badge ${b.earned ? "badge--success" : "badge--neutral"}` },
          b.earned ? `Earned · +${b.xp_reward} XP` : `Locked · +${b.xp_reward} XP`
        )
      )
    );
  }
  root.appendChild(grid);

  const events = xp.recent_events || [];
  root.appendChild(h("h3", { style: "margin-bottom:var(--space-4);" }, "Recent XP History"));
  if (events.length === 0) {
    root.appendChild(h("p", { className: "text-sm text-muted" }, "No XP events recorded yet."));
  } else {
    root.appendChild(
      h(
        "div",
        { className: "table-wrap" },
        h(
          "table",
          {},
          h("thead", {}, h("tr", {}, h("th", {}, "Action"), h("th", {}, "XP"), h("th", {}, "Date"))),
          h(
            "tbody",
            {},
            events.map((ev) =>
              h(
                "tr",
                {},
                h("td", { className: "text-sm font-medium" }, humanizeKey(ev.reason)),
                h("td", {}, h("span", { className: "badge badge--primary" }, `+${ev.amount} XP`)),
                h("td", { className: "text-xs text-muted" }, formatDateTime(ev.created_at))
              )
            )
          )
        )
      )
    );
  }
}

async function init() {
  if (!root) return;
  showSkeleton(root, "cards", 4);
  try {
    const [xp, ach] = await Promise.all([
      api.get("/me/xp"),
      api.get("/me/achievements"),
    ]);
    render(xp, ach);
  } catch (err) {
    renderErrorBanner(root, err, init);
  }
}

init();
