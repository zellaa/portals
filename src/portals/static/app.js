"use strict";

const $ = (id) => document.getElementById(id);
const C = 299792458;
const C_NS = C * 1e-9;
const DURATION_NS = 3;
const geometry = {
  "main-scene": { width: 640, height: 360, scale: 140, baseline: 180 },
  "lab-scene": { width: 420, height: 300, scale: 100, baseline: 150 },
};
const names = { box: "Box", orange: "Orange", blue: "Blue", portals: "Both portals" };
const frames = {
  orange: { name: "Orange’s initial rest frame", note: "" },
  box: { name: "Box frame", note: "Follows the box, changing rest frames at passage." },
};
const state = { data: null, observer: "orange", object: "box", stage: 0, time: -DURATION_NS, running: false, last: null };
const stageTimes = [-DURATION_NS, 0, 0, DURATION_NS];
let animationFrame = null;
const phase = () => state.stage < 2 ? "before" : "after";
const observerFrame = () => state.observer === "box" ? phase() === "before" ? "lab" : "outgoing" : "orange";
const format = (value) => value === 0 ? "0" : new Intl.NumberFormat("en-GB", {
  maximumSignificantDigits: 4,
  notation: Math.abs(value) < .001 || Math.abs(value) >= 1e7 ? "scientific" : "standard",
}).format(value);
const signed = (value) => `${value > 0 ? "+" : ""}${format(value)}`;
const quantity = (key, value) => key === "velocity" ? `${signed(value / C)}c`
  : `${format(value)} ${key === "mass" ? "kg" : key === "momentum" ? "kg m/s" : "J"}`;

function sceneGeometry(id) {
  return { ...geometry[id], scale: id === "main-scene" && state.observer === "box" ? 90 : geometry[id].scale };
}

function buildScene(id) {
  const { width, height, scale, baseline } = sceneGeometry(id);
  const grid = [-1, -.5, 0, .5, 1].map(y => `<line x1="16" x2="${width - 16}" y1="${baseline - y * scale}" y2="${baseline - y * scale}" stroke="#eee"/>`).join("");
  const bodies = ["orange", "blue", "box"].map(name => {
    const color = name === "orange" ? "#b94e00" : name === "blue" ? "#1764ac" : "#333";
    const shape = name === "box" ? '<rect x="-10" y="-10" width="20" height="20" fill="#ddd" stroke="#333"/>'
      : `<ellipse rx="31" ry="7" fill="white" stroke="${color}" stroke-width="3"/><path d="M-19 ${name === "orange" ? 11 : -11}h38" stroke="${color}"/>`;
    return `<g class="body" data-body="${name}" role="button" tabindex="0" aria-label="Inspect ${names[name]}" aria-pressed="false"><ellipse class="halo" rx="43" ry="25"/>${shape}<path class="velocity" fill="none" stroke="${color}" stroke-width="2"/><text class="body-name" y="6">${names[name]}</text></g>`;
  }).join("");
  $(id).innerHTML = `${grid}${bodies}<text class="axis-label" x="16" y="${height - 12}">↑ +y</text>`;
}

function scene(id, frameName, time) {
  const svg = $(id);
  const { width, scale, baseline } = sceneGeometry(id);
  const originX = id === "main-scene" && state.observer === "box" ? phase() === "before" ? -1 : 1 : 0;
  const frame = state.data.frames[frameName];
  svg.querySelectorAll("[data-body]").forEach(element => {
    const name = element.dataset.body;
    const body = frame.objects[name][phase()];
    const labX = name === "orange" || name === "box" && phase() === "before" ? -1 : 1;
    const x = width / 2 + (labX - originX) * scale;
    const y = baseline - body.velocity / C * C_NS * time * scale;
    element.setAttribute("transform", `translate(${x} ${y})`);
    const selected = state.object === name || state.object === "portals" && name !== "box";
    element.classList.toggle("selected", selected);
    element.setAttribute("aria-pressed", String(selected));
    const text = element.querySelector("text");
    const labelOnLeft = name === "orange" || name === "box" && phase() === "after";
    text.setAttribute("x", labelOnLeft ? -48 : 48);
    text.setAttribute("text-anchor", labelOnLeft ? "end" : "start");
    const length = -body.velocity / C * scale * .55;
    const head = Math.min(6, Math.abs(length) * .6);
    const direction = Math.sign(length);
    element.querySelector(".velocity").setAttribute("d", length === 0 ? "" : `M0 ${length > 0 ? 16 : -16}v${length}m-${head / 2} ${-direction * head}l${head / 2} ${direction * head}l${head / 2} ${-direction * head}`);
  });
}

