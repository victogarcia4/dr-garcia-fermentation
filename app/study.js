"use strict";
const $ = (id) => document.getElementById(id);
const video = $("film"),
  sound = $("listen"),
  experiment = $("explain");
let player = video,
  current = -1,
  shortcuts = true;
try {
  shortcuts = localStorage.getItem("fermentation-keys") !== "off";
} catch {}
// Browsers commonly block external caption requests under file://.
if (location.protocol === "file:" && typeof VTTCue === "function") {
  const track = video.querySelector("track");
  track.remove();
  const local = video.addTextTrack("captions", "English", "en");
  local.mode = "hidden";
  for (const ch of chapters)
    for (const [start, end, text] of ch.lines)
      local.addCue(new VTTCue(start, end + 0.14, text));
}
const slides = [
  "cover",
  "sugar",
  "aerobic",
  "recycle",
  "lactic",
  "alcohol",
  "nitrate",
  "summary",
];
const descriptions = [
  "A golden budding yeast cell floats above two teal, rod-shaped bacteria. Both can use fermentation.",
  "Six gold carbon markers separate into two groups of three. The ATP count rises from two invested to four produced. Two blue carriers fill with light as they become NADH.",
  "A cutaway mitochondrion shows the folded inner membrane. Electrons move toward oxygen. Water forms and ATP appears. The typical human total is 30–32 ATP per glucose.",
  "A turquoise point moves from a blue NADH ring to a three-carbon pyruvate. An empty NAD⁺ ring and lactate remain.",
  "Two rod-shaped bacteria give way to two three-carbon groups. Both become lactate. The two carrier rings empty and no carbon dioxide separates.",
  "Budding yeast cells give way to two pyruvates. Each loses one carbon as CO₂. The two remaining carbon pairs become ethanol and two NAD⁺ rings are restored.",
  "In a bacterial membrane, turquoise points move along a series of proteins toward nitrate. This chain works without oxygen.",
  "Two lactate molecules on the left retain six carbons. Two ethanol molecules and two carbon dioxide molecules on the right also account for six. Both pathways give two net ATP from glycolysis.",
];
const stamp = (t) =>
  String(Math.floor(t / 60)).padStart(2, "0") +
  ":" +
  String(Math.floor(t % 60)).padStart(2, "0");
const press = (el, b) => el.setAttribute("aria-pressed", String(b));
$("chapters").innerHTML = chapters
  .map(
    (ch, i) =>
      "<button><b>0" +
      (i + 1) +
      "</b><span>" +
      ch.title +
      "</span><time>" +
      stamp(ch.start) +
      "</time></button>",
  )
  .join("");
