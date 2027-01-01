import * as THREE from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

// [name, size, ball colour, details]
const data = [
  ["Class 10", 1.5, "#743F24", "Aptitude test, strong and weak areas, stream suggestions, roadmap and progress graphs."],
  ["Class 12", 1.5, "#743F24", "No aptitude test. Pick your subjects and explore your options."],
  ["Maths", 1, "#F5E9DC", "Class 10 test: numbers and problem solving."],
  ["Logic", 1, "#B67942", "Class 10 test: patterns and reasoning."],
  ["Stats", 1, "#F5E9DC", "Class 10 test: data and averages."],
  ["English", 1.05, "#9C5E2B", "Class 10 test: vocabulary, grammar and reading."],
  ["Courses", 1.15, "#F5E9DC", "Class 12: graduation courses such as BTech, MBBS and Law."],
  ["Exams", 1.15, "#C39063", "Class 12: JEE Main, NEET UG, CUET UG and CLAT, with practice links."],
  ["Colleges", 1.15, "#F5E9DC", "Class 12: college suggestions are coming soon."],
  ["", 0.6, "#C39063"], ["", 0.5, "#854C27"], ["", 0.65, "#F5E9DC"], ["", 0.5, "#B67942"]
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

const mouse = new THREE.Vector2(9, 9);
const ray = new THREE.Raycaster();
const plane = new THREE.Plane(new THREE.Vector3(0, 0, 1), 0);
const point = new THREE.Vector3();
const gap = new THREE.Vector3();

function aim(e) {
  const box = area.getBoundingClientRect();
  mouse.set((e.clientX - box.left) / box.width * 2 - 1, 1 - (e.clientY - box.top) / box.height * 2);
}
area.onpointermove = aim;
area.onpointerleave = () => mouse.set(9, 9);
area.onclick = e => {
  aim(e);
  ray.setFromCamera(mouse, camera);
  const hit = ray.intersectObjects(balls)[0];
  if (hit && hit.object.userData.text)
    info.textContent = `${hit.object.userData.name}: ${hit.object.userData.text}`;
};

function resize() {
  const w = area.clientWidth, h = area.clientHeight;
  renderer.setSize(w, h);
  camera.aspect = w / h;
  camera.position.z = Math.max(18, 22 / camera.aspect);
  camera.updateProjectionMatrix();
}
addEventListener("resize", resize);
resize();

renderer.setAnimationLoop(time => {
  ray.setFromCamera(mouse, camera);
  ray.ray.intersectPlane(plane, point);

  balls.forEach((ball, i) => {
    const { r, speed, phase } = ball.userData;
    const p = ball.position;
    speed.x -= p.x * 0.0006;
    speed.y -= p.y * 0.0015;
    speed.z -= p.z * 0.004;

    gap.subVectors(p, point);
    const near = r + 1.5 - gap.length();
    if (near > 0) speed.addScaledVector(gap.normalize(), near * 0.02);

    for (let j = i + 1; j < balls.length; j++) {
      const other = balls[j];
      gap.subVectors(p, other.position);
      const overlap = r + other.userData.r - gap.length();
      if (overlap > 0) {
        gap.normalize();
        p.addScaledVector(gap, overlap / 2);
        other.position.addScaledVector(gap, -overlap / 2);
        speed.addScaledVector(gap, overlap * 0.04);
        other.userData.speed.addScaledVector(gap, -overlap * 0.04);
      }
    }
    speed.multiplyScalar(0.94);
    p.add(speed);
    ball.rotation.x = Math.sin(time / 1500 + phase) * 0.25;
    ball.rotation.y = Math.sin(time / 1900 + phase) * 0.5;
  });
  renderer.render(scene, camera);
});