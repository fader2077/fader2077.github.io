import { connectedNodeIds, filterAtlasNodes, readAtlasState, selectableYears, writeAtlasState } from './atlas-state.mjs';

const KIND_ORDER = new Map(['publication', 'project', 'result', 'code', 'evidence'].map((kind, index) => [kind, index]));
const dataCache = new Map();
const EMPTY = { type: 'all', year: 'all', q: '', node: '' };

function yearNumber(value) {
  return Math.max(...(String(value).match(/\d{4}/g)?.map(Number) || [0]));
}

export function buildAtlasView(data, state) {
  const visibleNodes = filterAtlasNodes(data.nodes, state);
  const visibleIds = new Set(visibleNodes.map((node) => node.id));
  return { visibleNodes, visibleIds, count: visibleNodes.length, selectedId: visibleIds.has(state.node) ? state.node : '' };
}

export function detailForNode(data, nodeId) {
  const node = data.nodes.find((item) => item.id === nodeId);
  if (!node) return null;
  const byId = new Map(data.nodes.map((item) => [item.id, item]));
  const labels = new Map();
  for (const link of data.links) {
    if (link.source === nodeId && byId.has(link.target)) labels.set(link.target, link.label);
    if (link.target === nodeId && byId.has(link.source)) labels.set(link.source, link.label);
  }
  const connected = connectedNodeIds(data.links, nodeId)
    .map((id) => ({ node: byId.get(id), label: labels.get(id) || 'Connected record' }))
    .filter((item) => item.node);
  connected.sort((left, right) =>
    (KIND_ORDER.get(left.node.kind) ?? 99) - (KIND_ORDER.get(right.node.kind) ?? 99)
    || yearNumber(right.node.year) - yearNumber(left.node.year)
    || left.node.title.localeCompare(right.node.title));
  return { node, connected };
}

export function nextStateForSelection(state, node) {
  if (!node) return { ...state, node: '' };
  return filterAtlasNodes([node], state).length
    ? { ...state, node: node.id }
    : { ...EMPTY, node: node.id };
}

export function historyModeForAction(action) {
  if (['type', 'year', 'reset', 'selection'].includes(action)) return 'push';
  return action === 'hydrate' ? 'none' : 'replace';
}

export function nextVisibleRecordId(ids, current, key) {
  if (key === 'Escape') return '';
  if (!ids.length || !['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'].includes(key)) return current || '';
  const step = ['ArrowLeft', 'ArrowUp'].includes(key) ? -1 : 1;
  const index = Math.max(0, ids.indexOf(current));
  return ids[(index + step + ids.length) % ids.length];
}

function noopScene() {
  const noop = () => {};
  return { setVisibleIds: noop, selectNode: noop, clearSelection: noop, setHoveredId: noop, setMotionAllowed: noop, setTheme: noop, resetView: noop, resize: noop, destroy: noop };
}

export async function createSceneSafely(factory, options) {
  try {
    return { scene: await factory(options), enhanced: true, error: null };
  } catch (error) {
    return { scene: noopScene(), enhanced: false, error };
  }
}

function fetchAtlas(url) {
  if (!dataCache.has(url)) dataCache.set(url, fetch(url).then((response) => {
    if (!response.ok) throw new Error(`Atlas data request failed: ${response.status}`);
    return response.json();
  }));
  return dataCache.get(url);
}

function paletteForPage() {
  return document.documentElement.dataset.theme === 'light'
    ? { accent: '#4f46e5', accentStrong: '#3730a3', clay: '#b77955', line: '#64748b', surface: '#f8fafc' }
    : { accent: '#818cf8', accentStrong: '#6366f1', clay: '#d7a47f', line: '#94a3b8', surface: '#0f172a' };
}

function appendLinks(target, title, items, selectLinks = false) {
  if (!items?.length) return;
  const heading = document.createElement('h3');
  heading.textContent = `${title} (${items.length})`;
  const list = document.createElement('ul');
  for (const item of items) {
    const entry = document.createElement('li');
    const link = document.createElement('a');
    link.href = selectLinks ? `?node=${encodeURIComponent(item.node.id)}` : item.url;
    link.textContent = selectLinks ? item.node.title : item.label;
    if (selectLinks) link.dataset.atlasSelect = item.node.id;
    else if (/^https?:/i.test(item.url)) { link.target = '_blank'; link.rel = 'noopener noreferrer'; }
    const kind = document.createElement('small');
    kind.textContent = selectLinks ? item.label : item.kind;
    entry.append(link, kind);
    list.append(entry);
  }
  target.append(heading, list);
}

