import * as THREE from '../vendor/three/three.module.mjs';

const KINDS = new Set(['publication', 'project', 'result', 'code', 'evidence']);
const BOUNDS = [2.4, 2.4, 1.2];

function material(palette, key, options = {}) {
  const value = palette[key];
  if (!value) throw new Error(`Missing Atlas palette value: ${key}`);
  const result = new THREE.MeshStandardMaterial({
    color: value,
    roughness: options.roughness ?? 0.48,
    metalness: options.metalness ?? 0.12,
    flatShading: options.flatShading ?? false,
  });
  result.userData.paletteKey = key;
  return result;
}

function mesh(geometry, palette, key, name, options) {
  const result = new THREE.Mesh(geometry, material(palette, key, options));
  result.name = name;
  result.castShadow = false;
  result.receiveShadow = false;
  return result;
}

function publication(group, palette) {
  const pages = [
    [-0.18, 0.12, -0.16, 'page-back'],
    [0, 0, 0, 'page-middle'],
    [0.18, -0.12, 0.16, 'page-front'],
  ];
  for (const [x, y, z, name] of pages) {
    const page = mesh(new THREE.BoxGeometry(1.62, 1.12, 0.16), palette, name === 'page-front' ? 'accent' : 'surface', name);
    page.position.set(x, y, z);
    page.rotation.z = -0.08;
    group.add(page);
  }
  const spine = mesh(new THREE.BoxGeometry(0.16, 1.2, 0.62), palette, 'clay', 'paper-spine');
  spine.position.set(-0.84, 0.08, 0);
  spine.rotation.z = -0.08;
  group.add(spine);
}

function project(group, palette) {
  const bars = [
    [0, -0.78, -0.52, 1.65, 0.13, 0.13], [0, -0.78, 0.52, 1.65, 0.13, 0.13],
    [-0.76, -0.78, 0, 0.13, 0.13, 1.18], [0.76, -0.78, 0, 0.13, 0.13, 1.18],
    [-0.76, 0, -0.52, 0.13, 1.58, 0.13], [0.76, 0, -0.52, 0.13, 1.58, 0.13],
    [-0.76, 0, 0.52, 0.13, 1.58, 0.13], [0.76, 0, 0.52, 0.13, 1.58, 0.13],
  ];
  bars.forEach(([x, y, z, sx, sy, sz], index) => {
    const bar = mesh(new THREE.BoxGeometry(sx, sy, sz), palette, 'line', `open-cube-${index}`);
    bar.position.set(x, y, z);
    group.add(bar);
  });
  const core = mesh(new THREE.IcosahedronGeometry(0.48, 1), palette, 'accentStrong', 'project-core', { metalness: 0.28 });
  core.position.y = 0.08;
  group.add(core);
}

function result(group, palette) {
  [0.62, 1.08, 1.52].forEach((height, index) => {
    const bar = mesh(new THREE.BoxGeometry(0.38, height, 0.5), palette, index === 2 ? 'accentStrong' : 'accent', `result-bar-${index}`);
    bar.position.set(-0.62 + index * 0.62, -0.72 + height / 2, 0);
    group.add(bar);
  });
  const point = mesh(new THREE.SphereGeometry(0.22, 18, 12), palette, 'clay', 'measured-point');
  point.position.set(0.62, 1.02, 0.16);
  group.add(point);
  const base = mesh(new THREE.CylinderGeometry(1.05, 1.05, 0.12, 24), palette, 'line', 'result-baseline');
  base.rotation.z = Math.PI / 2;
  base.position.y = -0.76;
  group.add(base);
}

function code(group, palette) {
  const panel = mesh(new THREE.BoxGeometry(2, 1.45, 0.18), palette, 'surface', 'terminal-panel');
  group.add(panel);
  const rail = mesh(new THREE.BoxGeometry(1.5, 0.11, 0.2), palette, 'line', 'terminal-baseline');
  rail.position.set(0.18, -0.5, 0.15);
  group.add(rail);
  const strokes = [[-0.55, 0.18, -0.58], [-0.55, -0.18, 0.58], [0.24, 0, -0.62], [0.7, 0, 0.62]];
  strokes.forEach(([x, y, angle], index) => {
    const stroke = mesh(new THREE.BoxGeometry(index < 2 ? 0.72 : 0.62, 0.13, 0.18), palette, index < 2 ? 'accent' : 'clay', `code-stroke-${index}`);
    stroke.position.set(x, y, 0.16);
    stroke.rotation.z = angle;
    group.add(stroke);
  });
}

function evidence(group, palette) {
  const seal = mesh(new THREE.CylinderGeometry(0.82, 0.82, 0.28, 32), palette, 'clay', 'evidence-seal', { metalness: 0.24 });
  seal.rotation.x = Math.PI / 2;
  seal.position.y = 0.25;
  group.add(seal);
  const inset = mesh(new THREE.TorusGeometry(0.48, 0.09, 10, 32), palette, 'accentStrong', 'evidence-inset');
  inset.position.set(0, 0.25, 0.17);
  group.add(inset);
  [-0.35, 0.35].forEach((x, index) => {
    const ribbon = mesh(new THREE.BoxGeometry(0.42, 1.05, 0.16), palette, index ? 'accent' : 'line', `evidence-ribbon-${index}`);
    ribbon.position.set(x, -0.62, -0.03);
    ribbon.rotation.z = index ? -0.22 : 0.22;
    group.add(ribbon);
  });
}

const BUILDERS = { publication, project, result, code, evidence };

function normalize(group) {
  group.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(group);
  const center = box.getCenter(new THREE.Vector3());
  for (const child of group.children) child.position.sub(center);
  group.updateMatrixWorld(true);
  const size = new THREE.Box3().setFromObject(group).getSize(new THREE.Vector3());
  const scale = Math.min(BOUNDS[0] / size.x, BOUNDS[1] / size.y, BOUNDS[2] / size.z);
  group.scale.setScalar(scale);
}

export function createAtlasSymbol(kind, palette) {
  if (!KINDS.has(kind)) throw new Error(`Unsupported Atlas kind: ${kind}`);
  const group = new THREE.Group();
  group.name = `atlas-symbol-${kind}`;
  group.userData.atlasKind = kind;
  BUILDERS[kind](group, palette);
  normalize(group);
  return group;
}

export function updateAtlasSymbolTheme(group, palette) {
  group.traverse((object) => {
    if (!object.isMesh) return;
    const key = object.material.userData.paletteKey;
    if (palette[key]) object.material.color.set(palette[key]);
  });
  return group;
}

export function symbolMetrics(kind) {
  if (!KINDS.has(kind)) throw new Error(`Unsupported Atlas kind: ${kind}`);
  return { kind, bounds: [...BOUNDS] };
}
