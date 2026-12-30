const form = document.getElementById("test");
const slides = document.querySelectorAll(".slide");
const boxes = document.querySelectorAll(".box");
const prev = document.getElementById("prev");
const next = document.getElementById("next");
let current = 0;

function show(i) {
  slides[current].hidden = true;
  boxes[current].classList.remove("current");
  current = i;
  slides[i].hidden = false;
  boxes[i].classList.add("current");
  prev.disabled = i === 0;
  next.disabled = i === slides.length - 1;
}

function colour() {
  slides.forEach((slide, i) => {
    const answered = [...slide.querySelectorAll("input:not(.review)")]
      .some(x => x.type === "radio" ? x.checked : x.value.trim() !== "");
    const review = slide.querySelector(".review").checked;
    boxes[i].classList.toggle("review-box", review);
    boxes[i].classList.toggle("done", answered && !review);
  });
}

boxes.forEach((box, i) => box.onclick = () => show(i));
prev.onclick = () => show(current - 1);
next.onclick = () => show(current + 1);
form.addEventListener("input", colour);
form.addEventListener("keydown", e => { if (e.key === "Enter") e.preventDefault(); });
document.getElementById("finish").onclick = e => {
  if (!confirm("Submit the test?")) e.preventDefault();
};

const end = Date.now() + 90 * 60 * 1000;
function tick() {
  const left = Math.max(0, Math.round((end - Date.now()) / 1000));
  document.getElementById("hours").textContent = Math.floor(left / 3600);
  document.getElementById("minutes").textContent = Math.floor(left / 60) % 60;
  document.getElementById("seconds").textContent = left % 60;
  if (left === 0) {
    clearInterval(clock);
    form.submit();
  }
}
const clock = setInterval(tick, 1000);
tick();
show(0);