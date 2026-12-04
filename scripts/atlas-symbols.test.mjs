import test from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from '../assets/vendor/three/three.module.mjs';
import {
  createAtlasSymbol,
  symbolMetrics,
  updateAtlasSymbolTheme,
} from '../assets/js/atlas-symbols.mjs';

const kinds = ['publication', 'project', 'result', 'code', 'evidence'];
const dark = {
  accent: '#818cf8', accentStrong: '#6366f1', clay: '#d7a47f',
  line: '#94a3b8', surface: '#0f172a',
};
const light = {
  accent: '#4f46e5', accentStrong: '#3730a3', clay: '#b77955',
  line: '#64748b', surface: '#f8fafc',
};

function meshes(group) {
  const result = [];
  group.traverse((object) => { if (object.isMesh) result.push(object); });
  return result;
}

test('each Atlas kind creates a bounded true-3D group with a distinct geometry signature', () => {
  const signatures = new Set();
  for (const kind of kinds) {
    const group = createAtlasSymbol(kind, dark);
    assert.ok(group instanceof THREE.Group);
    assert.equal(group.userData.atlasKind, kind);
    assert.ok(meshes(group).length >= 2);
    const box = new THREE.Box3().setFromObject(group);
    const size = box.getSize(new THREE.Vector3());
    assert.ok([size.x, size.y, size.z].every(Number.isFinite));
    assert.ok(size.x > 0 && size.y > 0 && size.z > 0.12);
    const signature = meshes(group).map((mesh) => `${mesh.name}:${mesh.geometry.type}`).join('|');
    assert.ok(!signatures.has(signature), `duplicate signature for ${kind}`);
    signatures.add(signature);
    assert.deepEqual(symbolMetrics(kind).bounds, [2.4, 2.4, 1.2]);
  }
});

test('symbol materials use only the supplied palette and update in place', () => {
  const allowedDark = new Set(Object.values(dark).map((value) => new THREE.Color(value).getHexString()));
  const allowedLight = new Set(Object.values(light).map((value) => new THREE.Color(value).getHexString()));
  for (const kind of kinds) {
    const group = createAtlasSymbol(kind, dark);
    assert.ok(meshes(group).every((mesh) => allowedDark.has(mesh.material.color.getHexString())));
    const identity = group;
    updateAtlasSymbolTheme(group, light);
    assert.equal(group, identity);
    assert.ok(meshes(group).every((mesh) => allowedLight.has(mesh.material.color.getHexString())));
  }
});

test('unsupported symbol kinds are rejected', () => {
  assert.throws(() => createAtlasSymbol('unknown', dark), /Unsupported Atlas kind/);
  assert.throws(() => symbolMetrics('unknown'), /Unsupported Atlas kind/);
});
