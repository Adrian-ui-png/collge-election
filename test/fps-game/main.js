import * as THREE from 'https://unpkg.com/three@0.152.0/build/three.module.js';
import { PointerLockControls } from 'https://unpkg.com/three@0.152.0/examples/jsm/controls/PointerLockControls.js';

// Simple FPS demo
const container = document.getElementById('container');

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x88aaff);

const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
camera.position.set(0, 1.6, 5);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
container.appendChild(renderer.domElement);

// Lights
const hemi = new THREE.HemisphereLight(0xffffff, 0x444444, 1.0);
hemi.position.set(0, 50, 0);
scene.add(hemi);
const dir = new THREE.DirectionalLight(0xffffff, 0.6);
dir.position.set(-3, 10, -10);
scene.add(dir);

// Floor
const floorMat = new THREE.MeshStandardMaterial({ color: 0x556655 });
const floor = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), floorMat);
floor.rotation.x = -Math.PI / 2;
scene.add(floor);

// Obstacles
const obstacles = [];
function createObstacles(){
  const boxMat = new THREE.MeshStandardMaterial({ color: 0x3333aa });
  for(let i=0;i<12;i++){
    const w = 1 + Math.random()*3;
    const h = 1 + Math.random()*3;
    const d = 1 + Math.random()*3;
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(w,h,d), boxMat);
    mesh.position.set((Math.random()-0.5)*60, h/2, (Math.random()-0.5)*60);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    scene.add(mesh);
    obstacles.push(mesh);
  }
}
createObstacles();

// Simple player state
const player = {
  health: 100,
  speed: 10,
  height: 1.6,
  canShoot: true,
  weapons: [
    { name: 'Pistol', damage: 35, fireRate: 400, auto:false },
    { name: 'Rifle', damage: 8, fireRate: 100, auto:true }
  ],
  currentWeapon: 0
};

// HUD
const healthEl = document.getElementById('health');
const weaponEl = document.getElementById('weapon');
function updateHUD(){
  healthEl.textContent = `Health: ${Math.max(0, Math.floor(player.health))}`;
  weaponEl.textContent = `Weapon: ${player.weapons[player.currentWeapon].name}`;
}
updateHUD();

// Controls
const controls = new PointerLockControls(camera, document.body);

const instructions = document.getElementById('instructions');
instructions.addEventListener('click', () => {
  controls.lock();
});

controls.addEventListener('lock', () => {
  document.body.classList.add('locked');
});
controls.addEventListener('unlock', () => {
  document.body.classList.remove('locked');
});

scene.add(controls.getObject());

// Movement flags
const move = { forward:false, back:false, left:false, right:false };
const velocity = new THREE.Vector3();

document.addEventListener('keydown', (e)=>{
  if(e.code === 'KeyW') move.forward = true;
  if(e.code === 'KeyS') move.back = true;
  if(e.code === 'KeyA') move.left = true;
  if(e.code === 'KeyD') move.right = true;
  if(e.code === 'Digit1') { player.currentWeapon = 0; updateHUD(); }
  if(e.code === 'Digit2') { player.currentWeapon = 1; updateHUD(); }
});
document.addEventListener('keyup', (e)=>{
  if(e.code === 'KeyW') move.forward = false;
  if(e.code === 'KeyS') move.back = false;
  if(e.code === 'KeyA') move.left = false;
  if(e.code === 'KeyD') move.right = false;
});

// Shooting
let firing = false;
let lastShotTime = 0;

function shootOnce(){
  const now = performance.now();
  const weapon = player.weapons[player.currentWeapon];
  if(now - lastShotTime < weapon.fireRate) return;
  lastShotTime = now;

  // Raycast from camera
  const origin = camera.getWorldPosition(new THREE.Vector3());
  const dir = new THREE.Vector3(0,0,-1).applyQuaternion(camera.quaternion).normalize();
  const ray = new THREE.Raycaster(origin, dir, 0, 100);

  // check bots
  const hit = ray.intersectObjects(bots.map(b=>b.mesh));
  if(hit.length>0){
    const first = hit[0];
    const bot = bots.find(b => b.mesh === first.object);
    if(bot){
      bot.health -= weapon.damage;
      // small hit effect: scale
      bot.mesh.scale.set(1.2,1.2,1.2);
      setTimeout(()=>bot.mesh.scale.set(1,1,1),80);
      if(bot.health<=0){
        scene.remove(bot.mesh);
        bots = bots.filter(b=>b!==bot);
      }
    }
  }

  // muzzle flash or trace (visual)
  const lineMat = new THREE.LineBasicMaterial({ color:0xffff99 });
  const points = [ origin, origin.clone().add(dir.clone().multiplyScalar(50)) ];
  const geom = new THREE.BufferGeometry().setFromPoints(points);
  const line = new THREE.Line(geom, lineMat);
  scene.add(line);
  setTimeout(()=>scene.remove(line),80);
}