const buttons = [...$("chapters").children];
buttons.forEach(
  (b, i) => (b.onclick = () => jump(chapters[i].start + 0.46, !player.paused)),
);
function update() {
  const t = player.currentTime;
  const n = Math.max(
    0,
    chapters.findLastIndex((ch) => ch.start <= t),
  );
  const ch = chapters[n];
  if (n !== current) {
    buttons.forEach((b, i) => b.setAttribute("aria-current", String(i === n)));
    $("where").textContent = "0" + (n + 1) + "  /  " + ch.loc;
    const still = $("still").querySelector("img");
    still.src = "media/" + slides[n] + ".jpg";
    still.alt = descriptions[n];
    current = n;
  }
  const phrase = ch.lines.findLast((l) => l[0] <= t);
  $("words").textContent =
    t >= ch.end
      ? "Created by Dr. Victor Garcia Martinez, MSN-FNP, RN · Lone Star College-North Harris"
      : phrase?.[2] || descriptions[n];
  $("watch").textContent = player.ended
    ? "Replay journey"
    : player.paused
      ? "Play journey"
      : "Pause journey";
}
function toggle() {
  if (player.paused)
    player.play().catch(() => {
      $("words").textContent = "Use the media controls to start playback.";
    });
  else player.pause();
}
function jump(t, resume = false, focus = false) {
  experiment.pause();
  player.pause();
  player.currentTime = t;
  update();
  if (resume) toggle();
  if (focus) {
    $("journey").focus();
    $("journey").scrollIntoView({ block: "start" });
  }
}
function mode(reduce) {
  const next = reduce ? sound : video;
  if (next === player) return;
  player.pause();
  const t = player.currentTime;
  next.preload = "metadata";
  next.volume = player.volume;
  next.muted = player.muted;
  next.playbackRate = player.playbackRate;
  next.currentTime = t;
  player = next;
  video.hidden = reduce;
  $("still").hidden = !reduce;
  press($("motion"), reduce);
  $("cc").hidden = reduce;
  update();
}
$("watch").onclick = toggle;
$("motion").onclick = () => mode(player === video);
document.addEventListener("lsc-accessibility-change", (e) =>
  mode(e.detail.reduceMotion),
);
mode(window.LSCAccessibility?.prefersReducedMotion() || false);
for (const el of [sound, video]) {
  for (const ev of ["play", "timeupdate", "pause", "ended", "seeked"])
    el.addEventListener(ev, () => {
      if (el === player) update();
    });
  el.onplay = () => experiment.pause();
  el.onratechange = () => {
    if (el === player) {
      $("rate").value = el.playbackRate + "×";
      experiment.playbackRate = el.playbackRate;
    }
  };
  el.onvolumechange = () => {
    experiment.volume = el.volume;
    experiment.muted = el.muted;
  };
}
experiment.onplay = () => player.pause();
$("rate").onchange = () =>
  (player.defaultPlaybackRate = player.playbackRate =
    parseFloat($("rate").value));
function captions() {
  const track = video.textTracks[0];
  track.mode = track.mode === "showing" ? "disabled" : "showing";
  press($("cc"), track.mode === "showing");
}
$("cc").onclick = captions;
video.textTracks.onchange = () =>
  press($("cc"), video.textTracks[0].mode === "showing");
