const slides = document.querySelectorAll(".slide");
const boxes = document.querySelectorAll(".box");
let current = 0;

function show(i) {
  slides[current].hidden = true;
  boxes[current].classList.remove("current");
  current = i;
  slides[i].hidden = false;
  boxes[i].classList.add("current");
  document.getElementById("prev").disabled = i === 0;
  document.getElementById("next").disabled = i === slides.length - 1;
}

boxes.forEach((box, i) => box.onclick = () => show(i));
document.getElementById("prev").onclick = () => show(current - 1);
document.getElementById("next").onclick = () => show(current + 1);
show(0);