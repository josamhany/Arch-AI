/* =====================================================================
   charts.js — Accessible SVG charts (Progress Ring, Bar Chart, Donut)
   ===================================================================== */

import { clear, h } from "../core/dom.js";
import { humanizeKey } from "../core/format.js";

function svgEl(tag, attrs = {}) {
  const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) {
    el.setAttribute(k, String(v));
  }
  return el;
}

/**
 * Render an SVG circular progress ring.
 */
export function renderProgressRing(container, pct, label = "Complete") {
  clear(container);
  const clamped = Math.max(0, Math.min(100, Math.round(Number(pct) || 0)));
  const size = 132;
  const stroke = 10;
  const radius = (size - stroke) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (clamped / 100) * circumference;

  const svg = svgEl("svg", {
    width: size,
    height: size,
    viewBox: `0 0 ${size} ${size}`,
    role: "img",
    "aria-label": `${clamped}% ${label}`,
  });

  const defs = svgEl("defs");
  const grad = svgEl("linearGradient", { id: "archai-ring-grad", x1: "0%", y1: "0%", x2: "100%", y2: "100%" });
  grad.appendChild(svgEl("stop", { offset: "0%", "stop-color": "#6366f1" }));
  grad.appendChild(svgEl("stop", { offset: "100%", "stop-color": "#22c55e" }));
  defs.appendChild(grad);
  svg.appendChild(defs);

  svg.appendChild(
    svgEl("circle", {
      cx: size / 2,
      cy: size / 2,
      r: radius,
      fill: "none",
      stroke: "var(--color-border)",
      "stroke-width": stroke,
    })
  );

  svg.appendChild(
    svgEl("circle", {
      cx: size / 2,
      cy: size / 2,
      r: radius,
      fill: "none",
      stroke: "url(#archai-ring-grad)",
      "stroke-width": stroke,
      "stroke-linecap": "round",
      "stroke-dasharray": circumference,
      "stroke-dashoffset": offset,
      transform: `rotate(-90 ${size / 2} ${size / 2})`,
    })
  );

  const valText = svgEl("text", {
    x: "50%",
    y: "48%",
    "text-anchor": "middle",
    "dominant-baseline": "central",
    fill: "var(--color-text)",
    "font-size": "24",
    "font-weight": "700",
  });
  valText.textContent = `${clamped}%`;
  svg.appendChild(valText);

  const subText = svgEl("text", {
    x: "50%",
    y: "66%",
    "text-anchor": "middle",
    fill: "var(--color-text-muted)",
    "font-size": "11",
  });
  subText.textContent = label;
  svg.appendChild(subText);

  container.appendChild(svg);
}

/**
 * Render an SVG horizontal bar chart for skill / competency scores (0..100).
 */
export function renderSkillBarChart(container, scoresMapOrList) {
  clear(container);
  let items = [];
  if (Array.isArray(scoresMapOrList)) {
    items = scoresMapOrList.map((row) => ({
      label: humanizeKey(row.area),
      score: Math.max(0, Math.min(100, Number(row.score) || 0)),
      meta: row.evidence_count != null ? `${row.evidence_count} ev.` : "",
    }));
  } else if (scoresMapOrList && typeof scoresMapOrList === "object") {
    items = Object.entries(scoresMapOrList).map(([k, v]) => ({
      label: humanizeKey(k),
      score: Math.max(0, Math.min(100, Number(v) || 0)),
      meta: "",
    }));
  }

  if (items.length === 0) {
    container.appendChild(h("p", { className: "text-sm text-muted" }, "No skill scores available yet."));
    return;
  }

  const rowH = 38;
  const width = 460;
  const labelW = 115;
  const barW = 270;
  const height = items.length * rowH + 8;

  const svg = svgEl("svg", {
    viewBox: `0 0 ${width} ${height}`,
    width: "100%",
    role: "img",
    "aria-label": "Competency scores chart",
  });

  items.forEach((item, idx) => {
    const y = idx * rowH + 10;
    const lbl = svgEl("text", {
      x: 0,
      y: y + 14,
      fill: "var(--color-text-secondary)",
      "font-size": "12",
      "font-weight": "500",
    });
    lbl.textContent = item.label;
    svg.appendChild(lbl);

    svg.appendChild(
      svgEl("rect", {
        x: labelW,
        y: y + 4,
        width: barW,
        height: 12,
        rx: 6,
        fill: "var(--color-bg-raised)",
        stroke: "var(--color-border)",
      })
    );

    const fillColor =
      item.score >= 70
        ? "var(--color-success)"
        : item.score >= 40
        ? "var(--color-primary)"
        : "var(--color-warning)";

    svg.appendChild(
      svgEl("rect", {
        x: labelW,
        y: y + 4,
        width: Math.max(4, (item.score / 100) * barW),
        height: 12,
        rx: 6,
        fill: fillColor,
      })
    );

    const val = svgEl("text", {
      x: labelW + barW + 10,
      y: y + 14,
      fill: "var(--color-text)",
      "font-size": "12",
      "font-weight": "600",
    });
    val.textContent = `${item.score}%${item.meta ? ` · ${item.meta}` : ""}`;
    svg.appendChild(val);
  });

  container.appendChild(svg);
}

/**
 * Render an SVG donut chart comparing AI vs Learner messages.
 */
export function renderContributionChart(container, contrib) {
  clear(container);
  if (!contrib) return;
  const aiShare = Math.max(0, Math.min(100, Number(contrib.ai_share_pct) || 0));
  const learnerShare = 100 - aiShare;

  const size = 128;
  const stroke = 14;
  const radius = (size - stroke) / 2;
  const circ = 2 * Math.PI * radius;
  const aiLen = (aiShare / 100) * circ;

  const svg = svgEl("svg", {
    width: size,
    height: size,
    viewBox: `0 0 ${size} ${size}`,
    role: "img",
    "aria-label": `AI ${aiShare}%, Learner ${learnerShare}%`,
  });

  svg.appendChild(
    svgEl("circle", {
      cx: size / 2,
      cy: size / 2,
      r: radius,
      fill: "none",
      stroke: "var(--color-secondary)",
      "stroke-width": stroke,
    })
  );

  svg.appendChild(
    svgEl("circle", {
      cx: size / 2,
      cy: size / 2,
      r: radius,
      fill: "none",
      stroke: "var(--color-primary)",
      "stroke-width": stroke,
      "stroke-dasharray": `${aiLen} ${circ}`,
      transform: `rotate(-90 ${size / 2} ${size / 2})`,
    })
  );

  const txt = svgEl("text", {
    x: "50%",
    y: "50%",
    "text-anchor": "middle",
    "dominant-baseline": "central",
    fill: "var(--color-text)",
    "font-size": "18",
    "font-weight": "700",
  });
  txt.textContent = `${aiShare}% AI`;
  svg.appendChild(txt);

  container.appendChild(
    h(
      "div",
      { className: "flex items-center gap-4 flex-wrap" },
      svg,
      h(
        "div",
        { className: "flex flex-col gap-2 text-sm" },
        h("div", {}, h("span", { className: "badge badge--primary" }, `AI Messages: ${contrib.ai_messages}`)),
        h("div", {}, h("span", { className: "badge badge--success" }, `Learner Messages: ${contrib.learner_messages}`)),
        h("div", { className: "text-xs text-muted" }, `Total agent runs: ${contrib.total_runs}`)
      )
    )
  );
}
