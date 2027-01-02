history.scrollRestoration = "manual";
window.scrollTo(0, 0);
const steps = document.getElementById("steps");
const boards = steps.querySelector(".boards");
const items = steps.querySelectorAll("li");

function reveal() {
  const scrolled = window.scrollY > 80;
  const inView = boards.getBoundingClientRect().top < window.innerHeight * 0.6;
  if (!scrolled || !inView) return;

  steps.classList.add("show");
  items.forEach((item, i) => setTimeout(() => item.classList.add("on"), 600 + i * 300));
  window.removeEventListener("scroll", reveal);
}

window.addEventListener("scroll", reveal);