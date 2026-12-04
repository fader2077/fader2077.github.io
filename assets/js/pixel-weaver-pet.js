// Pixel Weaver Q is the optional frame-animated sprite pet.
const CELL_WIDTH = 192;
const CELL_HEIGHT = 208;
const animations = {
  idle: { row: 0, frames: 7, ms: 210, loop: true },
  right: { row: 1, frames: 8, ms: 125, loop: true },
  left: { row: 2, frames: 8, ms: 125, loop: true },
  wave: { row: 3, frames: 4, ms: 190 },
  jump: { row: 4, frames: 5, ms: 150 },
  react: { row: 5, frames: 8, ms: 180 },
  wait: { row: 6, frames: 6, ms: 230 },
  work: { row: 7, frames: 6, ms: 170 },
  review: { row: 8, frames: 6, ms: 200 },
  look: { row: 9, frames: 8, ms: 125 },
  lookBack: { row: 10, frames: 8, ms: 125 },
};
const imageURL = new URL('../img/pixel-weaver/spritesheet.webp', import.meta.url).href;
let generation = 0;
let sprite;
let pet;
let canvas;
let context;
let timer;
let motionEnabled = true;
let animation = 'idle';
let frame = 0;
let lastFrame = 0;
let nextAmbient = 0;
let travelUntil = 0;