// Mouse handlers for auto/fire hold
renderer.domElement.addEventListener('pointerdown', (e)=>{
  if(e.button === 0 && controls.isLocked){
    firing = true;
    // fire immediately
    shootOnce();
  }
});
renderer.domElement.addEventListener('pointerup', (e)=>{
  if(e.button === 0) firing = false;
});

// Bots
let bots = [];
function spawnBot(position){
  const mat = new THREE.MeshStandardMaterial({ color:0xff4444 });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(0.6, 12, 12), mat);
  mesh.position.copy(position);
  mesh.position.y = 0.6;
  scene.add(mesh);
  const bot = { mesh, speed: 1 + Math.random()*1.4, health: 60 + Math.random()*40, lastShot: performance.now() + Math.random()*2000 };
  bots.push(bot);
}

function spawnBotsArea(count){
  for(let i=0;i<count;i++){
    const x = (Math.random()-0.5)*80;
    const z = (Math.random()-0.5)*80;
    spawnBot(new THREE.Vector3(x,0,z));
  }
}
spawnBotsArea(6);

// Game loop
const clock = new THREE.Clock();

function animate(){
  requestAnimationFrame(animate);
  const delta = clock.getDelta();

  // Movement
  if(controls.isLocked){
    const dir = new THREE.Vector3();
    if(move.forward) dir.z -= 1;
    if(move.back) dir.z += 1;
    if(move.left) dir.x -= 1;
    if(move.right) dir.x += 1;
    if(dir.lengthSq()>0) dir.normalize();

    // transform by camera yaw
    const yaw = controls.getObject().rotation.y;
    const moveVec = new THREE.Vector3(dir.x, 0, dir.z).applyAxisAngle(new THREE.Vector3(0,1,0), yaw);
    controls.getObject().position.add(moveVec.multiplyScalar(player.speed * delta));
    // keep camera height
    controls.getObject().position.y = player.height;
  }

  // Auto-fire handling
  if(firing && controls.isLocked){
    const weapon = player.weapons[player.currentWeapon];
    if(weapon.auto) shootOnce();
  }

  // Bots behavior
  const playerPos = controls.getObject().position.clone();
  bots.forEach(bot => {
    // move toward player
    const dir = playerPos.clone().sub(bot.mesh.position);
    dir.y = 0;
    const dist = dir.length();
    if(dist > 1.2){
      dir.normalize();
      bot.mesh.position.add(dir.multiplyScalar(bot.speed * delta));
    }
    // face player
    bot.mesh.lookAt(playerPos.x, bot.mesh.position.y, playerPos.z);

    // simple shooting every few seconds when has line-of-sight
    const now = performance.now();
    if(now - bot.lastShot > 1200 + Math.random()*1600){
      bot.lastShot = now;
      // raycast to player
      const from = bot.mesh.position.clone();
      from.y = 0.6;
      const to = playerPos.clone(); to.y = player.height;
      const dirToPlayer = to.clone().sub(from).normalize();
      const ray = new THREE.Raycaster(from, dirToPlayer, 0, 200);
      // check if any obstacle blocks
      const hits = ray.intersectObjects(obstacles, true);
      const hitPlayerDistance = from.distanceTo(to);
      if(hits.length === 0 || hits[0].distance > hitPlayerDistance){
        // hit player
        player.health -= 6 + Math.random()*9;
        updateHUD();
        // small flash: scale player camera (simulate hit)
        // if player dead -> respawn health
        if(player.health <= 0){
          player.health = 100;
          // reposition player a bit
          controls.getObject().position.set(0, player.height, 5);
          updateHUD();
        }
      }
    }
  });

  renderer.render(scene, camera);
}

animate();

// spawn more bots periodically
setInterval(()=>{
  spawnBotsArea(1);
}, 8000);

// Resize
window.addEventListener('resize', ()=>{
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// Small note: camera is attached to controls.getObject(), ensure starting location
controls.getObject().position.set(0, player.height, 5);
updateHUD();
