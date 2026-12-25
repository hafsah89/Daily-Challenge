document.addEventListener("DOMContentLoaded", () => {
  const mobileToggle = document.getElementById("mobileToggle");
  const mainNav = document.getElementById("mainNav");
  const navActions = document.querySelector(".nav-actions");

  if (mobileToggle && mainNav) {
    mobileToggle.addEventListener("click", () => {
      mainNav.classList.toggle("open");
      if (navActions) navActions.classList.toggle("open");
    });
  }

  let toastTimer = null;
  function showToast(message) {
    const toast = document.getElementById("toast");
    if (!toast) return;
    toast.textContent = message;
    toast.classList.remove("hidden");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.add("hidden"), 2200);
  }

  function updateChallengeCard(card, data) {
    if (!card) return;
    const completedEl = card.querySelector(".completed-days");
    const pctEl = card.querySelector(".progress-pct");
    const streakEl = card.querySelector(".streak-value");
    const daysLeftEl = card.querySelector(".days-left");
    const barEl = card.querySelector(".progress-fill");
    const statusEl = card.querySelector("#challengeStatus");

    if (completedEl) completedEl.textContent = data.completed_days;
    if (pctEl) pctEl.textContent = `${data.progress_percent}%`;
    if (streakEl) streakEl.textContent = data.current_streak;
    if (daysLeftEl) daysLeftEl.textContent = data.days_remaining;
    if (barEl) barEl.style.width = `${data.progress_percent}%`;
    if (statusEl) {
      statusEl.textContent = data.status;
      statusEl.className = `status-pill status-${data.status.toLowerCase()}`;
    }
  }

  async function handleToggle(form, onSuccess) {
    const csrfInput = form.querySelector("[name=csrfmiddlewaretoken]");
    const body = new FormData(form);
    try {
      const response = await fetch(form.action, {
        method: "POST",
        headers: {
          "X-Requested-With": "XMLHttpRequest",
          "X-CSRFToken": csrfInput ? csrfInput.value : "",
        },
        body,
      });
      if (!response.ok) {
        form.submit();
        return;
      }
      const data = await response.json();
      if (data.ok) {
        const card = form.closest("[data-challenge-card]");
        updateChallengeCard(card, data);
        onSuccess(data);
      }
    } catch {
      form.submit();
    }
  }

  document.querySelectorAll(".js-toggle-form").forEach((form) => {
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const btn = form.querySelector("button");
      handleToggle(form, (data) => {
        if (btn) {
          if (data.is_completed) {
            btn.classList.remove("btn-soft");
            btn.classList.add("btn-emerald");
            btn.textContent = "✓ Done Today";
            showToast("Marked done for today!");
          } else {
            btn.classList.remove("btn-emerald");
            btn.classList.add("btn-soft");
            btn.textContent = "Mark Done";
            showToast("Unchecked for today");
          }
        }
      });
    });
  });

  document.querySelectorAll(".js-day-form").forEach((form) => {
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const btn = form.querySelector(".day-cell");
      const small = btn ? btn.querySelector("small") : null;
      handleToggle(form, (data) => {
        if (btn) {
          btn.classList.toggle("done", data.is_completed);
          if (small) {
            if (data.is_completed) {
              small.textContent = "✓";
            } else {
              const dayNum = data.date.split("-")[2];
              small.textContent = String(parseInt(dayNum, 10));
            }
          }
          showToast(data.is_completed ? `Completed ${data.date}` : `Unchecked ${data.date}`);
        }
      });
    });
  });
});