function renderDetail(root, data, nodeId) {
  const target = root.querySelector('[data-atlas-detail]');
  if (!target) return;
  target.replaceChildren();
  const eyebrow = document.createElement('span');
  eyebrow.className = 'eyebrow';
  eyebrow.textContent = 'SELECTED RECORD';
  target.append(eyebrow);
  const detail = detailForNode(data, nodeId);
  if (!detail) {
    const heading = document.createElement('h2'); heading.textContent = 'Choose a node or record';
    const copy = document.createElement('p'); copy.textContent = 'Select any item in the map or accessible index to inspect its summary and verified connections.';
    target.append(heading, copy);
    return;
  }
  const meta = document.createElement('small'); meta.textContent = `${detail.node.kind} / ${detail.node.year}`;
  const heading = document.createElement('h2'); heading.textContent = detail.node.title;
  const summary = document.createElement('p'); summary.textContent = detail.node.summary;
  const open = document.createElement('a'); open.className = 'text-link'; open.href = detail.node.url; open.textContent = 'Open record ↗';
  if (/^https?:/i.test(detail.node.url)) { open.target = '_blank'; open.rel = 'noopener noreferrer'; }
  target.append(meta, heading, summary, open);
  appendLinks(target, 'Public resources', detail.node.resources);
  appendLinks(target, 'Verified connections', detail.connected, true);
}

