/* =====================================================================
   onboarding.js — One-question-per-step onboarding wizard + SVG result
   ===================================================================== */

import { api } from "../core/api.js";
import { clear, h, qs } from "../core/dom.js";
import { humanizeKey } from "../core/format.js";
import { showXpToast } from "../core/toast.js";
import { renderSkillBarChart } from "../components/charts.js";
import { renderErrorBanner } from "../components/errors.js";
import { showSkeleton } from "../components/skeleton.js";

const root = qs("[data-onboarding-root]");

const state = {
  questions: [],
  stepIndex: 0, // 0 = goals + self_level, 1..N = question[i-1]
  goals: "",
  self_level: "intermediate",
  answers: {},
  result: null,
};

function totalSteps() {
  return 1 + state.questions.length;
}

function renderStep() {
  if (!root) return;
  clear(root);

  if (state.result) {
    renderResult(state.result);
    return;
  }

  const total = totalSteps();
  const current = state.stepIndex + 1;
  const pct = Math.round((current / total) * 100);

  const progressHeader = h(
    "div",
    { className: "wizard-progress-header" },
    h("span", {}, `Step ${current} of ${total}`),
    h("span", {}, `${pct}%`)
  );
  const progressBar = h(
    "div",
    { className: "progress-track", style: "margin-bottom:var(--space-6);", role: "progressbar", "aria-valuenow": pct, "aria-valuemin": "0", "aria-valuemax": "100" },
    h("div", { className: "progress-fill", style: `width:${pct}%` })
  );

  const card = h("div", { className: "card" }, progressHeader, progressBar);

  if (state.stepIndex === 0) {
    const goalsInput = h("textarea", {
      id: "ob-goals",
      className: "textarea",
      placeholder: "e.g., Build an AI customer support assistant and master system architecture.",
      onInput: (e) => {
        state.goals = e.target.value;
      },
    }, state.goals);
    goalsInput.value = state.goals;

    const levels = [
      { id: "beginner", title: "Beginner", desc: "New to software architecture & AI engineering" },
      { id: "intermediate", title: "Intermediate", desc: "Built apps before, learning system design & trade-offs" },
      { id: "advanced", title: "Advanced", desc: "Experienced engineer refining production AI architecture" },
    ];

    const levelWrap = h("div", { className: "form-group" }, h("span", { className: "form-label" }, "Self-reported experience level"));
    for (const lvl of levels) {
      const selected = state.self_level === lvl.id;
      const radio = h("input", {
        type: "radio",
        name: "self_level",
        value: lvl.id,
        checked: selected,
        onChange: () => {
          state.self_level = lvl.id;
          renderStep();
        },
      });
      levelWrap.appendChild(
        h(
          "label",
          { className: `wizard-option ${selected ? "is-selected" : ""}` },
          radio,
          h("div", {}, h("div", { className: "font-semibold text-sm" }, lvl.title), h("div", { className: "text-xs text-secondary" }, lvl.desc))
        )
      );
    }

    card.appendChild(h("h2", { style: "margin-bottom:var(--space-2);" }, "Your Learning Goals"));
    card.appendChild(h("p", { className: "text-sm text-secondary", style: "margin-bottom:var(--space-5);" }, "Tell ArchAI what you want to build so your mentor can calibrate its guidance."));
    card.appendChild(
      h("div", { className: "form-group" }, h("label", { className: "form-label", for: "ob-goals" }, "What do you want to achieve?"), goalsInput)
    );
    card.appendChild(levelWrap);
    card.appendChild(
      h(
        "div",
        { className: "flex justify-end", style: "margin-top:var(--space-6);" },
        h(
          "button",
          {
            type: "button",
            className: "btn btn-primary",
            onClick: () => {
              state.stepIndex = 1;
              renderStep();
            },
          },
          state.questions.length > 0 ? "Start Skill Assessment →" : "Complete Onboarding"
        )
      )
    );
  } else {
    const qIdx = state.stepIndex - 1;
    const q = state.questions[qIdx];
    const selectedOpt = state.answers[q.id] || "";
    const isLast = state.stepIndex === total - 1;

    card.appendChild(
      h("div", { style: "margin-bottom:var(--space-3);" }, h("span", { className: "badge badge--primary" }, humanizeKey(q.area)))
    );
    card.appendChild(h("h2", { style: "margin-bottom:var(--space-5);font-size:var(--font-xl);" }, q.text));

    const optGroup = h("div", { role: "radiogroup", "aria-label": q.text });
    for (const opt of q.options) {
      const isSelected = selectedOpt === opt.id;
      const radio = h("input", {
        type: "radio",
        name: `q_${q.id}`,
        value: opt.id,
        checked: isSelected,
        onChange: () => {
          state.answers[q.id] = opt.id;
          renderStep();
        },
      });
      optGroup.appendChild(
        h(
          "label",
          { className: `wizard-option ${isSelected ? "is-selected" : ""}` },
          radio,
          h("span", { className: "text-sm" }, opt.label)
        )
      );
    }
    card.appendChild(optGroup);

    const errorEl = h("div", { className: "field-error", "data-step-error": "1", style: "margin-top:var(--space-2);" });
    card.appendChild(errorEl);

    const nextBtn = h(
      "button",
      {
        type: "button",
        className: "btn btn-primary",
        onClick: async () => {
          if (!state.answers[q.id]) {
            errorEl.textContent = "Please choose an answer to continue.";
            return;
          }
          if (!isLast) {
            state.stepIndex += 1;
            renderStep();
            return;
          }
          nextBtn.classList.add("is-loading");
          nextBtn.disabled = true;
          try {
            const res = await api.post("/onboarding/submit", {
              goals: state.goals,
              self_level: state.self_level,
              answers: state.answers,
            });
            state.result = res;
            showXpToast(res.xp_awarded, res.new_achievements);
            renderStep();
          } catch (err) {
            errorEl.textContent = err.message || "Could not submit onboarding.";
            nextBtn.classList.remove("is-loading");
            nextBtn.disabled = false;
          }
        },
      },
      isLast ? "Submit Assessment" : "Next Question →"
    );

    card.appendChild(
      h(
        "div",
        { className: "flex justify-between items-center", style: "margin-top:var(--space-6);" },
        h(
          "button",
          {
            type: "button",
            className: "btn btn-secondary",
            onClick: () => {
              state.stepIndex = Math.max(0, state.stepIndex - 1);
              renderStep();
            },
          },
          "← Back"
        ),
        nextBtn
      )
    );
  }

  root.appendChild(card);
}

