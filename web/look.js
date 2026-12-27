// look.js - gives the feedback box its color. It only reads the words, it never changes them.
const box = document.getElementById("feedback");
const looks = {
  "Correct!": "correct",
  "Try again": "try-again",
  "Hold your sign...": "hold",
};
let lastText = null;

function updateLook() {
  const text = box.textContent;
  if (text === lastText) return;  // app.js writes the same words many times per second
  lastText = text;
  box.className = looks[text] || "";
}

new MutationObserver(updateLook).observe(box, { childList: true, characterData: true, subtree: true });
updateLook();
