import test from 'node:test';
import assert from 'node:assert/strict';
import {
  cameraTargetForNode,
  clampCameraDistance,
  limitPixelRatio,
  motionRuntimePolicy,
  pointerRotationDelta,
  selectionCameraPlan,
  shouldRenderFrame,
  symbolScaleFor,
  visibleSceneObjects,
} from '../assets/js/atlas-scene.mjs';

test('pixel ratio is capped for desktop and compact scenes', () => {
  assert.equal(limitPixelRatio(3, false), 1.5);
  assert.equal(limitPixelRatio(2, true), 1.25);
  assert.equal(limitPixelRatio(1, false), 1);
  assert.equal(limitPixelRatio(0.4, false), 1);
});

test('idle rendering stops when hidden, offscreen, or motion is disabled', () => {
  const idle = { visible: true, documentVisible: true, motionAllowed: true, dirty: false, interacting: false, transitioning: false };
  assert.equal(shouldRenderFrame(idle), true);
  assert.equal(shouldRenderFrame({ ...idle, visible: false }), false);
  assert.equal(shouldRenderFrame({ ...idle, documentVisible: false }), false);
  assert.equal(shouldRenderFrame({ ...idle, motionAllowed: false }), false);
});

test('interaction, resize, and selection request a frame even with idle motion off', () => {
  const still = { visible: true, documentVisible: true, motionAllowed: false, dirty: false, interacting: false, transitioning: false };
  assert.equal(shouldRenderFrame({ ...still, dirty: true }), true);
  assert.equal(shouldRenderFrame({ ...still, interacting: true }), true);
  assert.equal(shouldRenderFrame({ ...still, transitioning: true }), true);
  assert.equal(shouldRenderFrame({ ...still, documentVisible: false, dirty: true }), false);
});

test('camera targets are finite and keep a positive viewing distance', () => {
  for (const position of [{ x: 0, y: 0, z: 0 }, { x: 15, y: -12, z: 1.4 }, { x: -7, y: 4, z: -1 }]) {
    for (const compact of [false, true]) {
      const view = cameraTargetForNode(position, compact);
      assert.ok([...view.position, ...view.target].every(Number.isFinite));
      assert.ok(view.position[2] > view.target[2]);
      assert.ok(view.duration <= 600);
    }
  }
});

test('reduced motion applies selection camera changes immediately', () => {
  const animated = selectionCameraPlan({ x: 2, y: 3, z: 4 }, false, true);
  const immediate = selectionCameraPlan({ x: 2, y: 3, z: 4 }, false, false);
  assert.ok(animated.duration > 0);
  assert.equal(immediate.duration, 0);
});

test('selection pulse preserves each symbol base scale', () => {
  assert.equal(symbolScaleFor(0.42, 1), 0.42);
  assert.equal(symbolScaleFor(0.42, 1.08), 0.4536);
});

test('raycast roots include only visible records', () => {
  const objects = new Map([['visible', { id: 1 }], ['hidden', { id: 2 }]]);
  assert.deepEqual(visibleSceneObjects(objects, new Set(['visible'])), [{ id: 1 }]);
});

test('drag rotation and zoom helpers remain bounded', () => {
  assert.deepEqual(pointerRotationDelta(30, -20), { x: -0.1, y: 0.15 });
  assert.equal(clampCameraDistance(3), 16);
  assert.equal(clampCameraDistance(55), 48);
  assert.equal(clampCameraDistance(29), 29);
});

test('motion pause cancels transitions and resume releases the idle pause', () => {
  assert.deepEqual(motionRuntimePolicy(false), { motionAllowed: false, idlePaused: true, transitioning: false });
  assert.deepEqual(motionRuntimePolicy(true), { motionAllowed: true, idlePaused: false, transitioning: false });
});