export async function initResearchAtlas(root, options = {}) {
  if (!root) return null;
  if (root.atlasController) return root.atlasController;
  const data = await fetchAtlas(root.dataset.atlasData || 'assets/data/atlas.json');
  const compact = Boolean(options.compact || root.closest('[data-atlas-home-preview]'));
  const sceneMount = root.querySelector('[data-atlas-scene]');
  if (!sceneMount) throw new Error('Atlas scene mount is missing');
  const allowed = { types: new Set(['publication', 'project', 'result', 'code', 'evidence']), years: new Set(selectableYears(data.nodes)), nodes: new Set(data.nodes.map((node) => node.id)) };
  const media = window.matchMedia('(prefers-reduced-motion: reduce)');
  let state = compact ? { ...EMPTY } : readAtlasState(location.search, allowed);
  let userPaused = media.matches || document.body.classList.contains('no-motion');
  let scene = noopScene();
  let enhanced = false;
  let currentView = buildAtlasView(data, state);
  const status = root.querySelector('[data-atlas-status]');
  const count = root.querySelector('[data-atlas-count]');
  const empty = root.querySelector('[data-atlas-empty]');
  const typeControl = root.querySelector('[data-atlas-filter="type"]');
  const yearControl = root.querySelector('[data-atlas-filter="year"]');
  const search = root.querySelector('[data-atlas-search]');
  const motion = root.querySelector('[data-atlas-motion]');
  const enable = root.querySelector('[data-atlas-enable]');
  const records = [...root.querySelectorAll('[data-atlas-record]')];

  function setMotionState() {
    const blocked = media.matches || document.body.classList.contains('no-motion');
    const allowedMotion = !blocked && !userPaused;
    scene.setMotionAllowed(allowedMotion);
    if (motion) {
      motion.disabled = blocked || !enhanced;
      motion.setAttribute('aria-pressed', String(!allowedMotion));
      motion.textContent = blocked ? 'Motion off' : (userPaused ? 'Resume motion' : 'Pause motion');
    }
  }

  function updateUrl(mode) {
    if (compact || mode === 'none') return;
    const next = new URL(writeAtlasState(location.href, state));
    history[mode === 'push' ? 'pushState' : 'replaceState'](null, '', `${next.pathname}${next.search}${next.hash}`);
  }

  function apply(mode = 'replace') {
    currentView = buildAtlasView(data, state);
    if (state.node !== currentView.selectedId) state = { ...state, node: currentView.selectedId };
    if (typeControl) typeControl.value = state.type;
    if (yearControl) yearControl.value = state.year;
    if (search && search.value !== state.q) search.value = state.q;
    for (const record of records) {
      const visible = currentView.visibleIds.has(record.dataset.atlasRecord);
      record.hidden = !visible;
      record.querySelector('[data-atlas-select]')?.setAttribute('aria-pressed', String(record.dataset.atlasRecord === currentView.selectedId));
    }
    for (const group of root.querySelectorAll('[data-atlas-kind]')) group.hidden = ![...group.querySelectorAll('[data-atlas-record]')].some((record) => !record.hidden);
    if (empty) empty.hidden = currentView.count !== 0;
    if (count) count.textContent = `${currentView.count} visible ${currentView.count === 1 ? 'record' : 'records'}`;
    if (status) status.textContent = currentView.count ? `Showing ${currentView.count} source-grounded records.` : 'No records match the current filters.';
    scene.setVisibleIds(currentView.visibleIds);
    if (currentView.selectedId) scene.selectNode(currentView.selectedId); else scene.clearSelection();
    renderDetail(root, data, currentView.selectedId);
    updateUrl(mode);
  }

  function selectRecord(id, mode = 'push', focus = false) {
    state = nextStateForSelection(state, data.nodes.find((item) => item.id === id));
    apply(mode);
    if (focus) root.querySelector(`[data-atlas-record="${CSS.escape(id)}"] [data-atlas-select]`)?.focus();
  }

  async function enable3D() {
    if (enhanced) return { enhanced: true, scene };
    if (enable) { enable.disabled = true; enable.textContent = 'Loading 3D…'; }
    if (status) status.textContent = 'Loading the local 3D Atlas…';
    const module = await import('./atlas-scene.mjs');
    const result = await createSceneSafely(module.createAtlasScene, {
      mount: sceneMount, data, compact, palette: paletteForPage(), motionAllowed: !userPaused,
      onHover: (id) => {
        if (!status) return;
        const node = data.nodes.find((item) => item.id === id);
        status.textContent = node ? `${node.kind}: ${node.title}` : `Showing ${currentView.count} source-grounded records.`;
      },
      onSelect: (id) => selectRecord(id, 'push'),
    });
    scene = result.scene; enhanced = result.enhanced;
    if (enhanced) {
      sceneMount.classList.add('is-enhanced'); root.dataset.atlasEnhanced = 'true';
      if (enable) enable.hidden = true;
      apply('none'); setMotionState();
      if (status) status.textContent = '3D Atlas ready. Drag to rotate, scroll or pinch to zoom, and select a node to inspect it.';
      root.dispatchEvent(new CustomEvent('atlas:ready', { bubbles: true }));
    } else {
      root.dataset.atlasError = 'true';
      if (enable) { enable.disabled = false; enable.textContent = 'Retry 3D Atlas'; }
      if (status) status.textContent = 'The 3D view could not start. Filters, poster, and the complete record index remain available.';
    }
    return result;
  }

  const onClick = (event) => {
    const select = event.target.closest('[data-atlas-select]');
    if (!select || !root.contains(select)) return;
    event.preventDefault(); selectRecord(select.dataset.atlasSelect, 'push');
  };
  const onKeyDown = (event) => {
    if (!['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Escape'].includes(event.key)) return;
    if (!event.target.closest('[data-atlas-select], [data-atlas-scene]')) return;
    event.preventDefault();
    const next = nextVisibleRecordId(currentView.visibleNodes.map((node) => node.id), state.node, event.key);
    if (!next) { state = { ...state, node: '' }; scene.resetView(); apply('push'); }
    else selectRecord(next, 'push', true);
  };
  const onType = () => { state = { ...state, type: typeControl.value, node: '' }; scene.resetView(); apply(historyModeForAction('type')); };
  const onYear = () => { state = { ...state, year: yearControl.value, node: '' }; scene.resetView(); apply(historyModeForAction('year')); };
  const onSearch = () => { state = { ...state, q: search.value, node: '' }; scene.resetView(); apply(historyModeForAction('search')); };
  const onReset = (event) => { event.preventDefault(); state = { ...EMPTY }; scene.resetView(); apply(historyModeForAction('reset')); };
  const onMotion = () => { userPaused = !userPaused; setMotionState(); };
  const onPopState = () => { if (!compact) { state = readAtlasState(location.search, allowed); scene.resetView(); apply('none'); } };
  const onTheme = () => scene.setTheme(paletteForPage());
  const onPreference = () => setMotionState();

  root.addEventListener('click', onClick); root.addEventListener('keydown', onKeyDown);
  typeControl?.addEventListener('change', onType); yearControl?.addEventListener('change', onYear); search?.addEventListener('input', onSearch);
  root.querySelector('[data-atlas-controls]')?.addEventListener('reset', onReset); motion?.addEventListener('click', onMotion); enable?.addEventListener('click', enable3D);
  window.addEventListener('popstate', onPopState); media.addEventListener('change', onPreference); document.getElementById('motion-toggle')?.addEventListener('change', onPreference);
  const themeObserver = new MutationObserver(onTheme); themeObserver.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  root.dataset.atlasControllerReady = 'true'; apply('replace'); setMotionState();

  const controller = { data, get scene() { return scene; }, apply, enable3D, destroy() {
    themeObserver.disconnect(); scene.destroy(); root.removeEventListener('click', onClick); root.removeEventListener('keydown', onKeyDown);
    typeControl?.removeEventListener('change', onType); yearControl?.removeEventListener('change', onYear); search?.removeEventListener('input', onSearch);
    root.querySelector('[data-atlas-controls]')?.removeEventListener('reset', onReset); motion?.removeEventListener('click', onMotion); enable?.removeEventListener('click', enable3D);
    window.removeEventListener('popstate', onPopState); media.removeEventListener('change', onPreference); document.getElementById('motion-toggle')?.removeEventListener('change', onPreference);
    delete root.atlasController;
  } };
  root.atlasController = controller;
  root.dispatchEvent(new CustomEvent('atlas:controller-ready', { bubbles: true }));
  if (options.enableScene) await enable3D();
  return controller;
}
