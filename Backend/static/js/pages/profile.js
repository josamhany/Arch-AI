/* =====================================================================
   profile.js — User profile, password change, and skills breakdown
   ===================================================================== */

import { api } from "../core/api.js";
import { qs } from "../core/dom.js";
import { humanizeKey } from "../core/format.js";
import { toast } from "../core/toast.js";
import { renderSkillBarChart } from "../components/charts.js";
import { clearFieldErrors, showFieldErrors } from "../components/errors.js";

const profileForm = qs("#profile-form");
const pwForm = qs("#password-form");
const skillsEl = qs("[data-profile-skills]");
const levelBadge = qs("[data-profile-level]");

async function loadProfile() {
  try {
    const me = await api.get("/auth/me");
    if (profileForm) {
      profileForm.full_name.value = me.user.full_name || "";
      profileForm.goals.value = me.profile.goals || "";
      profileForm.bio.value = me.profile.bio || "";
      profileForm.preferred_language.value = me.profile.preferred_language || "en";
    }
    if (levelBadge) {
      levelBadge.textContent = `Level: ${humanizeKey(me.profile.level)}`;
    }
    if (skillsEl) {
      renderSkillBarChart(skillsEl, me.profile.skills_scores || {});
    }
  } catch (err) {
    toast(err.message || "Could not load profile.", { type: "error" });
  }
}

if (profileForm) {
  profileForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearFieldErrors(profileForm);
    const btn = qs("[data-submit-btn]", profileForm);
    btn.classList.add("is-loading");
    btn.disabled = true;
    try {
      await api.patch("/auth/me", { full_name: profileForm.full_name.value.trim() });
      await api.patch("/profile", {
        goals: profileForm.goals.value.trim(),
        bio: profileForm.bio.value.trim(),
        preferred_language: profileForm.preferred_language.value,
      });
      toast("Profile updated.", { type: "success" });
    } catch (err) {
      showFieldErrors(profileForm, err);
    } finally {
      btn.classList.remove("is-loading");
      btn.disabled = false;
    }
  });
}

if (pwForm) {
  pwForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearFieldErrors(pwForm);
    const btn = qs("[data-submit-btn]", pwForm);
    btn.classList.add("is-loading");
    btn.disabled = true;
    try {
      await api.post("/auth/change-password", {
        old_password: pwForm.old_password.value,
        new_password: pwForm.new_password.value,
      });
      pwForm.reset();
      toast("Password updated.", { type: "success" });
    } catch (err) {
      showFieldErrors(pwForm, err);
    } finally {
      btn.classList.remove("is-loading");
      btn.disabled = false;
    }
  });
}

loadProfile();
