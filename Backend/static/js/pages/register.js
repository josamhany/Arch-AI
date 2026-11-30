/* =====================================================================
   register.js — Learner registration with password strength hint
   ===================================================================== */

import { api } from "../core/api.js";
import { qs } from "../core/dom.js";
import { clearFieldErrors, showFieldErrors } from "../components/errors.js";

const form = qs("#register-form");
const pwInput = qs("#password");
const strengthHint = qs("[data-password-strength]");

if (pwInput && strengthHint) {
  pwInput.addEventListener("input", () => {
    const val = pwInput.value || "";
    if (!val) {
      strengthHint.textContent = "Use at least 10 characters with a mix of letters and numbers.";
      strengthHint.className = "form-hint";
      return;
    }
    let score = 0;
    if (val.length >= 10) score += 1;
    if (/[A-Z]/.test(val) && /[a-z]/.test(val)) score += 1;
    if (/\d/.test(val)) score += 1;
    if (/[^A-Za-z0-9]/.test(val)) score += 1;

    if (score >= 4) {
      strengthHint.textContent = "Strong password";
      strengthHint.className = "form-hint text-success";
    } else if (score >= 2 && val.length >= 10) {
      strengthHint.textContent = "Good password — adding a symbol makes it stronger";
      strengthHint.className = "form-hint text-info";
    } else {
      strengthHint.textContent = "Too short or simple (minimum 10 characters)";
      strengthHint.className = "form-hint text-warning";
    }
  });
}

if (form) {
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearFieldErrors(form);

    const full_name = (form.full_name.value || "").trim();
    const email = (form.email.value || "").trim();
    const password = form.password.value || "";
    const password_confirm = form.password_confirm.value || "";

    if (password !== password_confirm) {
      showFieldErrors(form, {
        message: "Passwords do not match.",
        details: { password_confirm: ["Passwords do not match."] },
      });
      return;
    }

    const btn = qs("[data-submit-btn]", form);
    btn.classList.add("is-loading");
    btn.disabled = true;

    try {
      await api.post("/auth/register", {
        full_name,
        email,
        password,
        password_confirm,
      });
      window.location.assign("/onboarding/");
    } catch (err) {
      showFieldErrors(form, err);
    } finally {
      btn.classList.remove("is-loading");
      btn.disabled = false;
    }
  });
}
