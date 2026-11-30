/* =====================================================================
   emptyState.js — Consistent empty state component
   ===================================================================== */

import { clear, h, svgIcon } from "../core/dom.js";

export function renderEmpty(
  el,
  {
    title = "Nothing here yet",
    text = "",
    actionLabel = "",
    actionHref = "",
    onAction = null,
    iconPath = "M12 5v14M5 12h14",
  }
) {
  if (!el) return;
  clear(el);

  let actionEl = null;
  if (actionLabel && actionHref) {
    actionEl = h("a", { className: "btn btn-primary", href: actionHref }, actionLabel);
  } else if (actionLabel && onAction) {
    actionEl = h(
      "button",
      { type: "button", className: "btn btn-primary", onClick: onAction },
      actionLabel
    );
  }

  el.appendChild(
    h(
      "div",
      { className: "empty-state" },
      h("div", { className: "empty-state__icon" }, svgIcon(iconPath, 24)),
      h("h3", { className: "empty-state__title" }, title),
      text ? h("p", { className: "empty-state__text" }, text) : null,
      actionEl
    )
  );
}
