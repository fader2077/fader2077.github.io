import * as THREE from '../vendor/three/three.module.mjs';
import { createAtlasSymbol, updateAtlasSymbolTheme } from './atlas-symbols.mjs';

const DEFAULT_PALETTE = {
  accent: '#818cf8', accentStrong: '#6366f1', clay: '#d7a47f',
  line: '#94a3b8', surface: '#0f172a',
};

export function limitPixelRatio(value, compact = false) {
  const safe = Number.isFinite(value) ? value : 1;
  return Math.max(1, Math.min(safe, compact ? 1.25 : 1.5));
}

export function shouldRenderFrame(state) {
  if (!state.visible || !state.documentVisible) return false;
  if (state.dirty || state.interacting || state.transitioning) return true;
  return Boolean(state.motionAllowed);
}

export function cameraTargetForNode(position, compact = false) {
  const target = [Number(position.x) || 0, Number(position.y) || 0, Number(position.z) || 0];
  const distance = compact ? 8.5 : 10.5;
  return {
    target,
    position: [target[0] + distance * 0.18, target[1] + distance * 0.12, target[2] + distance],
    duration: compact ? 480 : 600,
  };
}

export function selectionCameraPlan(position, compact = false, motionAllowed = true) {
  const plan = cameraTargetForNode(position, compact);
  return { ...plan, duration: motionAllowed ? plan.duration : 0 };
}

export function symbolScaleFor(base, pulse = 1) {
  return Number((base * pulse).toFixed(6));
}

export function visibleSceneObjects(objects, visibleIds) {
  return [...objects].filter(([id]) => visibleIds.has(id)).map(([, object]) => object);
}

export function clampCameraDistance(value) {
  return Math.max(16, Math.min(48, Number(value) || 35));
}

export function pointerRotationDelta(deltaX, deltaY) {
  return { x: deltaY * 0.005, y: deltaX * 0.005 };
}

export function motionRuntimePolicy(value) {
  const motionAllowed = Boolean(value);
  return { motionAllowed, idlePaused: !motionAllowed, transitioning: false };
}

function disposeObject(object) {
  object.traverse((child) => {
    child.geometry?.dispose?.();
    if (Array.isArray(child.material)) child.material.forEach((item) => item.dispose?.());
    else child.material?.dispose?.();
  });
}

