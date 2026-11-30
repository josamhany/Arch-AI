/* =====================================================================
   theme.js — Dark / Light theme toggle persisted in localStorage
   ===================================================================== */

const STORAGE_KEY = "archai-theme";

export function applyTheme(theme) {
  const normalized = theme === "light" ? "light" : "dark";
  document.documentElement.dataset.theme = normalized;
  try {
    localStorage.setItem(STORAGE_KEY, normalized);
  } catch {
    // Ignore storage quota errors
  }
  const btns = document.querySelectorAll("[data-theme-toggle]");
  btns.forEach((btn) => {
    btn.setAttribute(
      "aria-label",
      normalized === "dark" ? "Switch to light theme" : "Switch to dark theme"
    );
    btn.setAttribute("title", normalized === "dark" ? "Light mode" : "Dark mode");
  });
}

export function initTheme() {
  let saved = "dark";
  try {
    saved = localStorage.getItem(STORAGE_KEY) || "dark";
  } catch {
    saved = "dark";
  }
  applyTheme(saved);

  document.querySelectorAll("[data-theme-toggle]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const current = document.documentElement.dataset.theme || "dark";
      applyTheme(current === "dark" ? "light" : "dark");
    });
  });
}
