const attempts = JSON.parse(document.getElementById("data").textContent);
const latest = attempts[attempts.length - 1].scores;
const sections = Object.keys(latest);
const colours = ["#4f46e5", "#16a34a", "#f59e0b", "#db2777"];
const options = { scales: { y: { min: 0, max: 100 } } };

new Chart(document.getElementById("latest"), {
  type: "bar",
  data: {
    labels: sections,
    datasets: [{ label: "Score (%)", data: Object.values(latest), backgroundColor: colours }]
  },
  options: options
});

new Chart(document.getElementById("progress"), {
  type: "line",
  data: {
    labels: attempts.map((a, i) => `Test ${i + 1}`),
    datasets: sections.map((section, i) => ({
      label: section,
      data: attempts.map(a => a.scores[section]),
      borderColor: colours[i],
      backgroundColor: colours[i]
    }))
  },
  options: options
});