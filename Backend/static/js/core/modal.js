/* =====================================================================
   modal.js — Accessible modal dialog with focus trap and Escape support
   ===================================================================== */

import { h } from "./dom.js";

export function openModal({ title, body, actions = [], wide = false }) {
  const previousFocus = document.activeElement;

  const close = () => {
    document.removeEventListener("keydown", onKeyDown);
    backdrop.remove();
    if (previousFocus && typeof previousFocus.focus === "function") {
      previousFocus.focus();
    }
  };

  const closeBtn = h(
    "button",
    {
      type: "button",
      className: "btn btn-ghost btn-sm",
      "aria-label": "Close dialog",
      onClick: close,
    },
    "✕"
  );

  const footerBtns = actions.map((act) =>
    h(
      "button",
      {
        type: "button",
        className: `btn ${act.className || "btn-secondary"}`,
        onClick: async () => {
          if (act.onClick) {
            const shouldClose = await act.onClick(close);
            if (shouldClose !== false) close();
          } else {
            close();
          }
        },
      },
      act.label
    )
  );

  const dialog = h(
    "div",
    {
      className: `modal-dialog ${wide ? "modal-dialog--wide" : ""}`,
      role: "dialog",
      "aria-modal": "true",
      "aria-labelledby": "modal-title-heading",
    },
    h(
      "div",
      { className: "modal-header" },
      h("h2", { id: "modal-title-heading", className: "modal-title" }, title),
      closeBtn
    ),
    h("div", { className: "modal-body" }, body),
    footerBtns.length > 0 ? h("div", { className: "modal-footer" }, footerBtns) : null
  );

  const backdrop = h(
    "div",
    {
      className: "modal-backdrop",
      onClick: (e) => {
        if (e.target === backdrop) close();
      },
    },
    dialog
  );

  const onKeyDown = (e) => {
    if (e.key === "Escape") {
      e.preventDefault();
      close();
    }
    if (e.key === "Tab") {
      const focusables = dialog.querySelectorAll(
        'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
      );
      if (focusables.length === 0) return;
      const first = focusables[0];
      const last = focusables[focusables.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    }
  };

  document.addEventListener("keydown", onKeyDown);
  document.body.appendChild(backdrop);
  closeBtn.focus();
  return close;
}

export function confirmDialog({
  title = "Confirm action",
  message,
  confirmLabel = "Confirm",
  danger = false,
}) {
  return new Promise((resolve) => {
    let resolved = false;
    const finish = (val) => {
      if (!resolved) {
        resolved = true;
        resolve(val);
      }
    };
    const close = openModal({
      title,
      body: h("p", { className: "text-secondary" }, message),
      actions: [
        {
          label: "Cancel",
          className: "btn-secondary",
          onClick: () => finish(false),
        },
        {
          label: confirmLabel,
          className: danger ? "btn-danger" : "btn-primary",
          onClick: () => finish(true),
        },
      ],
    });
    // Ensure Escape or backdrop click resolves false
    const origCheck = setInterval(() => {
      if (!document.querySelector(".modal-backdrop")) {
        clearInterval(origCheck);
        finish(false);
      }
    }, 200);
    void close;
  });
}
