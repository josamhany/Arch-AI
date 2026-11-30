/* =====================================================================
   login.js — Email & password authentication
   ===================================================================== */

import { api } from "../core/api.js";
import { qs } from "../core/dom.js";
import { clearFieldErrors, showFieldErrors } from "../components/errors.js";

const form = qs("#login-form");
if (form) {
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearFieldErrors(form);

    const email = (form.email.value || "").trim();
    const password = form.password.value || "";
    if (!email || !password) {
      showFieldErrors(form, {
        message: "Please enter both your email and password.",
        details: {
          ...(!email ? { email: ["Email is required."] } : {}),
          ...(!password ? { password: ["Password is required."] } : {}),
        },
      });
      return;
    }

    const btn = qs("[data-submit-btn]", form);
    btn.classList.add("is-loading");
    btn.disabled = true;

    try {
      const res = await api.post("/auth/login", { email, password });
      const params = new URLSearchParams(window.location.search);
      const nextOverride = params.get("next");
      const target =
        nextOverride && nextOverride.startsWith("/") && !nextOverride.startsWith("//")
          ? nextOverride
          : res.next || "/projects/";
      window.location.assign(target);
    } catch (err) {
      showFieldErrors(form, err);
    } finally {
      btn.classList.remove("is-loading");
      btn.disabled = false;
    }
  });
}
