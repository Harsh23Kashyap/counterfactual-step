import { unpack, softplus, selectedRisk, normalDensity } from "./math.mjs";
const el = (id) => document.getElementById(id);
const methods = ["source", "candidate", "two_newton", "exact_summary"];
const names = {
  source: "Source Newton",
  candidate: "Guarded Halley",
  two_newton: "Two Newton",
  exact_summary: "Exact + noise",
  noiseless_exact: "Noiseless exact",
};
const colors = {
  source: "var(--blue)",
  candidate: "var(--copper)",
  two_newton: "var(--green)",
  exact_summary: "var(--neutral)",
  noiseless_exact: "var(--ink)",
};
const state = {
  n: 16,
  lambda: 0.5,
  budget: 2,
  k: 12,
  j: 4,
  p: "1/2",
  risk: "case",
  step: 0,
};
let data,
  rows,
  row,
  group,
  extra,
  timer = null;
const number = (value) =>
  value === null
    ? "unavailable"
    : value === 0
      ? "0"
      : Math.abs(value) < 0.001 || Math.abs(value) > 100
        ? value.toExponential(3)
        : value.toPrecision(5);
const pop = () => {
  const [a, b] = state.p.split("/").map(Number);
  return a / b;
};
function stop() {
  clearTimeout(timer);
  timer = null;
  el("play").textContent = "Play five steps";
}
function add(parent, tag, attributes, text) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attributes)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  parent.append(node);
  return node;
}
function frame(id, height) {
  const svg = el(id),
    width = matchMedia("(max-width:600px)").matches
      ? 350
      : id === "risk"
        ? 800
        : 600;
  svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
  svg.replaceChildren();
  return { svg, width };
}
function centers() {
  const { svg, width } = frame("centers", 290),
    all = [row.training_artifact.w, ...methods.map((k) => row.means[k])];
  let lo = Math.min(...all),
    hi = Math.max(...all),
    pad = Math.max(0.02, (hi - lo) * 0.15);
  lo -= pad;
  hi += pad;
  const x = (v) => 115 + ((width - 140) * (v - lo)) / (hi - lo);
  const items = [
    ["original", "Original model", row.training_artifact.w],
    ...methods.map((k) => [k, names[k], row.means[k]]),
  ];
  items.forEach(([key, label, value], i) => {
    const y = 35 + i * 45;
    add(svg, "line", {
      x1: 115,
      y1: y,
      x2: width - 25,
      y2: y,
      stroke: "var(--line)",
      "stroke-width": 1,
    });
    add(
      svg,
      "text",
      {
        x: 8,
        y: y + 4,
        fill: key === "original" ? "var(--ink)" : colors[key],
        "font-size": 13,
      },
      label,
    );
    add(
      svg,
      "text",
      { x: 8, y: y + 20, fill: "var(--muted)", "font-size": 12 },
      key === "original"
        ? `μ ${number(value)}`
        : `|Δ| ${number(row.center_errors[key])}`,
    );
    add(svg, "circle", {
      cx: x(value),
      cy: y,
      r: 5,
      fill: key === "original" ? "var(--ink)" : colors[key],
    });
  });
  add(
    svg,
    "text",
    { x: 115, y: 270, fill: "var(--muted)", "font-size": 12 },
    number(lo),
  );
  add(
    svg,
    "text",
    {
      x: width - 20,
      y: 270,
      fill: "var(--muted)",
      "font-size": 12,
      "text-anchor": "end",
    },
    number(hi),
  );
  el("guard").textContent =
    `${row.local.candidate_state.replaceAll("_", " ")}. Returned bound B = ${number(row.local.returned_bound)}; public γ = ${number(row.local.gamma)}. These are finite-model checks with stated numerical tolerances.`;
  el("center-values").replaceChildren();
  for (const key of methods) {
    const p = document.createElement("p");
    p.textContent = `${names[key]}: center ${row.means[key]}; absolute error to retained bisection ${row.center_errors[key]}.`;
    el("center-values").append(p);
  }
  el("artifact").textContent = JSON.stringify(
    { training: row.training_artifact, local_update: row.local },
    null,
    2,
  );
}
function noise() {
  const { svg, width } = frame("noise", 290),
    sigma = row.local.sigma;
  if (!sigma) {
    add(svg, "line", {
      x1: width / 2,
      y1: 215,
      x2: width / 2,
      y2: 70,
      stroke: "var(--ink)",
      "stroke-width": 3,
    });
    add(
      svg,
      "text",
      {
        x: width / 2,
        y: 45,
        "text-anchor": "middle",
        fill: "var(--ink)",
        "font-size": 14,
      },
      "All unchanged outputs coincide.",
    );
    add(
      svg,
      "text",
      {
        x: width / 2,
        y: 245,
        "text-anchor": "middle",
        fill: "var(--ink)",
        "font-size": 14,
      },
      `Point mass at ${number(row.means.exact_summary)}`,
    );
  } else {
    const means = methods.map((k) => row.means[k]),
      lo = Math.min(...means) - 4 * sigma,
      hi = Math.max(...means) + 4 * sigma;
    const x = (v) => 35 + ((width - 55) * (v - lo)) / (hi - lo),
      peak = 1 / (sigma * Math.sqrt(2 * Math.PI));
    add(svg, "line", {
      x1: 35,
      y1: 220,
      x2: width - 20,
      y2: 220,
      stroke: "var(--line)",
    });
    methods.forEach((key, index) => {
      let path = "";
      for (let i = 0; i <= 160; i++) {
        const v = lo + ((hi - lo) * i) / 160,
          y = 220 - (145 * normalDensity(v, row.means[key], sigma)) / peak;
        path += `${i ? "L" : "M"}${x(v)} ${y} `;
      }
      add(svg, "path", {
        d: path,
        fill: "none",
        stroke: colors[key],
        "stroke-width": 2,
        "stroke-dasharray": index ? `${index * 3} ${index + 2}` : "none",
      });
    });
    add(svg, "path", {
      d: `M ${x(row.means.exact_summary) - 5} 220 L ${x(row.means.exact_summary)} 208 L ${x(row.means.exact_summary) + 5} 220 Z`,
      fill: "var(--ink)",
    });
    add(
      svg,
      "text",
      { x: 35, y: 245, fill: "var(--muted)", "font-size": 12 },
      number(lo),
    );
    add(
      svg,
      "text",
      {
        x: width - 20,
        y: 245,
        fill: "var(--muted)",
        "font-size": 12,
        "text-anchor": "end",
      },
      number(hi),
    );
    add(
      svg,
      "text",
      { x: 35, y: 26, fill: "var(--muted)", "font-size": 12 },
      `Density peak ${number(peak)} · shared σ ${number(sigma)}`,
    );
    add(
      svg,
      "text",
      {
        x: width / 2,
        y: 275,
        fill: "var(--muted)",
        "font-size": 12,
        "text-anchor": "middle",
      },
      "Triangle: noiseless exact point mass",
    );
  }
  el("noise-note").textContent =
    sigma === 0
      ? "Zero deletion: every unchanged output coincides, and no noise is added."
      : `Every matched-noise arm uses σ = ${number(sigma)}, ε = 1 and δ = 0.01 for this public batch configuration. Closely overlapping curves are retained, not spread apart for display. Source: solid; guarded: long dash; two Newton: short dash; exact: spaced dash.`;
}
function risk() {
  const p = pop(),
    entropy = -p * Math.log(p) - (1 - p) * Math.log1p(-p);
  const values =
    state.risk === "case"
      ? selectedRisk(row, p)
      : {
          ...group.expected_population_loss,
          noiseless_exact: extra.expected_population_loss,
        };
  const { svg, width } = frame("risk", 330),
    keys = [...methods, "noiseless_exact"];
  const max = Math.max(1e-12, ...Object.values(values).map((v) => v - entropy));
  keys.forEach((key, i) => {
    const y = 45 + i * 48,
      amount = values[key] - entropy,
      bar = (Math.max(0, amount) / max) * (width - 210);
    add(
      svg,
      "text",
      { x: 5, y: y + 15, fill: "var(--ink)", "font-size": 13 },
      names[key],
    );
    add(svg, "rect", { x: 120, y, width: bar, height: 23, fill: colors[key] });
    add(
      svg,
      "text",
      {
        x: width - 5,
        y: y + 15,
        fill: "var(--ink)",
        "font-size": 13,
        "text-anchor": "end",
      },
      number(amount),
    );
  });
  add(
    svg,
    "text",
    { x: 120, y: 315, fill: "var(--muted)", "font-size": 13 },
    "Excess base population loss",
  );
  el("case-risk").setAttribute("aria-pressed", String(state.risk === "case"));
  el("worst-risk").setAttribute("aria-pressed", String(state.risk === "worst"));
  el("risk-context").textContent =
    state.risk === "case"
      ? `Same request for every policy; population p=${state.p}. Expected loss integrates each saved Gaussian. Noiseless exact is the separately labelled strongest-family reference.`
      : `Binomial-weighted worst deletion, population p=${state.p}. Each policy chooses its own worst feasible j for every original k. This aggregate does not depend on the selected k/j above.`;
  const clean =
    state.risk === "case"
      ? softplus(row.training_artifact.w) - p * row.training_artifact.w
      : group.clean_original_model_loss;
  el("risk-references").textContent =
    `Bernoulli entropy: ${number(entropy)}. Clean original model loss before deletion/noise: ${number(clean)}. Bar lengths show excess over entropy; exact numeric values are available below.`;
  el("risk-values").textContent = JSON.stringify(
    {
      view: state.risk,
      population: state.p,
      expected_loss: values,
      entropy,
      clean_original_model_loss: clean,
      matched_noise_group: state.risk === "worst" ? group : undefined,
      post_run_noiseless_reference: state.risk === "worst" ? extra : undefined,
    },
    null,
    2,
  );
}
function trace() {
  const steps = [
    `1/5 · Original model ${number(row.training_artifact.w)}. The local methods receive the saved curvature artifact and deleted counts.`,
    `2/5 · Remove ${row.m} labels, including ${row.j} positives, and renormalize the retained curvature.`,
    `3/5 · Compare one source Newton step with the standard Halley proposal. Current guard state: ${row.local.candidate_state.replaceAll("_", " ")}.`,
    `4/5 · Keep the public σ=${number(row.local.sigma)} fixed for both sides of every matched-noise comparison.`,
    `5/5 · Inspect population loss separately. The noiseless exact-summary control remains available for this structured family.`,
  ];
  el("step").textContent = steps[state.step];
}
function choose(normalize = false, allowOriginalClamp = false) {
  stop();
  if (!rows) return;
  state.n = Number(el("n").value);
  state.lambda = Number(el("lambda").value);
  state.budget = Number(el("budget").value);
  state.p = el("p").value;
  let k = el("k").value.trim() ? Number(el("k").value) : NaN,
    j = el("j").value.trim() ? Number(el("j").value) : NaN,
    note = "";
  const m = [0, state.n / 8, state.n / 4][state.budget];
  if (normalize && allowOriginalClamp && Number.isInteger(k) && k > state.n) {
    note = `Original positive count adjusted to ${state.n}. `;
    k = state.n;
    el("k").value = k;
  }
  if (!Number.isInteger(k) || k < 0 || k > state.n) {
    el("status").textContent =
      `Enter an original positive count from 0 through ${state.n}.`;
    el("loaded").hidden = true;
    el("export").disabled = true;
    return;
  }
  const low = Math.max(0, m - (state.n - k)),
    high = Math.min(k, m);
  el("k").max = state.n;
  el("j").min = low;
  el("j").max = high;
  el("j").disabled = m === 0;
  if (normalize && Number.isInteger(j) && (j < low || j > high)) {
    const old = j;
    j = Math.max(low, Math.min(high, j));
    el("j").value = j;
    note += `Deleted positive count adjusted from ${old} to ${j} for feasibility. `;
  }
  if (!Number.isInteger(j) || j < low || j > high) {
    el("status").textContent =
      `Enter a deleted positive count from ${low} through ${high}.`;
    el("loaded").hidden = true;
    el("export").disabled = true;
    return;
  }
  state.k = k;
  state.j = j;
  row = rows.find(
    (r) =>
      r.n === state.n &&
      r.lambda === state.lambda &&
      r.m === m &&
      r.k === k &&
      r.j === j,
  );
  if (!row) throw new Error("Selected case missing from complete projection");
  const [pn, pd] = state.p.split("/").map(Number);
  group = data.populations.find(
    (r) =>
      r.n === state.n &&
      r.lambda === state.lambda &&
      r.m === m &&
      r.p_numerator === pn &&
      r.p_denominator === pd,
  );
  extra = data.post_run_noiseless_control.groups.find(
    (r) =>
      r.n === state.n &&
      r.lambda === state.lambda &&
      r.m === m &&
      r.p_numerator === pn &&
      r.p_denominator === pd,
  );
  el("status").textContent =
    `${note}Saved case ${row.id + 1} of 4,614 · ${state.n - m} retained labels · feasible deleted positives ${low}…${high}.`;
  el("loaded").hidden = false;
  el("export").disabled = false;
  centers();
  noise();
  risk();
  trace();
}
async function load() {
  el("retry").hidden = true;
  try {
    const response = await fetch("study.json");
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    data = await response.json();
    if (
      data.cases?.length !== 4614 ||
      data.populations?.length !== 90 ||
      data.post_run_noiseless_control?.state !== "passed"
    )
      throw new Error("Unexpected study/control projection");
    rows = data.cases.map((values) => unpack(data.columns, values));
    const passed = data.meta.validation_state === "passed";
    el("validation").textContent = passed
      ? "Independent center and whole-line integration checks passed."
      : "Local preview: independent whole-line Gaussian validation is still running. This project is not published.";
    if (passed) {
      const result = data.summary.candidate_vs_source;
      el("headline").textContent =
        `${result.wins.toLocaleString("en-US")} closer centers. No wins over two Newton steps.`;
      el("finding-detail").textContent =
        `Across 4,614 cases versus source Newton: ${result.wins.toLocaleString("en-US")} closer, ${result.losses} farther and ${result.ties} tied. Two Newton steps win in ${data.summary.candidate_vs_two_newton.losses.toLocaleString("en-US")} cases; the remaining ${data.summary.candidate_vs_two_newton.ties} tie. Exact retraining is available here. No privacy improvement is claimed.`;
    }
    choose(true);
  } catch (error) {
    el("status").textContent =
      `Could not load the checked study (${error.message}). Please retry.`;
    el("retry").hidden = false;
    el("loaded").hidden = true;
    el("export").disabled = true;
  }
}
el("n").addEventListener("change", () => choose(true, true));
for (const id of ["lambda", "budget", "k"])
  el(id).addEventListener("change", () => choose(true, false));