function draw() {
  if (!state.data) return;
  const frame = observerFrame();
  const labTime = state.time * state.data.frames[frame].gamma;
  scene("main-scene", frame, state.time);
  scene("lab-scene", "lab", labTime);
  const clock = (time) => `${time === 0 ? state.stage === 1 ? "0⁻" : "0⁺" : time.toFixed(2)} ns`;
  $("main-clock").textContent = `Observer t′ = ${clock(state.time)}`;
  $("lab-clock").textContent = `Lab t = ${clock(labTime)}`;
}

function measured(frameName) {
  const frame = frameName === "box" ? state.data.box_view : state.data.frames[frameName];
  return state.object === "portals" ? frame.portals : frame.objects[state.object];
}

function measurementItems(frameName, compact) {
  const body = measured(frameName)[phase()];
  const items = state.object === "portals"
    ? [["mass", "Sum of rest masses"], ["momentum", "Total momentum"], ["energy", "Total energy"]]
    : [["velocity", "Vertical velocity"], ["mass", "Rest mass"], ["kinetic_energy", "Kinetic energy"]];
  return compact ? `<h3>${names[state.object]}</h3><dl>${items.map(([key, label]) => `<dt>${label}</dt><dd>${quantity(key, body[key])}</dd>`).join("")}</dl>`
    : items.map(([key, label]) => `<dl><dt>${label}</dt><dd>${quantity(key, body[key])}</dd></dl>`).join("");
}

function measurements() {
  if (!state.data) return;
  $("measurements-title").textContent = names[state.object];
  $("measurements").innerHTML = measurementItems(state.observer, false);
  $("lab-measurements").innerHTML = measurementItems("lab", true);
  const body = measured(state.observer);
  const delta = body.change;
  const kinetic = `Kinetic energy ${delta.kinetic_energy > 0 ? "increases" : "decreases"} by ${quantity("kinetic_energy", Math.abs(delta.kinetic_energy))}.`;
  const explanations = {
    box: `Rest mass stays 2 kg. ${kinetic}`,
    orange: `Orange absorbs the incoming box’s four-momentum, gaining ${quantity("mass", delta.mass)} in rest mass. ${kinetic}`,
    blue: `Blue supplies the outgoing box’s four-momentum, losing ${quantity("mass", Math.abs(delta.mass))} in rest mass. ${kinetic}`,
    portals: `The portals’ total-energy change is ${signed(delta.energy)} J, balancing the box’s change. The sum of their rest masses is not the pair’s invariant mass.`,
  };
  $("body-explanation").textContent = explanations[state.object];
  if (state.observer === "box") {
    $("body-explanation").textContent = {
      box: "",
      orange: `Orange gains ${quantity("mass", delta.mass)} of effective rest mass.`,
      blue: `Blue loses ${quantity("mass", Math.abs(delta.mass))} of effective rest mass.`,
      portals: "The sum of the rest masses is not the pair’s invariant mass.",
    }[state.object];
  }
  $("body-explanation").hidden = !$("body-explanation").textContent;
  $("frame-note").hidden = state.observer !== "box";
  $("change-label").textContent = state.observer === "box" ? "After − before" : "Change";
  const keys = [
    ["velocity", "Vertical velocity", "c"],
    ["mass", state.object === "portals" ? "Sum of rest masses" : "Rest mass", "kg"],
    ["kinetic_energy", "Kinetic energy", "J"],
    ["momentum", "Vertical momentum", "kg m/s"],
    ["rest_energy", state.object === "portals" ? "Sum of rest energies" : "Rest energy", "J"],
    ["energy", "Total energy", "J"],
  ];
  $("ledger").innerHTML = keys.filter(([key]) => state.object !== "portals" || key !== "velocity").map(([key, label, unit]) => {
    const value = (amount, change = false) => key === "velocity" ? signed(amount / C) : change ? signed(amount) : format(amount);
    return `<tr><th scope="row">${label} (${unit})</th><td class="${phase() === "before" ? "current" : ""}">${value(body.before[key])}</td><td class="${phase() === "after" ? "current" : ""}">${value(body.after[key])}</td><td>${value(delta[key], true)}</td></tr>`;
  }).join("");
  $("derivation-link").href = `/mathematics#${state.object === "box" ? "boosts" : state.object === "portals" ? "energy" : "masses"}`;
  if ($("details").open) equation();
}

