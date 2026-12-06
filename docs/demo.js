// The page's window behaves like the app's: drop a video (or choose one), or drag "Try a length", and the queue says
// what SendToDiscord would make of it at the chosen limit. Everything stays in the browser: a dropped file is only
// opened locally to read its length. Text goes in with textContent, never as HTML.
import { plan } from "./plan.js";

const win = document.getElementById("win");
const zone = document.getElementById("zone");
const queue = document.getElementById("queue");
const pick = document.getElementById("pick");
const length = document.getElementById("length");
const tried = document.getElementById("tried");
const LIMITS = { 19: "20 MB", 48: "50 MB", 480: "500 MB" };
const dropped = []; // { name, seconds, status } for each video given to the page

const limit = () => Number(document.querySelector('input[name="limit"]:checked').value);

function clock(seconds) {
  const s = Math.round(seconds);
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const rest = String(s % 60).padStart(2, "0");
  return h ? `${h}:${String(m).padStart(2, "0")}:${rest}` : `${m}:${rest}`;
}

// What the app would pick, in words: the picture first, the bitrate only as a detail.
function verdict(seconds) {
  const p = plan(Math.floor(seconds * 100), limit());
  const picture = p.maxHeight === 1080 && p.fps === 60 ? "stays 1080p at 60 fps" : `becomes ${p.maxHeight}p at ${p.fps} fps`;
  return { p, picture, warn: p.tooLong };
}

function updateTried() {
  const seconds = Number(length.value);
  const { picture, warn } = verdict(seconds);
  tried.textContent = `A ${clock(seconds)} video ${picture}` + (warn ? ", and the quality will be low" : "");
  tried.className = warn ? "status warn" : "status";
}

function rowFor(item) {
  const li = document.createElement("li");
  li.className = "row new";
  const text = document.createElement("span");
  text.className = "text";
  const name = document.createElement("span");
  name.className = "name";
  name.textContent = item.name;
  name.title = item.name;
  const status = document.createElement("span");
  status.className = "status";
  text.append(name, status);
  li.append(text);
  item.status = status;
  return li;
}

function describe(item) {
  if (item.seconds == null) {
    item.status.textContent = "Your browser cannot read this file's length. The app reads more formats than browsers do.";
    item.status.className = "status warn";
    return;
  }
  const { p, picture, warn } = verdict(item.seconds);
  item.status.textContent =
    `${clock(item.seconds)} · ${picture} · fits in ${LIMITS[limit()]}` +
    (warn ? " · quality will be low" : ` · ${p.videoKbps.toLocaleString("en")} kbps video`);
  item.status.className = warn ? "status warn" : "status ok";
}

// The browser reads the length from the file's own metadata, locally (blob: URL), then lets the file go.
function readLength(file) {
  return new Promise((resolve) => {
    const video = document.createElement("video");
    const url = URL.createObjectURL(file);
    const done = (seconds) => {
      URL.revokeObjectURL(url);
      video.removeAttribute("src");
      resolve(seconds);
    };
    video.preload = "metadata";
    video.onloadedmetadata = () => done(Number.isFinite(video.duration) ? video.duration : null);
    video.onerror = () => done(null);
    video.src = url;
  });
}

async function add(files) {
  for (const file of files) {
    const item = { name: file.name, seconds: undefined };
    const li = rowFor(item);
    item.status.textContent = "Reading the length…";
    queue.prepend(li);
    dropped.push(item);
    item.seconds = await readLength(file);
    describe(item);
  }
}

// Drop anywhere on the window, as in the app.
let depth = 0;
win.addEventListener("dragenter", (e) => {
  if (![...e.dataTransfer.types].includes("Files")) return;
  e.preventDefault();
  depth += 1;
  zone.classList.add("over");
});
win.addEventListener("dragover", (e) => {
  if ([...e.dataTransfer.types].includes("Files")) e.preventDefault();
});
win.addEventListener("dragleave", () => {
  depth = Math.max(0, depth - 1);
  if (!depth) zone.classList.remove("over");
});
win.addEventListener("drop", (e) => {
  e.preventDefault();
  depth = 0;
  zone.classList.remove("over");
  add([...e.dataTransfer.files]);
});
// Outside the window, a dropped file must not navigate away from the page.
window.addEventListener("dragover", (e) => e.preventDefault());
window.addEventListener("drop", (e) => e.preventDefault());

pick.addEventListener("change", () => {
  add([...pick.files]);
  pick.value = "";
});
length.addEventListener("input", updateTried);
document.querySelectorAll('input[name="limit"]').forEach((r) =>
  r.addEventListener("change", () => {
    updateTried();
    dropped.filter((item) => item.seconds !== undefined).forEach(describe);
  }),
);
updateTried();