for (const id of ["j", "p"])
  el(id).addEventListener("change", () => choose(false));
for (const [id, value] of [
  ["case-risk", "case"],
  ["worst-risk", "worst"],
])
  el(id).addEventListener("click", () => {
    stop();
    if (!row) return;
    state.risk = value;
    risk();
  });
el("next").addEventListener("click", () => {
  stop();
  state.step = (state.step + 1) % 5;
  trace();
});
el("play").addEventListener("click", () => {
  if (timer) {
    stop();
    return;
  }
  if (matchMedia("(prefers-reduced-motion:reduce)").matches) {
    el("step").textContent =
      "Reduced motion is enabled. Use Next explanation for static steps.";
    return;
  }
  let phase = 0;
  function step() {
    state.step = phase;
    trace();
    phase++;
    if (phase < 5) {
      el("play").textContent = "Stop explanation";
      timer = setTimeout(step, 750);
    } else stop();
  }
  step();
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
new IntersectionObserver((entries) => {
  if (entries.some((e) => !e.isIntersecting)) stop();
}).observe(el("centers"));
window.addEventListener("resize", () => {
  stop();
  if (row) {
    centers();
    noise();
    risk();
  }
});
el("theme").addEventListener("click", () => {
  const dark = document.body.classList.toggle("dark");
  el("theme").textContent = dark ? "Light view" : "Dark view";
});
el("retry").addEventListener("click", load);
el("export").addEventListener("click", () => {
  if (!row) return;
  const body = {
    application: "Counterfactual Step",
    validation: data.meta.validation_state,
    scope: data.meta.scope,
    record: row,
    population: state.p,
    same_request_expected_loss: selectedRisk(row, pop()),
    matched_noise_population_group: group,
    post_run_noiseless_reference: extra,
  };
  const url = URL.createObjectURL(
    new Blob([JSON.stringify(body, null, 2)], { type: "application/json" }),
  );
  const link = document.createElement("a");
  link.href = url;
  link.download = "counterfactual-step-review.json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
load();