const stageDescriptions = [
  "",
  "Neither mouth has changed mass or velocity yet.",
  "Both mouths have changed mass and velocity.",
  "",
];
function controls() {
  const ready = Boolean(state.data);
  $("observer").disabled = !ready;
  $("back").disabled = !ready || state.stage === 0 && state.time === -DURATION_NS;
  $("next").disabled = !ready || state.stage === 3;
  $("restart").disabled = !ready;
  $("play").disabled = !ready;
  $("play").textContent = state.running ? "Pause" : state.stage === 1 ? "Pass through" : state.stage === 3 ? "Replay" : state.stage === 0 ? "Play approach" : "Play departure";
  document.querySelectorAll("[data-stage]").forEach(button => {
    button.disabled = !ready;
    if (Number(button.dataset.stage) === state.stage) button.setAttribute("aria-current", "step");
    else button.removeAttribute("aria-current");
  });
  document.querySelectorAll("[data-object]").forEach(button => {
    button.disabled = !ready;
    button.setAttribute("aria-pressed", String(button.dataset.object === state.object));
  });
  $("main-title").textContent = frames[state.observer].name;
  $("observer-explanation").textContent = frames[state.observer].note;
  $("observer-explanation").hidden = !frames[state.observer].note;
  $("stage-explanation").textContent = ready ? stageDescriptions[state.stage] : "";
  $("stage-explanation").hidden = !$("stage-explanation").textContent;
  if (ready) $("status").textContent = state.running ? "Playing" : state.stage === 0 ? "Ready" : "Paused";
}

function stop() {
  state.running = false;
  state.last = null;
  cancelAnimationFrame(animationFrame);
  animationFrame = null;
}

function jump(stage) {
  stop();
  state.stage = stage;
  state.time = stageTimes[stage];
  controls();
  draw();
  measurements();
}

function animate(timestamp) {
  animationFrame = null;
  if (!state.running) return;
  if (state.last === null) state.last = timestamp;
  state.time = Math.min(stageTimes[state.stage + 1], state.time + Math.min((timestamp - state.last) / 1000, .05));
  state.last = timestamp;
  if (state.time >= stageTimes[state.stage + 1]) {
    jump(state.stage + 1);
    return;
  }
  draw();
  animationFrame = requestAnimationFrame(animate);
}

