// ChatGPT adapted the original browser checklist. Keep the old key so earlier answers carry over.
// https://developer.mozilla.org/en-US/docs/Web/API/Window/localStorage
const storageKey = "before-you-proceed-v1";
const notice = document.getElementById("storage-notice");
const reset = document.getElementById("reset-form");

if (!navigator.cookieEnabled) notice.hidden = false;

function restoreProgress() {
  try {
    const progress = JSON.parse(localStorage.getItem(storageKey) || "{}");
    const result = document.getElementById("result");
    if (result) {
      progress[result.dataset.step] = {
        action: result.dataset.action,
        collected: result.dataset.collected
      };
      localStorage.setItem(storageKey, JSON.stringify(progress));
    }

    const form = document.querySelector("form[data-step]");
    if (form) {
      const saved = progress[form.dataset.step];
      form.elements.action.value = saved ? saved.action : "Unsure";
      form.elements.collected.value = saved ? saved.collected : "Unsure";
    }

    const status = document.querySelector(".saved");
    if (status && progress[status.dataset.step]) {
      const done = progress[status.dataset.step].collected === "Yes";
      status.hidden = false;
      status.textContent = done ? "✓ Marked complete this run" : "Saved • Check still open";
    }
  } catch {
    notice.hidden = false;
  }
}

if (reset) {
  let hasChecks = false;
  try {
    hasChecks = Boolean(localStorage.getItem(storageKey));
  } catch {
    notice.hidden = false;
  }
  document.getElementById("reset").hidden = reset.dataset.start === "1" && reset.dataset.notes === "0" && !hasChecks;
  reset.addEventListener("submit", function (event) {
    if (!confirm("Clear all discoveries and saved answers in this planner?")) {
      event.preventDefault();
      return;
    }
    try {
      localStorage.removeItem(storageKey);
    } catch {
      event.preventDefault();
      notice.hidden = false;
    }
  });
}

restoreProgress();
window.addEventListener("pageshow", function (event) {
  // Recheck the current route after back navigation without submitting a form again.
  if (event.persisted) window.location.replace(window.location.pathname + window.location.search);
});
