/* =====================================================================
   errors.js — Field-level & banner error rendering with retry
   ===================================================================== */

import { clear, h } from "../core/dom.js";

export function clearFieldErrors(form) {
  if (!form) return;
  form.querySelectorAll(".is-invalid").forEach((el) => el.classList.remove("is-invalid"));
  form.querySelectorAll("[data-field-error]").forEach((el) => {
    el.textContent = "";
  });
  const alertEl = form.querySelector("[data-form-alert]");
  if (alertEl) {
    alertEl.hidden = true;
    alertEl.textContent = "";
  }
}

export function showFieldErrors(form, err) {
  if (!form) return;
  clearFieldErrors(form);

  const details = err && err.details ? err.details : {};
  let hasFieldError = false;

  for (const [field, messages] of Object.entries(details)) {
    const msgText = Array.isArray(messages) ? messages.join(" ") : String(messages);
    const input = form.querySelector(`[name="${field}"]`);
    const errEl = form.querySelector(`[data-field-error="${field}"]`);
    if (input) input.classList.add("is-invalid");
    if (errEl) {
      errEl.textContent = msgText;
      hasFieldError = true;
    }
  }

  const alertEl = form.querySelector("[data-form-alert]");
  if (alertEl && (!hasFieldError || err.message)) {
    alertEl.textContent = err.message || "Please review the highlighted fields.";
    alertEl.className = "form-alert form-alert--error";
    alertEl.hidden = false;
  }
}

export function renderErrorBanner(el, err, retryFn = null) {
  if (!el) return;
  clear(el);
  const message = (err && err.message) || "Something went wrong while loading this section.";
  const banner = h(
    "div",
    { className: "form-alert form-alert--error", role: "alert" },
    h("div", { style: "flex:1;" }, message),
    retryFn
      ? h(
          "button",
          { type: "button", className: "btn btn-secondary btn-sm", onClick: retryFn },
          "Retry"
        )
      : null
  );
  el.appendChild(banner);
}
