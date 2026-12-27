// app.js - BISA Web: camera -> MediaPipe -> 84 numbers -> KNN
import { FilesetResolver, HandLandmarker } from
  "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@1.2.3/vision_bundle.mjs";

const get = (id) => document.getElementById(id);
const video = get("camera");
const canvas = get("canvas");
const brush = canvas.getContext("2d");

// --- Part A: hand points to 84 numbers (same as Python) ---
function toNumbers(hands) {
  const ref = hands[0][0];
  const t9 = hands[0][9];
  const scale = Math.max(Math.hypot(t9.x - ref.x, t9.y - ref.y), 1e-6);
  const numbers = [];
  for (let i = 0; i < 2; i++) {
    for (let j = 0; j < 21; j++) {
      const t = hands[i] ? hands[i][j] : null;
      numbers.push(t ? (t.x - ref.x) / scale : 0);
      numbers.push(t ? (t.y - ref.y) / scale : 0);
    }
  }
  return numbers;
}

// --- Part B: KNN, the 5 closest examples vote ---
function distance(a, b) {
  let total = 0;
  for (let i = 0; i < a.length; i++) total += (a[i] - b[i]) ** 2;
  return total;
}

function guess(numbers) {
  const list = model.data.map((example, i) => ({ letter: model.label[i], d: distance(example, numbers) }));
  list.sort((a, b) => a.d - b.d);
  const votes = {};
  for (const t of list.slice(0, model.k)) votes[t.letter] = (votes[t.letter] || 0) + 1;
  const letter = Object.keys(votes).reduce((a, b) => (votes[a] >= votes[b] ? a : b));
  return { letter, confidence: votes[letter] / model.k };
}

// --- Part C: steady result, 7 of the last 10 guesses must agree ---
let history = [];
function stabilize(letter) {
  history.push(letter);
  if (history.length > 10) history.shift();
  const counts = {};
  for (const h of history) counts[h] = (counts[h] || 0) + 1;
  const top = Object.keys(counts).reduce((a, b) => (counts[a] >= counts[b] ? a : b));
  return counts[top] >= 7 ? top : null;
}

// --- Part D: choose BISINDO or SIBI ---
const SET = { A: ["A", "B", "C", "D", "E"], B: ["F", "G", "H", "I", "K"] };
const choice = new URLSearchParams(location.search).get("set");  // ?set=A or ?set=B
let model, language, letters;
let index = 0, score = 0, correctStreak = 0;

async function chooseLanguage(name) {
  model = await (await fetch(`model_${name}.json`)).json();
  language = name;
  letters = SET[choice] || [...new Set(model.label)].sort();
  index = 0; score = 0; history = [];
  get("score").textContent = score;
  get("bisindo").className = name === "bisindo" ? "active" : "";
  get("sibi").className = name === "sibi" ? "active" : "";
  showTarget();
}

// --- Part E: tutor mode ---
function showTarget() {
  const letter = letters[index];
  correctStreak = 0;
  get("target").textContent = letter;
  get("ref").src = `photos_${language}/${letter}.jpg`;
  get("feedback").textContent = "Hold your sign...";
}

function nextLetter() {
  index = (index + 1) % letters.length;
  showTarget();
}

function check(stable) {
  const feedback = get("feedback");
  if (feedback.textContent === "Correct!") return;  // waiting for the next letter
  if (stable === letters[index]) {
    correctStreak++;
    if (correctStreak === 15) {
      feedback.textContent = "Correct!";
      score++;
      get("score").textContent = score;
      setTimeout(() => { if (feedback.textContent === "Correct!") nextLetter(); }, 1000);
    }
  } else {
    correctStreak = 0;
    feedback.textContent = stable ? "Try again" : "Hold your sign...";
  }
}

// --- Part F: look at the camera again and again ---
let detector;
function drawCamera() {  // always 640 x 480, same as Python
  const w = Math.min(video.videoWidth, video.videoHeight * 4 / 3);
  const h = Math.min(video.videoHeight, video.videoWidth * 3 / 4);
  const left = (video.videoWidth - w) / 2, top = (video.videoHeight - h) / 2;
  brush.drawImage(video, left, top, w, h, 0, 0, canvas.width, canvas.height);
}

function drawPoints(hands) {
  brush.fillStyle = "lime";
  for (const hand of hands) {
    for (const p of hand) {
      brush.beginPath();
      brush.arc(p.x * canvas.width, p.y * canvas.height, 5, 0, 2 * Math.PI);
      brush.fill();
    }
  }
}

function loop() {
  drawCamera();
  const result = detector.detectForVideo(canvas, performance.now());
  drawPoints(result.landmarks);
  get("info").textContent = `Hands found: ${result.landmarks.length}`;
  if (result.landmarks.length > 0) {
    const hands = result.landmarks
      .map((t) => t.map((p) => ({ x: 1 - p.x, y: p.y })))  // mirror, same as Python
      .sort((a, b) => a[0].x - b[0].x);
    const { letter, confidence } = guess(toNumbers(hands));
    const stable = stabilize(confidence >= 0.6 ? letter : "?");  // "?" = BISA is not sure
    get("guess").textContent = stable ? `${stable} (${Math.round(confidence * 100)}%)` : "...";
    check(stable);
  } else {
    get("guess").textContent = "-";
  }
  requestAnimationFrame(loop);
}

// --- Part G: start everything ---
async function start() {
  await chooseLanguage("bisindo");
  get("bisindo").onclick = () => chooseLanguage("bisindo");
  get("sibi").onclick = () => chooseLanguage("sibi");
  get("skip").onclick = nextLetter;
  const files = await FilesetResolver.forVisionTasks(
    "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@1.2.3/wasm");
  detector = await HandLandmarker.createFromOptions(files, {
    baseOptions: { modelAssetPath: "hand_landmarker.task" },
    runningMode: "VIDEO", numHands: 2,
    minHandDetectionConfidence: 0.3, minHandPresenceConfidence: 0.3 });
  get("info").textContent = "Please allow the camera.";
  video.srcObject = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 } });
  await new Promise((ready) => (video.onloadeddata = ready));
  loop();
}
const showProblem = (message) => (get("info").textContent = "Problem: " + message);
window.onerror = showProblem;
start().catch((error) => showProblem(error.message));
