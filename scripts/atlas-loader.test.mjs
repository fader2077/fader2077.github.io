import test from 'node:test';
import assert from 'node:assert/strict';
import { supportsAtlas3D } from '../assets/js/atlas-loader.js';

test('homepage skips the 3D module on compact or WebGL-incompatible devices', () => {
  assert.equal(supportsAtlas3D({ compact: true, webgl: true }), false);
  assert.equal(supportsAtlas3D({ compact: false, webgl: false }), false);
  assert.equal(supportsAtlas3D({ compact: false, webgl: true }), true);
});
