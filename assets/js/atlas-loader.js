const controllers = new WeakMap();

function setStatus(root, message) {
  const status = root?.querySelector('[data-atlas-status]');
  if (status) status.textContent = message;
}

export function supportsAtlas3D({ compact, webgl }) {
  return !compact && Boolean(webgl);
}

function hasWebGL() {
  try {
    const canvas = document.createElement('canvas');
    return Boolean(canvas.getContext('webgl2') || canvas.getContext('webgl'));
  } catch {
    return false;
  }
}

function compactViewport() {
  return window.matchMedia('(max-width: 700px)').matches;
}

async function getController(root) {
  if (controllers.has(root)) return controllers.get(root);
  const pending = import('./research-atlas.js').then((module) => module.initResearchAtlas(root, {
    compact: root.hasAttribute('data-atlas-home-preview'),
    enableScene: false,
  }));
  controllers.set(root, pending);
  return pending;
}

async function activateAtlas(root, { request3D = false } = {}) {
  if (!root) return;
  root.dispatchEvent(new CustomEvent('atlas:activate', { bubbles: true }));
  if (root.dataset.atlasModuleReady !== 'true') {
    setStatus(root, 'Showing the complete semantic Atlas preview. The 3D layer is being prepared.');
    return;
  }
  const isHome = Boolean(root.closest('[data-atlas-home-preview]'));
  if (isHome && !supportsAtlas3D({ compact: compactViewport(), webgl: hasWebGL() })) {
    root.dataset.atlasFallback = 'true';
    setStatus(root, 'Poster preview shown on this device. Open the full Atlas for the complete accessible index.');
    return;
  }
  root.dataset.atlasLoading = 'true';
  try {
    const controller = await getController(root);
    root.dataset.atlasActivated = 'true';
    if (request3D) await controller.enable3D();
  } catch (error) {
    root.dataset.atlasError = 'true';
    setStatus(root, 'The interactive layer could not start. The poster and complete record index remain available.');
    root.dispatchEvent(new CustomEvent('atlas:error', { bubbles: true, detail: { error } }));
  } finally {
    delete root.dataset.atlasLoading;
  }
}

function initHeroMode() {
  const buttons = [...document.querySelectorAll('[data-hero-mode]')];
  const panels = [...document.querySelectorAll('[data-hero-panel]')];
  if (!buttons.length || !panels.length) return;
  const select = (mode) => {
    buttons.forEach((button) => button.setAttribute('aria-pressed', String(button.dataset.heroMode === mode)));
    panels.forEach((panel) => { panel.hidden = panel.dataset.heroPanel !== mode; });
    if (mode === 'atlas') activateAtlas(document.querySelector('[data-atlas-home-preview] [data-atlas-root]'), { request3D: true });
    window.dispatchEvent(new CustomEvent('atlas:hero-mode', { detail: { mode } }));
  };
  buttons.forEach((button) => button.addEventListener('click', () => select(button.dataset.heroMode)));
}

export function initAtlasLoader() {
  initHeroMode();
  const pageRoot = document.querySelector('body[data-page="atlas"] [data-atlas-root]');
  if (pageRoot) {
    activateAtlas(pageRoot, { request3D: false });
    const enable = pageRoot.querySelector('[data-atlas-enable]');
    if (!hasWebGL()) {
      if (enable) { enable.disabled = true; enable.textContent = '3D unavailable on this device'; }
      pageRoot.dataset.atlasFallback = 'true';
    }
  }
}
