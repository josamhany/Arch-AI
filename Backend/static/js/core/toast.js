/* =====================================================================
   toast.js — Accessible toast notifications and XP/badge announcements
   ===================================================================== */

import { h, qs } from "./dom.js";

export function toast(message, { type = "info", title = "", timeout = 4200 } = {}) {
  const container = qs("[data-toast-container]");
  if (!container) return;

  const item = h(
    "div",
    { className: `toast-item toast-item--${type}`, role: "status" },
    h(
      "div",
      { style: "flex:1;min-width:0;" },
      title ? h("div", { className: "toast-item__title" }, title) : null,
      h("div", { className: "toast-item__msg" }, message)
    ),
    h(
      "button",
      {
        type: "button",
        className: "btn btn-ghost btn-sm",
        "aria-label": "Dismiss notification",
        style: "padding:2px 6px;min-height:auto;",
        onClick: () => item.remove(),
      },
      "×"
    )
  );

  container.appendChild(item);
  if (timeout > 0) {
    setTimeout(() => {
      if (item.parentNode) item.remove();
    }, timeout);
  }
}

export function showXpToast(xpAwarded = 0, newAchievements = []) {
  if (xpAwarded > 0) {
    toast(`You earned +${xpAwarded} XP!`, {
      type: "xp",
      title: "Experience Gained",
      timeout: 5000,
    });
  }
  if (Array.isArray(newAchievements)) {
    for (const code of newAchievements) {
      const label = String(code)
        .replace(/_/g, " ")
        .replace(/\b\w/g, (c) => c.toUpperCase());
      toast(`Unlocked badge: ${label}`, {
        type: "success",
        title: "Badge Earned!",
        timeout: 6000,
      });
    }
  }
}