$("play").addEventListener("click", () => {
  if (state.running) {
    stop();
    controls();
    return;
  }
  if (state.stage === 1) { jump(2); return; }
  if (state.stage === 3) jump(0);
  state.running = true;
  state.last = null;
  controls();
  animationFrame = requestAnimationFrame(animate);
});
$("next").addEventListener("click", () => jump(state.stage + 1));
$("back").addEventListener("click", () => jump(state.time !== stageTimes[state.stage] ? state.stage : state.stage - 1));
$("restart").addEventListener("click", () => jump(0));
$("observer").addEventListener("change", () => {
  state.observer = $("observer").value;
  buildScene("main-scene");
  jump(0);
});
document.querySelectorAll("[data-stage]").forEach(button => button.addEventListener("click", () => jump(Number(button.dataset.stage))));
document.querySelectorAll("[data-object]").forEach(button => button.addEventListener("click", () => {
  state.object = button.dataset.object;
  controls(); draw(); measurements();
}));
for (const id of ["main-scene", "lab-scene"]) {
  const select = (event) => {
    const body = event.target.closest("[data-body]");
    if (!body) return;
    state.object = body.dataset.body;
    controls(); draw(); measurements();
  };
  $(id).addEventListener("click", select);
  $(id).addEventListener("keydown", event => {
    if (event.key === "Enter" || event.key === " ") { event.preventDefault(); select(event); }
  });
}
document.addEventListener("visibilitychange", () => {
  if (document.hidden && state.running) { stop(); controls(); }
});

let equationRevision = 0;
let typesetting = Promise.resolve();
function equation() {
  const revision = ++equationRevision;
  const observer = state.observer === "box" ? "Box" : "Orange";
  const object = {box: "Box", orange: "Orange", blue: "Blue"}[state.object];
  let markup = object ? String.raw`\[\Delta E_{\mathrm{${object}}}^{[\mathrm{${observer}}]}=\Delta K_{\mathrm{${object}}}^{[\mathrm{${observer}}]}+c^2\Delta ${state.object === "box" ? "m" : "M"}_{\mathrm{${object}}}.\]`
    : String.raw`\[\Delta E_{\mathrm{Orange}}^{[\mathrm{${observer}}]}+\Delta E_{\mathrm{Blue}}^{[\mathrm{${observer}}]}=-\Delta E_{\mathrm{Box}}^{[\mathrm{${observer}}]}.\]`;
  if (state.observer === "box") {
    markup = object ? String.raw`\[E_{\mathrm{${object}}}^{[\mathrm{Box}]}=K_{\mathrm{${object}}}^{[\mathrm{Box}]}+${state.object === "box" ? "m" : "M"}_{\mathrm{${object}}}c^2.\]`
      : String.raw`\[E_{\mathrm{Orange}}^{[\mathrm{Box}]}+E_{\mathrm{Blue}}^{[\mathrm{Box}]}=K_{\mathrm{Orange}}^{[\mathrm{Box}]}+K_{\mathrm{Blue}}^{[\mathrm{Box}]}+(M_{\mathrm{Orange}}+M_{\mathrm{Blue}})c^2.\]`;
  }
  typesetting = typesetting.then(async () => {
    if (window.MathJax?.startup?.promise) await window.MathJax.startup.promise;
    if (revision !== equationRevision) return;
    window.MathJax?.typesetClear?.([$("equation")]);
    $("equation").innerHTML = markup;
    if (window.MathJax?.typesetPromise) await window.MathJax.typesetPromise([$("equation")]);
  }).catch(() => { $("equation").textContent = "Total-energy change equals kinetic-energy change plus rest-energy change."; });
}
$("details").addEventListener("toggle", () => { if ($("details").open && state.data) equation(); });
window.addEventListener("load", () => { if ($("details").open && state.data) equation(); });

async function load() {
  state.data = null;
  $("status").textContent = "Calculating…";
  $("error-message").hidden = true;
  $("retry").hidden = true;
  controls();
  try {
    const response = await fetch(`/api/physics?${new URLSearchParams({speed: C * .6, mass: 2, mass_ratio: 20})}`);
    if (!response.ok) throw new Error(`Physics calculation returned HTTP ${response.status}.`);
    state.data = await response.json();
    buildScene("main-scene");
    buildScene("lab-scene");
    jump(0);
  } catch (error) {
    $("status").textContent = "Physics unavailable";
    $("error-message").textContent = `${error.message} Check that the Python server is running, then retry.`;
    $("error-message").hidden = false;
    $("retry").hidden = false;
  }
}
$("retry").addEventListener("click", load);
load();
