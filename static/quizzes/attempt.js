const form = document.querySelector("[data-quiz-form]");
const progressSection = document.querySelector("[data-quiz-progress]");
const progressBar = progressSection.querySelector("progress");
const answeredCount = progressSection.querySelector("[data-answered]");

function updateProgress() {
    const answered = form.querySelectorAll('input[type="radio"]:checked').length;
    progressBar.value = answered;
    answeredCount.textContent = answered;
}

form.addEventListener("change", updateProgress);
window.addEventListener("pageshow", updateProgress);
updateProgress();
progressSection.hidden = false;
