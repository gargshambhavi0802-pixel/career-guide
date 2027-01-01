// [name, left %, top %, size, colour, details]
const data = [
  ["Class 10", 4, 8, 19, "dark", "Aptitude test, strong and weak areas, stream suggestions, roadmap and progress graphs."],
  ["Maths", 27, 2, 12, "mid", "Class 10 test: numbers and problem solving."],
  ["Logic", 40, 28, 13, "light", "Class 10 test: patterns and reasoning."],
  ["Stats", 25, 60, 12, "dark", "Class 10 test: data and averages."],
  ["English", 5, 58, 14, "light", "Class 10 test: vocabulary, grammar and reading."],
  ["Class 12", 74, 10, 21, "dark", "No aptitude test. Pick your subjects and explore your options."],
  ["Courses", 58, 3, 13, "light", "Class 12: graduation courses such as BTech, MBBS and Law."],
  ["Entrance Tests", 59, 52, 17, "mid", "Class 12: exams such as JEE Main, NEET UG, CUET UG and CLAT, with practice links."],
  ["Colleges", 80, 62, 13, "mid", "Class 12: college suggestions are coming soon."],
  ["", 54, 38, 5, "light"], ["", 19, 42, 6, "mid"], ["", 44, 72, 7, "light"],
  ["", 94, 45, 5, "dark"], ["", 48, 5, 5, "mid"]
];

const area = document.getElementById("bubbles");
const info = document.getElementById("info");

const bubbles = data.map(([name, x, y, size, colour, text], i) => {
  const b = document.createElement("button");
  b.className = "bubble " + colour;
  b.textContent = name;
  b.style.cssText = `left:${x}%; top:${y}%; --s:${size}; animation-delay:-${i * 0.7}s`;
  if (text) b.onclick = () => info.textContent = `${name}: ${text}`;
  else { b.classList.add("deco"); b.tabIndex = -1; b.setAttribute("aria-hidden", "true"); }
  area.append(b);
  return b;
});

area.onmousemove = e => {
  const box = area.getBoundingClientRect();
  bubbles.forEach(b => {
    const dx = b.offsetLeft + b.offsetWidth / 2 - (e.clientX - box.left);
    const dy = b.offsetTop + b.offsetHeight / 2 - (e.clientY - box.top);
    const distance = Math.hypot(dx, dy) || 1;
    const push = Math.max(0, 150 - distance) * 0.2;
    b.style.transform = `translate(${dx / distance * push}px, ${dy / distance * push}px)`;
  });
};
area.onmouseleave = () => bubbles.forEach(b => b.style.transform = "");