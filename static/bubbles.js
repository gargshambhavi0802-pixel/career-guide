import * as THREE from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

// [name, size, ball colour, details]
const data = [
    ["Career", 1.7, "#854C27", "Explore your strengths, courses and exams to plan your career."],
  ["Class 10", 1.5, "#743F24", "Aptitude test, strong and weak areas, stream suggestions, roadmap and progress graphs."],
  ["Class 12", 1.5, "#743F24", "No aptitude test. Pick your subjects and explore your options."],
  ["Maths", 1, "#F5E9DC", "Class 10 test: numbers and problem solving."],
  ["Logic", 1, "#B67942", "Class 10 test: patterns and reasoning."],
  ["Stats", 1, "#F5E9DC", "Class 10 test: data and averages."],
  ["English", 1.05, "#9C5E2B", "Class 10 test: vocabulary, grammar and reading."],
  ["Courses", 1.15, "#F5E9DC", "Class 12: graduation courses such as BTech, MBBS and Law."],
  ["Exams", 1.15, "#C39063", "Class 12: JEE Main, NEET UG, CUET UG and CLAT, with practice links."],
  ["Colleges", 1.15, "#F5E9DC", "Class 12: college suggestions are coming soon."],
  ["", 0.6, "#C39063"], ["", 0.5, "#854C27"], ["", 0.65, "#F5E9DC"], ["", 0.5, "#B67942"],
    ...["Physics", "Chemistry", "Biology", "Economics", "Accounts", "History", "Psychology"].map((name, i) =>
    [name, 0.9, ["#9C5E2B", "#F5E9DC", "#B67942"][i % 3], "A subject in Class 11 and 12."]),
  ...["BTech", "MBBS", "BBA", "BCom", "Law", "Design", "BSc", "BA"].map((name, i) =>
    [name, 0.95, ["#C39063", "#854C27", "#F5E9DC"][i % 3], "A course you can explore after Class 12."]),
  ...[0.4, 0.6, 0.5, 0.7, 0.45, 0.55, 0.4, 0.65].map((size, i) =>
    ["", size, ["#C39063", "#854C27", "#F5E9DC", "#B67942"][i % 4]])
];

const area = document.getElementById("bubbles");
const info = document.getElementById("info");
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(35, 1, 0.1, 100);
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
area.append(renderer.domElement);

scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment()).texture;
const light = new THREE.DirectionalLight("white", 1.5);
light.position.set(-4, 6, 8);
scene.add(light);

function skin(name, colour) {
  const canvas = document.createElement("canvas");
  canvas.width = 1024;
  canvas.height = 512;
  const pen = canvas.getContext("2d");
  pen.fillStyle = colour;
  pen.fillRect(0, 0, 1024, 512);
  pen.fillStyle = ["#F5E9DC", "#C39063", "#B67942"].includes(colour) ? "#3b1f10" : "white";
  pen.font = "bold 76px Segoe UI, sans-serif";
  pen.textAlign = "center";
  pen.textBaseline = "middle";
  pen.fillText(name, 256, 256, 330);
  pen.fillText(name, 768, 256, 330);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  return texture;
}

const balls = data.map(([name, r, colour, text]) => {
  const mesh = new THREE.Mesh(
    new THREE.SphereGeometry(r, 64, 64),
    new THREE.MeshPhysicalMaterial({ map: skin(name, colour), roughness: 0.25, clearcoat: 1, envMapIntensity: 0.6 }));
  mesh.position.set((Math.random() - 0.5) * 14, (Math.random() - 0.5) * 8, Math.random() - 0.5);
  mesh.userData = { r, name, text, speed: new THREE.Vector3(), phase: Math.random() * 6 };
  scene.add(mesh);
  return mesh;
});

const mouse = new THREE.Vector2();
const ray = new THREE.Raycaster();
const gap = new THREE.Vector3();
let hovered = null;

function ballAt(e) {
  const box = renderer.domElement.getBoundingClientRect();
  mouse.set((e.clientX - box.left) / box.width * 2 - 1, 1 - (e.clientY - box.top) / box.height * 2);
  ray.setFromCamera(mouse, camera);
  const hit = ray.intersectObjects(balls)[0];
  return hit && hit.object.userData.text ? hit.object : null;
}

area.onpointermove = e => {
  hovered = ballAt(e);
  area.style.cursor = hovered ? "pointer" : "default";
};
area.onpointerleave = () => hovered = null;
area.onclick = e => {
  const ball = ballAt(e);
  if (ball) info.textContent = `${ball.userData.name}: ${ball.userData.text}`;
};

function resize() {
  const w = area.clientWidth, h = area.clientHeight;
  renderer.setSize(w, h);
  camera.aspect = w / h;
  camera.position.z = Math.max(21, 28 / camera.aspect);
  camera.updateProjectionMatrix();
}
addEventListener("resize", resize);
resize();

renderer.setAnimationLoop(time => {
  const halfHeight = Math.tan(camera.fov * Math.PI / 360) * camera.position.z;
  const halfWidth = halfHeight * camera.aspect;

  balls.forEach((ball, i) => {
    const { r, speed, phase } = ball.userData;
    const p = ball.position;
    speed.x -= p.x * 0.0004;
    speed.y -= p.y * 0.001;
    speed.z -= p.z * 0.003;

    // scatter away from the ball under the mouse
    if (hovered && ball !== hovered) {
      gap.subVectors(p, hovered.position);
      const near = 7 - gap.length();
      if (near > 0) speed.addScaledVector(gap.normalize(), near * 0.012);
    }

    for (let j = i + 1; j < balls.length; j++) {
      const other = balls[j];
      gap.subVectors(p, other.position);
      const overlap = r + other.userData.r - gap.length();
      if (overlap > 0) {
        gap.normalize();
        p.addScaledVector(gap, overlap * 0.25);
        other.position.addScaledVector(gap, -overlap * 0.25);
      }
    }

    speed.multiplyScalar(0.85);
    if (ball === hovered) speed.set(0, 0, 0);
    p.add(speed);

    // keep every ball inside the box
    p.x = THREE.MathUtils.clamp(p.x, r - halfWidth, halfWidth - r);
    p.y = THREE.MathUtils.clamp(p.y, r - halfHeight, halfHeight - r);

    ball.scale.setScalar(ball === hovered ? 1.1 : 1);
    ball.rotation.x = Math.sin(time / 2500 + phase) * 0.15;
    ball.rotation.y = Math.sin(time / 3000 + phase) * 0.35;
  });
  renderer.render(scene, camera);
});