function renderResult(res) {
  const chartBox = h("div", { style: "margin:var(--space-5) 0;" });
  renderSkillBarChart(chartBox, res.scores || {});

  const weakest = (res.weakest_areas || []).map((a) =>
    h("span", { className: "badge badge--warning" }, humanizeKey(a))
  );

  const card = h(
    "div",
    { className: "card" },
    h("div", { className: "flex items-center justify-between flex-wrap gap-3", style: "margin-bottom:var(--space-4);" },
      h("div", {},
        h("span", { className: "badge badge--success" }, "Assessment Complete"),
        h("h2", { style: "margin-top:var(--space-2);" }, `Assigned Level: ${humanizeKey(res.level)}`)
      ),
      res.xp_awarded ? h("span", { className: "badge badge--primary" }, `+${res.xp_awarded} XP`) : null
    ),
    h("p", { className: "text-sm text-secondary" }, "Here is your baseline engineering competency profile across the 6 core areas:"),
    chartBox,
    weakest.length > 0
      ? h("div", { className: "flex items-center gap-2 flex-wrap", style: "margin-bottom:var(--space-6);" },
          h("span", { className: "text-sm text-secondary font-medium" }, "Focus areas:"),
          weakest
        )
      : null,
    h("div", { className: "flex justify-end gap-3" },
      h("button", {
        type: "button",
        className: "btn btn-secondary",
        onClick: () => {
          state.result = null;
          state.stepIndex = 0;
          state.answers = {};
          renderStep();
        },
      }, "Retake Quiz"),
      h("a", { className: "btn btn-primary", href: res.next || "/projects/" }, "Go to Projects →")
    )
  );
  root.appendChild(card);
}

async function init() {
  if (!root) return;
  showSkeleton(root, "lines", 5);
  try {
    const data = await api.get("/onboarding/questions");
    state.questions = data.questions || [];
    renderStep();
  } catch (err) {
    renderErrorBanner(root, err, init);
  }
}

init();
