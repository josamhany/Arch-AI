/* =====================================================================
   projectNew.js — Create a new project and enter Discovery
   ===================================================================== */

import { api } from "../core/api.js";
import { qs } from "../core/dom.js";
import { showXpToast } from "../core/toast.js";
import { clearFieldErrors, showFieldErrors } from "../components/errors.js";

const form = qs("#project-new-form");
if (form) {
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearFieldErrors(form);

    const title = (form.title.value || "").trim();
    const idea_text = (form.idea_text.value || "").trim();

    if (title.length < 3) {
      showFieldErrors(form, {
        message: "Project title must be at least 3 characters.",
        details: { title: ["Enter at least 3 characters."] },
      });
      return;
    }

    const btn = qs("[data-submit-btn]", form);
    btn.classList.add("is-loading");
    btn.disabled = true;

    try {
      const project = await api.post("/projects", { title, idea_text });
      showXpToast(20, []);
      window.location.assign(`/projects/${project.id}/discovery/`);
    } catch (err) {
      showFieldErrors(form, err);
    } finally {
      btn.classList.remove("is-loading");
      btn.disabled = false;
    }
  });
}