update();
function showDialog(script) {
  player.pause();
  experiment.pause();
  $("dialogtitle").textContent = script ? "Transcript" : "Keyboard shortcuts";
  $("inside").innerHTML = script
    ? '<a href="transcript.txt">Descriptive transcript</a>' +
      chapters
        .map(
          (ch, i) =>
            "<h3>" +
            ch.title +
            '</h3><p class="muted">' +
            descriptions[i] +
            "</p>" +
            ch.lines
              .map(
                ([t, end, s]) =>
                  '<button data-sec="' +
                  t +
                  '"><time>' +
                  stamp(t) +
                  "</time>" +
                  s +
                  "</button>",
              )
              .join(""),
        )
        .join("")
    : "<p><b>K</b> plays or pauses the journey.</p><p><b>J</b> goes back 10 seconds. <b>L</b> skips ahead 10 seconds.</p><p><b>C</b> toggles video captions.</p><p><b>T</b> opens the transcript. Select a line to hear it.</p><p><b>Alt + A</b> opens accessibility preferences.</p><p><b>Escape</b> closes a dialog.</p><p>These shortcuts are active outside media controls, form fields and dialogs.</p>";
  if (!script) {
    const label = document.createElement("label"),
      checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = shortcuts;
    checkbox.onchange = () => {
      shortcuts = checkbox.checked;
      try {
        localStorage.setItem("fermentation-keys", shortcuts ? "on" : "off");
      } catch {}
    };
    label.append(checkbox, "Enable single-letter shortcuts");
    $("inside").prepend(label);
  }
  $("modal").showModal();
  $("modal").scrollTop = 0;
}
$("inside").onclick = (e) => {
  const b = e.target.closest("[data-sec]");
  if (b) {
    $("modal").close();
    jump(+b.dataset.sec, true, true);
  }
};
$("script").onclick = () => showDialog(true);
$("keys").onclick = () => showDialog(false);
$("close").onclick = () => $("modal").close();
document.addEventListener("keydown", (e) => {
  if (
    !shortcuts ||
    e.altKey ||
    e.ctrlKey ||
    e.metaKey ||
    document.querySelector("dialog[open]") ||
    e.target.closest("input,select,audio,video,textarea")
  )
    return;
  const key = e.key.toLowerCase();
  if (key === "k") toggle();
  if (key === "j" || key === "l")
    jump(
      Math.max(
        0,
        Math.min(
          player.duration || 174.82,
          player.currentTime + (key === "j" ? -10 : 10),
        ),
      ),
      !player.paused,
    );
  if (key === "c" && player === video) captions();
  if (key === "t") showDialog(true);
});
const features = [
  [
    "Lactic acid bacteria",
    "bacteria",
    35,
    48,
    "The teal rod represents a lactic acid bacterium. Some yogurt bacteria reduce pyruvate to lactate, returning NAD⁺ to glycolysis.",
    79,
  ],
  [
    "Budding yeast",
    "yeast",
    65,
    44,
    "Baker’s yeast is a single-celled fungus. Its small bud is a daughter cell. Yeast can release carbon dioxide as it turns pyruvate into acetaldehyde.",
    103,
  ],
  [
    "NADH",
    "recycle",
    32,
    50,
    "This electron carrier supplies a pair of electrons for reduction. The bright center represents those electrons. After donation, the carrier is NAD⁺.",
    65.47,
  ],
  [
    "Lactate",
    "lactic",
    32,
    50,
    "Each three-carbon pyruvate accepts electrons from NADH. Lactate dehydrogenase catalyzes the conversion to lactate. No carbon leaves as CO₂.",
    82.1,
  ],
  [
    "Acetaldehyde",
    "split",
    31,
    49,
    "Pyruvate loses one carbon as CO₂. This leaves two-carbon acetaldehyde, the electron acceptor in alcoholic fermentation.",
    105.42,
  ],
  [
    "Ethanol",
    "alcohol",
    32,
    48,
    "Alcohol dehydrogenase transfers reducing power from NADH to acetaldehyde. The two-carbon product is ethanol.",
    111.88,
  ],
  [
    "Nitrate",
    "nitrate",
    83,
    50,
    "Certain bacteria can pass electrons down a respiratory chain to nitrate instead of oxygen. That chain distinguishes anaerobic respiration from fermentation.",
    136.88,
  ],
];
function selectFeature(i) {
  const [name, n, x, y, body] = features[i];
  $("anatomy").src = "media/" + n + ".jpg";
  $("anatomy").alt = "The ring marks " + name + ". " + body;
  $("pin").style.left = x + "%";
  $("pin").style.top = y + "%";
  $("structureText").innerHTML =
    "<h3>" + name + "</h3><p>" + body + "</p><button>Review the scene</button>";
  $("structureText").querySelector("button").onclick = () =>
    jump(features[i][5], true, true);
  [...$("structures").children].forEach((b, j) => press(b, i === j));
}
features.forEach(([name], i) => {
  const b = document.createElement("button");
  b.textContent = name;
  b.onclick = () => {
    player.pause();
    selectFeature(i);
  };
  $("structures").append(b);
});
selectFeature(0);
document.querySelectorAll("[data-view]").forEach(
  (b) =>
    (b.onclick = () => {
      player.pause();
      experiment.pause();
      document.querySelectorAll("[data-view]").forEach((a) => {
        press(a, a === b);
        $(a.dataset.view).hidden = a !== b;
      });
    }),
);
function condition() {
  player.pause();
  experiment.pause();
  const i = $("condition").selectedIndex;
  $("changed").textContent = $("condition").options[i].text;
  $("normal").textContent = [
    "When NAD⁺ accepts electrons in glycolysis, it becomes NADH. Cells need a way to transfer those electrons elsewhere.",
    "Baker’s yeast can use oxygen for respiration. Its fermentation route also works without oxygen.",
    "An aerobic electron transport chain passes electrons to oxygen. Some bacteria have other options.",
  ][i];
  $("result").textContent = cases[i];
  experiment.defaultPlaybackRate = player.playbackRate;
  experiment.src = "media/case" + i + ".mp3";
  experiment.playbackRate = player.playbackRate;
  document.querySelector(".review").onclick = () =>
    jump([59.93, 105.42, 131.1][i], true, true);
}
$("condition").onchange = condition;
condition();
const quiz = [
  [
    "Where do the two net ATP come from in the fermentation examples?",
    ["Reduction of pyruvate", "Glycolysis", "Electron transport"],
    1,
    "Glycolysis spends two ATP and makes four. Reducing pyruvate or acetaldehyde regenerates NAD⁺ without producing additional ATP.",
    23.85,
  ],
  [
    "What happens to six glucose carbons during homolactic fermentation?",
    [
      "Four enter ethanol and two leave as CO₂.",
      "All six leave as CO₂.",
      "All six remain in two lactate molecules.",
    ],
    2,
    "Each pyruvate becomes a three-carbon lactate. Homolactic fermentation releases no CO₂.",
    87,
  ],
  [
    "Which reaction releases the gas that makes bread dough rise?",
    [
      "Pyruvate becomes acetaldehyde.",
      "Acetaldehyde becomes ethanol.",
      "Pyruvate becomes lactate.",
    ],
    0,
    "Carbon dioxide separates from pyruvate before acetaldehyde accepts electrons. Each glucose produces two CO₂ in this route.",
    105.42,
  ],
  [
    "Why can glycolysis continue when NADH transfers electrons to acetaldehyde?",
    [
      "Oxygen is produced.",
      "NAD⁺ becomes available again.",
      "A respiratory chain starts.",
    ],
    1,
    "An oxidized carrier can accept more electrons during glycolysis. Acetaldehyde is reduced to ethanol.",
    111.88,
  ],
  [
    "A bacterium transfers electrons through a membrane chain to nitrate without using oxygen. Which pathway is active?",
    ["Aerobic respiration", "Alcoholic fermentation", "Anaerobic respiration"],
    2,
    "The electron transport chain identifies respiration. Using nitrate in place of oxygen makes this example anaerobic.",
    131.1,
  ],
];
let index = 0,
  score = 0,
  marked = false;
