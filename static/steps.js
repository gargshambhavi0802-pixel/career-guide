const steps = document.getElementById("steps");
const items = steps.querySelectorAll("li");

new IntersectionObserver((entries, watcher) => {
  if (!entries[0].isIntersecting) return;
  steps.classList.add("show");
  items.forEach((item, i) => setTimeout(() => item.classList.add("on"), 600 + i * 300));
  watcher.disconnect();
}, { threshold: 0.4 }).observe(steps.querySelector(".boards"));