export function createAtlasScene(options) {
  const {
    mount,
    data = { nodes: [], links: [] },
    compact = false,
    onHover = () => {},
    onSelect = () => {},
    palette = DEFAULT_PALETTE,
    motionAllowed: initialMotion = true,
  } = options || {};
  if (!mount) throw new Error('Atlas scene requires a mount element');

  const win = mount.ownerDocument?.defaultView || window;
  const doc = mount.ownerDocument || document;
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(limitPixelRatio(win.devicePixelRatio, compact));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.setClearColor(0x000000, 0);
  renderer.domElement.className = 'atlas-canvas';
  renderer.domElement.setAttribute('aria-hidden', 'true');
  mount.prepend(renderer.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(compact ? 52 : 46, 1, 0.1, 120);
  camera.position.set(0, 0, compact ? 31 : 35);
  camera.lookAt(0, 0, 0);
  scene.add(new THREE.HemisphereLight(0xdbeafe, 0x111827, 2.2));
  const keyLight = new THREE.DirectionalLight(0xffffff, 2.8);
  keyLight.position.set(6, 8, 14);
  scene.add(keyLight);
  const rimLight = new THREE.DirectionalLight(0x818cf8, 2.1);
  rimLight.position.set(-10, -4, 8);
  scene.add(rimLight);

  const atlasGroup = new THREE.Group();
  const orbitGroup = new THREE.Group();
  const linkGroup = new THREE.Group();
  const nodeGroup = new THREE.Group();
  atlasGroup.add(orbitGroup, linkGroup, nodeGroup);
  scene.add(atlasGroup);
  for (const radius of [7, 11, 15]) {
    const points = Array.from({ length: 129 }, (_, index) => {
      const angle = (index / 128) * Math.PI * 2;
      return new THREE.Vector3(Math.cos(angle) * radius, Math.sin(angle) * radius, -0.7);
    });
    const geometry = new THREE.BufferGeometry().setFromPoints(points);
    const line = new THREE.Line(geometry, new THREE.LineBasicMaterial({ color: palette.line, transparent: true, opacity: 0.16 }));
    orbitGroup.add(line);
  }

  let dataset = data;
  let currentPalette = { ...palette };
  let nodeObjects = new Map();
  let visibleIds = new Set(data.nodes?.map((node) => node.id) || []);
  let selectedId = '';
  let hoveredId = '';
  let selectedAt = 0;
  let motionAllowed = Boolean(initialMotion);
  let inViewport = true;
  let destroyed = false;
  let frame = 0;
  let dirty = true;
  let transitioning = false;
  let transition = null;
  let idlePaused = false;
  let interacting = false;
  let pointerDown = false;
  let dragged = false;
  let lastPointer = { x: 0, y: 0 };
  const activePointers = new Map();
  let pinchDistance = 0;
  let cameraDistance = compact ? 31 : 35;
  const cameraTarget = new THREE.Vector3(0, 0, 0);
  const raycaster = new THREE.Raycaster();
  const pointer = new THREE.Vector2();

  function rebuildLinks() {
    for (const child of [...linkGroup.children]) { linkGroup.remove(child); disposeObject(child); }
    for (const link of dataset.links || []) {
      if (!visibleIds.has(link.source) || !visibleIds.has(link.target)) continue;
      const source = nodeObjects.get(link.source);
      const target = nodeObjects.get(link.target);
      if (!source || !target) continue;
      const geometry = new THREE.BufferGeometry().setFromPoints([source.position, target.position]);
      const material = new THREE.LineBasicMaterial({ color: currentPalette.line, transparent: true, opacity: 0.28 });
      const line = new THREE.Line(geometry, material);
      line.userData.atlasEndpoints = [link.source, link.target];
      linkGroup.add(line);
    }
  }

  function rebuildNodes() {
    for (const child of [...nodeGroup.children]) { nodeGroup.remove(child); disposeObject(child); }
    nodeObjects = new Map();
    for (const node of dataset.nodes || []) {
      const symbol = createAtlasSymbol(node.kind, currentPalette);
      symbol.position.set(node.position.x, node.position.y, node.position.z);
      const baseScale = compact ? 0.58 : 0.66;
      symbol.scale.multiplyScalar(baseScale);
      symbol.userData.atlasBaseScale = baseScale;
      symbol.userData.atlasNodeId = node.id;
      symbol.traverse((child) => { child.userData.atlasNodeId = node.id; });
      symbol.visible = visibleIds.has(node.id);
      nodeObjects.set(node.id, symbol);
      nodeGroup.add(symbol);
    }
    rebuildLinks();
    requestRender();
  }

  function frameState() {
    return {
      visible: inViewport,
      documentVisible: doc.visibilityState !== 'hidden',
      motionAllowed: motionAllowed && !idlePaused,
      dirty,
      interacting,
      transitioning,
    };
  }

  function requestRender() {
    dirty = true;
    if (!frame && shouldRenderFrame(frameState())) frame = win.requestAnimationFrame(render);
  }

  function render(time) {
    frame = 0;
    if (destroyed || !shouldRenderFrame(frameState())) return;
    if (transition) {
      const progress = Math.min(1, (time - transition.started) / transition.duration);
      const eased = 1 - Math.pow(1 - progress, 3);
      camera.position.lerpVectors(transition.fromPosition, transition.toPosition, eased);
      const target = transition.fromTarget.clone().lerp(transition.toTarget, eased);
      camera.lookAt(target);
      cameraTarget.copy(target);
      if (progress >= 1) { transitioning = false; transition = null; }
    } else if (motionAllowed && !idlePaused) {
      atlasGroup.rotation.y += 0.00065;
      camera.lookAt(cameraTarget);
    }
    const selected = nodeObjects.get(selectedId);
    if (selected) {
      const age = time - selectedAt;
      const pulse = motionAllowed && age < 2400 ? 1 + Math.sin(age / 180) * 0.08 : 1;
      selected.scale.setScalar(symbolScaleFor(selected.userData.atlasBaseScale, pulse));
    }
    renderer.render(scene, camera);
    dirty = false;
    if (shouldRenderFrame(frameState()) || transitioning || (motionAllowed && selected && time - selectedAt < 2400)) frame = win.requestAnimationFrame(render);
  }

  function resize() {
    const width = Math.max(1, mount.clientWidth);
    const height = Math.max(1, mount.clientHeight);
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    requestRender();
  }

  function hit(event) {
    const rect = renderer.domElement.getBoundingClientRect();
    pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
    pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;
    raycaster.setFromCamera(pointer, camera);
    return raycaster.intersectObjects(visibleSceneObjects(nodeObjects, visibleIds), true).find((item) => item.object.visible)?.object.userData.atlasNodeId || '';
  }

  function setHoveredId(id) {
    hoveredId = visibleIds.has(id) ? id : '';
    const connected = new Set([hoveredId]);
    for (const link of dataset.links || []) {
      if (link.source === hoveredId) connected.add(link.target);
      if (link.target === hoveredId) connected.add(link.source);
    }
    for (const [nodeId, object] of nodeObjects) {
      object.traverse((child) => {
        if (!child.material) return;
        child.material.transparent = true;
        child.material.opacity = hoveredId && !connected.has(nodeId) ? 0.24 : 1;
      });
    }
    for (const line of linkGroup.children) {
      const endpoints = line.userData.atlasEndpoints || [];
      line.material.opacity = hoveredId ? (endpoints.includes(hoveredId) ? 0.86 : 0.07) : 0.28;
    }
    requestRender();
  }

  function onPointerMove(event) {
    if (activePointers.has(event.pointerId)) activePointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
    if (activePointers.size >= 2) {
      const [first, second] = [...activePointers.values()];
      const distance = Math.hypot(first.x - second.x, first.y - second.y);
      if (pinchDistance) {
        cameraDistance = clampCameraDistance(camera.position.distanceTo(cameraTarget) - (distance - pinchDistance) * 0.045);
        const direction = camera.position.clone().sub(cameraTarget).normalize();
        camera.position.copy(cameraTarget).add(direction.multiplyScalar(cameraDistance));
      }
      pinchDistance = distance;
      interacting = true;
      idlePaused = true;
      requestRender();
      return;
    }
    if (pointerDown) {
      const delta = pointerRotationDelta(event.clientX - lastPointer.x, event.clientY - lastPointer.y);
      if (Math.abs(event.clientX - lastPointer.x) + Math.abs(event.clientY - lastPointer.y) > 1) dragged = true;
      atlasGroup.rotation.x = Math.max(-0.7, Math.min(0.7, atlasGroup.rotation.x + delta.x));
      atlasGroup.rotation.y += delta.y;
      lastPointer = { x: event.clientX, y: event.clientY };
      interacting = true;
      idlePaused = true;
      requestRender();
      return;
    }
    idlePaused = true;
    const next = hit(event);
    if (next === hoveredId) return;
    setHoveredId(next);
    renderer.domElement.style.cursor = next ? 'pointer' : '';
    onHover(next);
  }
  function onClick(event) {
    if (dragged) { dragged = false; return; }
    const id = hit(event);
    if (!id) return;
    idlePaused = true;
    onSelect(id);
  }
  function onPointerDown(event) {
    activePointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
    pointerDown = true;
    dragged = false;
    lastPointer = { x: event.clientX, y: event.clientY };
    renderer.domElement.setPointerCapture?.(event.pointerId);
  }
  function onPointerUp(event) {
    activePointers.delete(event.pointerId);
    pinchDistance = 0;
    pointerDown = false;
    interacting = false;
    renderer.domElement.releasePointerCapture?.(event.pointerId);
    requestRender();
  }
  function onWheel(event) {
    event.preventDefault();
    cameraDistance = clampCameraDistance(camera.position.distanceTo(cameraTarget) + event.deltaY * 0.018);
    const direction = camera.position.clone().sub(cameraTarget).normalize();
    camera.position.copy(cameraTarget).add(direction.multiplyScalar(cameraDistance));
    idlePaused = true;
    requestRender();
  }
  renderer.domElement.addEventListener('pointermove', onPointerMove);
  const onPointerLeave = () => { pointerDown = false; interacting = false; setHoveredId(''); onHover(''); };
  renderer.domElement.addEventListener('pointerleave', onPointerLeave);
  renderer.domElement.addEventListener('pointerdown', onPointerDown);
  renderer.domElement.addEventListener('pointerup', onPointerUp);
  renderer.domElement.addEventListener('pointercancel', onPointerUp);
  renderer.domElement.addEventListener('wheel', onWheel, { passive: false });
  renderer.domElement.addEventListener('click', onClick);

  const resizeObserver = typeof ResizeObserver === 'function' ? new ResizeObserver(resize) : null;
  resizeObserver?.observe(mount);
  const intersectionObserver = typeof IntersectionObserver === 'function' ? new IntersectionObserver((entries) => {
    inViewport = entries[0]?.isIntersecting ?? true;
    if (inViewport) requestRender();
    else if (frame) { win.cancelAnimationFrame(frame); frame = 0; }
  }, { rootMargin: '80px' }) : null;
  intersectionObserver?.observe(mount);
  const onVisibility = () => {
    if (doc.visibilityState === 'hidden' && frame) { win.cancelAnimationFrame(frame); frame = 0; }
    else requestRender();
  };
  doc.addEventListener('visibilitychange', onVisibility);

  function setData(next) {
    dataset = next || { nodes: [], links: [] };
    visibleIds = new Set(dataset.nodes.map((node) => node.id));
    rebuildNodes();
  }
  function setVisibleIds(ids) {
    visibleIds = new Set(ids);
    for (const [id, object] of nodeObjects) object.visible = visibleIds.has(id);
    if (hoveredId && !visibleIds.has(hoveredId)) setHoveredId('');
    if (selectedId && !visibleIds.has(selectedId)) clearSelection();
    rebuildLinks();
    requestRender();
  }
  function selectNode(id) {
    if (!nodeObjects.has(id) || !visibleIds.has(id)) return;
    const previous = nodeObjects.get(selectedId);
    if (previous) previous.scale.setScalar(previous.userData.atlasBaseScale);
    selectedId = id;
    selectedAt = win.performance.now();
    idlePaused = true;
    const view = selectionCameraPlan(nodeObjects.get(id).position, compact, motionAllowed);
    const nextPosition = new THREE.Vector3(...view.position);
    const nextTarget = new THREE.Vector3(...view.target);
    if (view.duration === 0) {
      transition = null;
      transitioning = false;
      camera.position.copy(nextPosition);
      cameraTarget.copy(nextTarget);
      camera.lookAt(cameraTarget);
    } else {
      transition = {
        started: selectedAt,
        duration: view.duration,
        fromPosition: camera.position.clone(),
        toPosition: nextPosition,
        fromTarget: cameraTarget.clone(),
        toTarget: nextTarget,
      };
      transitioning = true;
    }
    requestRender();
  }
  function clearSelection() {
    const previous = nodeObjects.get(selectedId);
    if (previous) previous.scale.setScalar(previous.userData.atlasBaseScale);
    selectedId = '';
    transition = null;
    transitioning = false;
    requestRender();
  }
  function setMotionAllowed(value) {
    const policy = motionRuntimePolicy(value);
    motionAllowed = policy.motionAllowed;
    idlePaused = policy.idlePaused;
    transitioning = policy.transitioning;
    if (!motionAllowed) {
      transition = null;
      const selected = nodeObjects.get(selectedId);
      if (selected) selected.scale.setScalar(selected.userData.atlasBaseScale);
    }
    requestRender();
  }
  function setTheme(next) {
    currentPalette = { ...next };
    for (const object of nodeObjects.values()) updateAtlasSymbolTheme(object, currentPalette);
    for (const line of orbitGroup.children) line.material.color.set(currentPalette.line);
    for (const line of linkGroup.children) line.material.color.set(currentPalette.line);
    requestRender();
  }
  function resetView() {
    clearSelection();
    idlePaused = false;
    transition = null;
    transitioning = false;
    cameraDistance = compact ? 31 : 35;
    cameraTarget.set(0, 0, 0);
    camera.position.set(0, 0, cameraDistance);
    camera.lookAt(cameraTarget);
    atlasGroup.rotation.set(0, 0, 0);
    requestRender();
  }
  function destroy() {
    destroyed = true;
    if (frame) win.cancelAnimationFrame(frame);
    resizeObserver?.disconnect();
    intersectionObserver?.disconnect();
    doc.removeEventListener('visibilitychange', onVisibility);
    renderer.domElement.removeEventListener('pointermove', onPointerMove);
    renderer.domElement.removeEventListener('pointerleave', onPointerLeave);
    renderer.domElement.removeEventListener('pointerdown', onPointerDown);
    renderer.domElement.removeEventListener('pointerup', onPointerUp);
    renderer.domElement.removeEventListener('pointercancel', onPointerUp);
    renderer.domElement.removeEventListener('wheel', onWheel);
    renderer.domElement.removeEventListener('click', onClick);
    disposeObject(scene);
    renderer.dispose();
    renderer.domElement.remove();
  }

  rebuildNodes();
  resize();
  return { setData, setVisibleIds, selectNode, clearSelection, setHoveredId, setMotionAllowed, setTheme, resetView, resize, destroy };
}