function ask(focus) {
  marked = false;
  $("feedback").textContent = "";
  $("revisit").hidden = true;
  $("submit").hidden = false;
  $("submit").textContent = "Check answer";
  const [q, options] = quiz[index];
  $("practice").innerHTML =
    "<fieldset><legend>" +
    (index + 1) +
    " of 5 · " +
    q +
    "</legend>" +
    options
      .map(
        (s, i) =>
          '<label><input type="radio" name="option" value="' +
          i +
          '">' +
          s +
          "</label>",
      )
      .join("") +
    "</fieldset>";
  if (focus) $("practice").querySelector("input").focus();
}
$("reset").onclick = () => {
  index = score = 0;
  ask(true);
};
$("submit").onclick = () => {
  if (marked) {
    if (++index < quiz.length) return ask(true);
    $("submit").hidden = $("revisit").hidden = true;
    $("practice").textContent = "";
    $("feedback").textContent = "You answered " + score + " of 5 correctly.";
    $("reset").focus();
    return;
  }
  const answer = $("practice").querySelector("input:checked");
  if (!answer) {
    $("feedback").textContent = "Choose one answer first.";
    return;
  }
  const correct = +answer.value === quiz[index][2];
  if (correct) score++;
  $("feedback").textContent =
    (correct ? "Correct. " : "Review this idea. ") + quiz[index][3];
  $("practice").querySelector("fieldset").disabled = true;
  marked = true;
  $("revisit").hidden = false;
  $("revisit").onclick = () => jump(quiz[index][4], true, true);
  $("submit").textContent = index === 4 ? "See score" : "Next question";
};
ask(false);