function paint() {
  if (!context || !sprite) return;
  canvas.dataset.action = animation;
  canvas.dataset.frame = String(frame);
  pet.dataset.action = animation;
  context.clearRect(0, 0, CELL_WIDTH, CELL_HEIGHT);
  context.drawImage(sprite, frame * CELL_WIDTH, animations[animation].row * CELL_HEIGHT,
    CELL_WIDTH, CELL_HEIGHT, 0, 0, CELL_WIDTH, CELL_HEIGHT);
}
function play(name) {
  animation = name;
  frame = 0;
  lastFrame = performance.now();
  if (name === 'idle') nextAmbient = lastFrame + 6500 + Math.random() * 4500;
  paint();
}
function respond(name) {
  if (!motionEnabled) return;
  if (pet && (animation === 'left' || animation === 'right')) {
    const current = pet.getBoundingClientRect().left;
    pet.style.transition = 'none';
    pet.style.left = current + 'px';
    travelUntil = 0;
  }
  play(name);
}
export function performPixelWeaverAction(action) {
  const name = { wave: 'wave', jump: 'jump', think: 'review', work: 'work', react: 'react', look: 'look' }[action];
  if (name) respond(name);
}
function trackPointer(event) {
  if (!motionEnabled || !pet) return;
  const rect = pet.getBoundingClientRect();
  const angle = (Math.atan2(event.clientY - rect.top - rect.height / 2, event.clientX - rect.left - rect.width / 2) * 180 / Math.PI + 360) % 360;
  const direction = Math.round(angle / 22.5) % 16;
  respond(direction < 8 ? 'look' : 'lookBack');
  frame = direction % 8;
  lastFrame = performance.now() + 650;
  paint();
}
function maxTravelLeft() {
  return window.innerWidth < 768 ? Math.min(92, Math.max(12, window.innerWidth - 280))
    : Math.min(230, Math.max(12, window.innerWidth - 170));
}
function startWalk(now) {
  if (pet?.closest('#companion-dock')) { play('wave'); return; }
  if (window.innerWidth < 768) { play('wave'); return; }
  const current = Number.parseFloat(pet.style.left) || 12;
  const farEdge = maxTravelLeft();
  const destination = current < farEdge / 2 ? farEdge : 12;
  if (destination === current) { play('wave'); return; }
  pet.style.transition = 'left 4200ms linear';
  pet.style.left = destination + 'px';
  travelUntil = now + 4200;
  play(destination > current ? 'right' : 'left');
}
function tick() {
  const now = performance.now();
  if (document.hidden) { lastFrame = now; return; }
  if (animation === 'idle' && now >= nextAmbient) {
    const choice = Math.random();
    if (choice < 0.32) startWalk(now);
    else play(choice < 0.64 ? 'wave' : choice < 0.83 ? 'review' : 'wait');
  }
  const sequence = animations[animation];
  if (now - lastFrame < sequence.ms) return;
  lastFrame = now;
  frame += 1;
  if (frame >= sequence.frames) {
    if (sequence.loop && (animation === 'idle' || now < travelUntil)) frame = 0;
    else { play('idle'); return; }
  }
  paint();
}
function onResize() {
  if (!pet) return;
  const max = maxTravelLeft();
  if ((Number.parseFloat(pet.style.left) || 12) > max) {
    pet.style.transition = 'none';
    pet.style.left = max + 'px';
    play('idle');
  }
}
export function setPixelWeaverMotion(enabled) {
  motionEnabled = enabled;
  clearInterval(timer);
  timer = undefined;
  if (!pet) return;
  if (!enabled) {
    pet.style.transition = 'none';
    pet.style.left = '12px';
    play('idle');
    return;
  }
  nextAmbient = performance.now() + 6500;
  timer = window.setInterval(tick, 60);
}
export function destroyPixelWeaver() {
  generation += 1;
  clearInterval(timer);
  timer = undefined;
  window.removeEventListener('resize', onResize);
  pet?.remove();
  document.body.classList.remove('has-pixel-pet');
  pet = undefined;
  canvas = undefined;
  context = undefined;
  sprite = undefined;
}
export async function loadPixelWeaver({ reducedMotion = false } = {}) {
  if (pet) { setPixelWeaverMotion(!reducedMotion); return; }
  const request = ++generation;
  const image = new Image();
  image.decoding = 'async';
  image.src = imageURL;
  await image.decode();
  if (request !== generation) return;
  if (image.naturalWidth !== CELL_WIDTH * 8 || image.naturalHeight !== CELL_HEIGHT * 11) {
    throw new Error('Pixel Weaver sprite sheet has unexpected dimensions');
  }
  sprite = image;
  pet = document.createElement('aside');
  pet.id = 'pixel-weaver-pet';
  pet.className = 'pixel-weaver-pet';
  pet.setAttribute('aria-label', 'Pixel Weaver Q interactive sprite pet');
  pet.style.left = '12px';
  pet.innerHTML = '<button class="pixel-pet-character" type="button" aria-label="Wave to Pixel Weaver Q"><canvas width="192" height="208" aria-hidden="true"></canvas></button><button class="pixel-pet-close" type="button" aria-label="Hide Pixel Weaver Q">×</button>';
  document.body.appendChild(pet);
  document.body.classList.add('has-pixel-pet');
  canvas = pet.querySelector('canvas');
  context = canvas.getContext('2d', { alpha: true });
  if (!context) { destroyPixelWeaver(); throw new Error('Canvas is unavailable'); }
  pet.querySelector('.pixel-pet-character').addEventListener('pointerenter', () => {
    respond('look');
  });
  pet.querySelector('.pixel-pet-character').addEventListener('pointermove', trackPointer);
  pet.querySelector('.pixel-pet-character').addEventListener('pointerleave', () => {
    respond('idle');
  });
  pet.querySelector('.pixel-pet-character').addEventListener('click', () => {
    respond('wave');
    window.dispatchEvent(new CustomEvent('companion-interaction', { detail: { kind: 'pixel-weaver', action: 'wave' } }));
  });
  pet.querySelector('.pixel-pet-character').addEventListener('dblclick', () => {
    respond('jump');
  });
  pet.querySelector('.pixel-pet-close').addEventListener('click', () => {
    destroyPixelWeaver();
    window.dispatchEvent(new CustomEvent('portfolio-companion-closed', { detail: { kind: 'pixel-weaver' } }));
  });
  window.addEventListener('resize', onResize, { passive: true });
  play('idle');
  setPixelWeaverMotion(!reducedMotion);
}
