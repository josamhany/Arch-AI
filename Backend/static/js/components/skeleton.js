/* =====================================================================
   skeleton.js — Loading skeleton placeholders
   ===================================================================== */

import { clear, h } from "../core/dom.js";

export function showSkeleton(el, kind = "cards", count = 3) {
  if (!el) return;
  clear(el);
  if (kind === "cards") {
    const grid = h("div", { className: "grid grid-auto" });
    for (let i = 0; i < count; i += 1) {
      grid.appendChild(h("div", { className: "skeleton skeleton-card" }));
    }
    el.appendChild(grid);
    return;
  }
  const wrap = h("div");
  for (let i = 0; i < count; i += 1) {
    wrap.appendChild(
      h("div", {
        className: `skeleton skeleton-line ${i % 2 === 1 ? "skeleton-line--short" : ""}`,
      })
    );
  }
  el.appendChild(wrap);
}

export function hideSkeleton(el) {
  if (!el) return;
  clear(el);
}