const pathways = [
  {
    name: "Lactic acid fermentation",
    yield: "2 net ATP",
    oxygen: "No oxygen required",
    acceptor: "Pyruvate accepts electrons from NADH.",
    mechanism:
      "Glycolysis supplies ATP. Lactate formation restores NAD⁺ without a respiratory chain.",
    carbon: "2 lactate (3 carbons each). No CO₂ in this homolactic example.",
    example: "Some yogurt bacteria and human muscle cells",
    time: 77.58,
  },
  {
    name: "Alcoholic fermentation",
    yield: "2 net ATP",
    oxygen: "No oxygen required",
    acceptor: "Acetaldehyde accepts electrons from NADH.",
    mechanism:
      "Glycolysis supplies ATP. Ethanol formation restores NAD⁺ without a respiratory chain.",
    carbon: "2 ethanol (2 carbons each) and 2 CO₂ (1 carbon each).",
    example: "Baker’s yeast using standard glycolysis",
    time: 102.26,
  },
  {
    name: "Aerobic respiration",
    yield: "About 30–32 ATP",
    oxygen: "Oxygen required",
    acceptor:
      "Oxygen accepts electrons at the end of the chain and forms water.",
    mechanism:
      "Most ATP comes from a proton gradient driving ATP synthase. The estimate includes glycolysis.",
    carbon: "6 CO₂ after complete oxidation of glucose.",
    example:
      "A human cell with mitochondria. Yeast and many bacteria also respire, with different yields.",
    time: 34.12,
  },
  {
    name: "Anaerobic respiration",
    yield: "Variable ATP",
    oxygen: "No oxygen required",
    acceptor:
      "A different acceptor, such as nitrate, receives electrons from a respiratory chain.",
    mechanism:
      "A membrane electron transport chain builds a gradient that can drive ATP synthase.",
    carbon:
      "Carbon products vary. Complete oxidation of one glucose gives 6 CO₂.",
    example: "Some bacteria using nitrate in place of oxygen",
    time: 131.1,
  },
];
const pairs = {
  "01": "Same ATP yield, different carbon products. Both routes recycle NAD⁺. Only the alcoholic route shown here releases CO₂.",
  "02": "A muscle cell can use both routes. Reducing pyruvate recycles NAD⁺, while respiration uses oxygen to capture more energy per glucose.",
  "03": "Both can work without oxygen. The nitrate pathway uses an electron transport chain. The lactate pathway transfers electrons directly to pyruvate.",
  12: "Baker’s yeast can use either route. Both can release CO₂, so bubbles alone cannot tell you which route is active.",
  13: "Both can work without oxygen. Alcoholic fermentation reduces acetaldehyde. Anaerobic respiration uses a membrane chain and an alternative acceptor.",
  23: "Both use a respiratory chain. Aerobic respiration ends with oxygen. Anaerobic respiration uses a different final acceptor.",
};
const pickers = [$("pathA"), $("pathB")];
function compare(changed) {
  const other = 1 - changed;
  if (pickers[0].value === pickers[1].value)
    pickers[other].value = pickers[changed].dataset.previous;
  const ids = pickers.map((p) => (p.dataset.previous = p.value));
  $("takeaway").textContent = pairs[[...ids].sort().join("")];
  $("comparison").replaceChildren(
    ...ids.map((id) => {
      const p = pathways[id],
        item = document.createElement("article");
      item.innerHTML =
        "<h3>" +
        p.name +
        "</h3><strong>" +
        p.yield +
        "</strong><span>" +
        p.oxygen +
        "</span><dl>" +
        [
          ["Example", p.example],
          ["Final electron acceptor", p.acceptor],
          ["ATP production", p.mechanism],
          ["Carbon products", p.carbon],
        ]
          .map(([key, value]) => "<dt>" + key + "</dt><dd>" + value + "</dd>")
          .join("") +
        "</dl><button>Review " +
        p.name.toLowerCase() +
        "</button>";
      item.querySelector("button").onclick = () => jump(p.time, true, true);
      return item;
    }),
  );
}
pickers.forEach((p, i) => {
  pathways.forEach(({ name }, n) => p.add(new Option(name, n)));
  p.selectedIndex = i;
  p.onchange = () => {
    player.pause();
    experiment.pause();
    compare(i);
  };
});
compare(0);
