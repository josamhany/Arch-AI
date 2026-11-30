/* =====================================================================
   shell.js — Global navigation, user dropdown, logout, XP chip, theme
   ===================================================================== */

import { api } from "./api.js";
import { getBootstrap, qs } from "./dom.js";
import { initTheme } from "./theme.js";

export async function initShell() {
  initTheme();

  const bootstrap = getBootstrap();

  // User dropdown toggle
  const avatarBtn = qs("[data-user-menu-btn]");
  const dropdown = qs("[data-user-dropdown]");
  if (avatarBtn && dropdown) {
    avatarBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      const open = dropdown.classList.toggle("open");
      avatarBtn.setAttribute("aria-expanded", String(open));
    });
    document.addEventListener("click", () => {
      dropdown.classList.remove("open");
      avatarBtn.setAttribute("aria-expanded", "false");
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        dropdown.classList.remove("open");
        avatarBtn.setAttribute("aria-expanded", "false");
      }
    });
  }

  // Logout action
  document.querySelectorAll("[data-logout]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      btn.disabled = true;
      try {
        await api.post("/auth/logout");
      } catch {
        // Proceed to login even if session already expired
      }
      window.location.assign("/login/");
    });
  });

  // Refresh XP chip if user is authenticated
  const xpChip = qs("[data-xp-chip]");
  if (bootstrap.user && xpChip) {
    try {
      const me = await api.get("/auth/me");
      if (me && me.user) {
        xpChip.textContent = `Lvl ${me.user.xp_level} · ${me.user.total_xp} XP`;
      }
    } catch {
      // Ignore silent refresh errors
    }
  }
}

initShell();
