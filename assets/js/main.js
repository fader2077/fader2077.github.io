import { initCompanionDock } from './companion-dock.js';
import { initCitations } from './citations.js';
import { initClickEffects } from './click-effects.js';
import { initResearchGuide } from './assistant-guide.js';
import { matchesFilters } from './filters.mjs';
import { initShareableFilters } from './filter-state.mjs';
import { initSiteSearch } from './site-search.js';
import { initHomeReading } from './home-reading.js';
import { initResearchExplorers } from './research-explorer.js';
import { initAtlasLoader } from './atlas-loader.js';
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
const navButton = document.querySelector('.nav-toggle');
const navLinks = document.querySelector('#nav-links');
function closeNavigation() {
  navLinks?.classList.remove('is-open');
  navButton?.setAttribute('aria-expanded', 'false');
  navButton?.setAttribute('aria-label', 'Open navigation menu');
}
navButton?.addEventListener('click', () => {
  const open = navButton.getAttribute('aria-expanded') !== 'true';
  navLinks?.classList.toggle('is-open', open);
  navButton.setAttribute('aria-expanded', String(open));
  navButton.setAttribute('aria-label', open ? 'Close navigation menu' : 'Open navigation menu');
});
navLinks?.addEventListener('click', event => { if (event.target.closest('a')) closeNavigation(); });
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && navButton?.getAttribute('aria-expanded') === 'true') {
    closeNavigation(); navButton.focus();
  }
});
// Several cards may open one dialog; keep one close handler and the actual opener.
const detailDialogs = new Map();
for (const opener of document.querySelectorAll('[data-open]')) {
  const dialog = document.getElementById(opener.dataset.open);
  if (!(dialog instanceof HTMLDialogElement)) continue;
  if (!detailDialogs.has(dialog)) {
    const state = { returnFocus: null };
    detailDialogs.set(dialog, state);
    const restoreFocus = () => { document.body.style.overflow = ''; state.returnFocus?.focus(); };
    dialog.querySelector('.dialog-close')?.addEventListener('click', () => { dialog.close(); restoreFocus(); });
    dialog.addEventListener('click', event => {
      const rect = dialog.getBoundingClientRect();
      if (event.target === dialog && (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom)) dialog.close();
    });
    dialog.addEventListener('close', restoreFocus);
  }
  opener.addEventListener('click', () => {
    if (dialog.open) return;
    detailDialogs.get(dialog).returnFocus = opener;
    for (const image of dialog.querySelectorAll('img[data-full-src]')) {
      image.removeAttribute('srcset'); image.src = image.dataset.fullSrc;
    }
    dialog.showModal(); document.body.style.overflow = 'hidden';
    dialog.querySelector('.dialog-close')?.focus();
  });
}
// Reel thumbnails keep a real original-image href as the no-script fallback.
const reelDialog = document.querySelector('[data-reel-dialog]');
if (reelDialog instanceof HTMLDialogElement) {
  const image = reelDialog.querySelector('[data-reel-image]');
  const zoom = reelDialog.querySelector('[data-reel-zoom]');
  let returnFocus;
  let previousOverflow = '';
  for (const opener of document.querySelectorAll('[data-reel-open]')) opener.addEventListener('click', event => {
    event.preventDefault(); returnFocus = opener;
    previousOverflow = document.body.style.overflow;
    image.src = opener.href; image.alt = opener.querySelector('img').alt;
    reelDialog.querySelector('[data-reel-title]').textContent = opener.dataset.imageTitle;
    reelDialog.querySelector('[data-reel-caption]').textContent = opener.dataset.imageCaption;
    reelDialog.querySelector('[data-reel-original]').href = opener.href;
    reelDialog.querySelector('[data-reel-download]').href = opener.href;
    reelDialog.classList.remove('is-zoomed');
    zoom.setAttribute('aria-pressed', 'false'); zoom.textContent = 'Zoom in';
    reelDialog.showModal(); document.body.style.overflow = 'hidden';
    reelDialog.querySelector('.reel-original-viewer').scrollTo(0, 0);
    reelDialog.querySelector('[data-reel-close]').focus();
  });
  zoom.addEventListener('click', () => {
    const enlarged = reelDialog.classList.toggle('is-zoomed');
    zoom.setAttribute('aria-pressed', String(enlarged)); zoom.textContent = enlarged ? 'Fit image' : 'Zoom in';
  });
  reelDialog.querySelector('[data-reel-close]').addEventListener('click', () => reelDialog.close());
  reelDialog.addEventListener('close', () => { document.body.style.overflow = previousOverflow; returnFocus?.focus(); });
  reelDialog.addEventListener('click', event => {
    const rect = reelDialog.getBoundingClientRect();
    if (event.target === reelDialog && (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom)) reelDialog.close();
  });
}
// Related Materials open in an in-page viewer; downloading stays an explicit action.
const materialDialog = document.querySelector('[data-evidence-dialog]');
if (materialDialog instanceof HTMLDialogElement) {
  const openers = [...document.querySelectorAll('[data-evidence-open]')];
  const image = materialDialog.querySelector('[data-evidence-image]');
  const title = materialDialog.querySelector('[data-evidence-title]');
  const meta = materialDialog.querySelector('[data-evidence-meta]');
  const description = materialDialog.querySelector('[data-evidence-description]');
  const count = materialDialog.querySelector('[data-evidence-count]');
  const zoom = materialDialog.querySelector('[data-evidence-zoom]');
  const original = materialDialog.querySelector('[data-evidence-original]');
  const download = materialDialog.querySelector('[data-evidence-download]');
  const close = materialDialog.querySelector('[data-evidence-close]');
  let returnFocus = null;
  let current = null;
  const visibleOpeners = () => openers.filter(card => !card.hidden);
  const showRecord = card => {
    current = card;
    image.src = card.href;
    image.alt = card.dataset.imageAlt || card.dataset.imageTitle || '';
    title.textContent = card.dataset.imageTitle || '';
    meta.textContent = card.dataset.imageMeta || '';
    description.textContent = card.dataset.imageDescription || '';
    original.href = card.href;
    download.href = card.href;
    const visible = visibleOpeners();
    count.textContent = String(visible.indexOf(card) + 1).padStart(2, '0') + ' / ' + String(visible.length).padStart(2, '0');
    materialDialog.classList.remove('is-zoomed');
    zoom.setAttribute('aria-pressed', 'false');
    zoom.textContent = 'Zoom in';
    materialDialog.querySelector('.material-viewer').scrollTo(0, 0);
  };
  const navigate = step => {
    const visible = visibleOpeners();
    if (!visible.length) return;
    const index = Math.max(0, visible.indexOf(current));
    showRecord(visible[(index + step + visible.length) % visible.length]);
  };
  for (const opener of openers) opener.addEventListener('click', event => {
    event.preventDefault();
    returnFocus = opener;
    showRecord(opener);
    materialDialog.showModal();
    document.body.style.overflow = 'hidden';
    close.focus();
  });
  close.addEventListener('click', () => materialDialog.close());
  materialDialog.querySelector('[data-evidence-prev]').addEventListener('click', () => navigate(-1));
  materialDialog.querySelector('[data-evidence-next]').addEventListener('click', () => navigate(1));
  zoom.addEventListener('click', () => {
    const enlarged = materialDialog.classList.toggle('is-zoomed');
    zoom.setAttribute('aria-pressed', String(enlarged));
    zoom.textContent = enlarged ? 'Fit image' : 'Zoom in';
  });
  materialDialog.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault(); navigate(event.key === 'ArrowLeft' ? -1 : 1);
    }
  });
  materialDialog.addEventListener('click', event => {
    const rect = materialDialog.getBoundingClientRect();
    if (event.target === materialDialog && (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom)) materialDialog.close();
  });
  materialDialog.addEventListener('close', () => {
    document.body.style.overflow = '';
    image.removeAttribute('src');
    returnFocus?.focus();
  });
}
for (const scope of document.querySelectorAll('[data-filter-scope]')) {
  const filters = { category:'all', status:'all', year:'all', search:'' };
  const records = [...scope.querySelectorAll('.project-card, .publication, .evidence-card')];
  const update = (state = filters) => {
    Object.assign(filters, state);
    let visible = 0;
    for (const record of records) {
      const show = matchesFilters(record.dataset, filters);
      record.hidden = !show; if (show) visible++;
    }
    for (const group of scope.querySelectorAll('[data-year-group]')) {
      const count = [...group.querySelectorAll('.publication')].filter(record => !record.hidden).length;
      group.hidden = count === 0;
      const label = group.querySelector('[data-year-count]');
      if (label) label.textContent = count + (count === 1 ? ' record' : ' records');
      const link = scope.querySelector('[data-year-jump="' + group.dataset.yearGroup + '"]');
      if (link) link.hidden = count === 0;
    }
    const count = scope.querySelector('.result-count');
    const noun = scope.querySelector('.project-card') ? 'projects' : (scope.dataset.countLabel || 'records');
    if (count) count.textContent = `${visible} ${noun}`;
    const empty = scope.querySelector('.empty-state');
    if (empty) empty.hidden = visible > 0;
  };
  initShareableFilters(scope, update);
}

const backTop = document.querySelector('.back-top');
let queued = false;
window.addEventListener('scroll', () => {
  if (queued) return; queued = true;
  requestAnimationFrame(() => { if (backTop) backTop.hidden = window.scrollY < 500; queued = false; });
}, { passive:true });
backTop?.addEventListener('click', () => window.scrollTo({top:0, behavior:reducedMotion.matches || document.body.classList.contains('no-motion') ? 'instant' : 'smooth'}));
document.querySelector('[data-print]')?.addEventListener('click', () => window.print());
const themeButton = document.querySelector('[data-theme-toggle]');
function setTheme(theme, persist = true) {
  const light = theme === 'light';
  document.documentElement.dataset.theme = light ? 'light' : 'dark';
  if (persist) { try { localStorage.setItem('jx-theme', light ? 'light' : 'dark'); } catch {} }
  themeButton?.setAttribute('aria-label', light ? 'Switch to dark mode' : 'Switch to light mode');
  themeButton?.setAttribute('title', light ? 'Switch to dark mode' : 'Switch to light mode');
  const icon = themeButton?.querySelector('[aria-hidden="true"]');
  const label = themeButton?.querySelector('[data-theme-label]');
  if (icon) icon.textContent = light ? '☾' : '☼';
  if (label) label.textContent = light ? 'Dark' : 'Light';
}
setTheme(document.documentElement.dataset.theme === 'light' ? 'light' : 'dark', false);
themeButton?.addEventListener('click', () => setTheme(document.documentElement.dataset.theme === 'light' ? 'dark' : 'light'));

const assistantLauncher = document.querySelector('[data-assistant-launcher]');
const assistantPanel = document.getElementById('assistant-panel');
function setAssistantPanel(open) {
  if (!assistantLauncher || !assistantPanel) return;
  assistantPanel.hidden = !open;
  assistantLauncher.setAttribute('aria-expanded', String(open));
  if (open) assistantPanel.querySelector('[data-assistant-close]')?.focus();
  window.dispatchEvent(new CustomEvent('research-guide-panel', { detail: { open } }));
}
assistantLauncher?.addEventListener('click', () => setAssistantPanel(assistantPanel?.hidden ?? true));
document.querySelector('[data-assistant-close]')?.addEventListener('click', () => {
  setAssistantPanel(false); assistantLauncher?.focus();
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && assistantPanel && !assistantPanel.hidden) {
    setAssistantPanel(false); assistantLauncher?.focus();
  }
});
const motionToggle = document.getElementById('motion-toggle');
const assistantButton = document.getElementById('assistant-toggle');
const assistantState = document.getElementById('assistant-state');
const companionNote = document.querySelector('[data-companion-note]');
let assistantModule;
let activeCompanion = null;
let companionDockCollapsed = false;
let loadingCompanion = null;
let companionRequest = 0;
const selectedCompanion = 'pixel-weaver';
// Clear the obsolete model preference; the sprite pet is the sole optional companion.
try { localStorage.removeItem('jx-companion-choice'); } catch {}
function motionRestricted() { return reducedMotion.matches || Boolean(motionToggle?.checked); }
function companionLabel() { return 'Pixel Weaver Q'; }
function renderCompanionControls() {
  if (assistantButton) {
    const active = activeCompanion === selectedCompanion;
    const loading = loadingCompanion === selectedCompanion;
    assistantButton.textContent = loading ? 'Cancel loading…' : (active ? 'Hide ' : 'Enable ') + companionLabel(selectedCompanion);
    assistantButton.setAttribute('aria-pressed', String(active));
  }
  if (companionNote) companionNote.textContent = 'Pixel Weaver Q: hover to look around, click to wave, or try the motion buttons.';
}
function stopAssistant() {
  companionRequest += 1;
  assistantModule?.destroyPixelWeaver?.();
  assistantModule = undefined;
  activeCompanion = null;
  loadingCompanion = null;
  renderCompanionControls();
  window.dispatchEvent(new CustomEvent('companion-status', { detail: { kind: null } }));
}
async function startAssistant(kind = selectedCompanion) {
  stopAssistant();
  const request = companionRequest;
  loadingCompanion = kind;
  renderCompanionControls();
  if (assistantState) assistantState.textContent = 'Loading ' + companionLabel(kind) + '…';
  try {
    const module = await import('./pixel-weaver-pet.js');
    if (request !== companionRequest) return;
    assistantModule = module;
    await module.loadPixelWeaver({ reducedMotion: motionRestricted() });
    if (request !== companionRequest) return;
    activeCompanion = kind;
    loadingCompanion = null;
    renderCompanionControls();
    if (window.innerWidth < 768 && assistantPanel && !assistantPanel.hidden) {
      setAssistantPanel(false);
      assistantLauncher?.focus();
    }
    assistantModule?.setPixelWeaverMotion?.(!motionRestricted());
    if (assistantState) assistantState.textContent = motionRestricted() ? 'Animation is paused while Reduce Motion is enabled.' : '';
    window.dispatchEvent(new CustomEvent('companion-status', { detail: { kind } }));
  } catch (error) {
    if (request !== companionRequest) return;
    stopAssistant();
    if (assistantState) assistantState.textContent = 'The pet could not load. The written research guide remains available.';
    console.warn('Optional companion unavailable:', error.message);
  }
}
function applyMotionPolicy() {
  const restricted = motionRestricted();
  document.documentElement.classList.toggle('no-motion', restricted);
  document.body.classList.toggle('no-motion', restricted);
  assistantModule?.setPixelWeaverMotion?.(!restricted && !companionDockCollapsed);
  if (assistantState && activeCompanion) assistantState.textContent = restricted ? 'Animation is paused while Reduce Motion is enabled.' : '';
}
window.addEventListener('portfolio-companion-closed', event => {
  if (event.detail?.kind !== activeCompanion && event.detail?.kind !== loadingCompanion) return;
  stopAssistant();
  if (assistantState) assistantState.textContent = '';
});
if (motionToggle) {
  motionToggle.checked = reducedMotion.matches;
  motionToggle.addEventListener('change', applyMotionPolicy);
}
reducedMotion.addEventListener('change', () => { if (motionToggle) motionToggle.checked = reducedMotion.matches; applyMotionPolicy(); });
window.addEventListener('companion-dock-change', event => { companionDockCollapsed = event.detail.collapsed; applyMotionPolicy(); });
renderCompanionControls();
applyMotionPolicy();
const reelSlides = [...document.querySelectorAll('[data-reel-slide]')];
const reelStatus = document.querySelector('[data-reel-status]');
let reelIndex = 0;
function showReel(index) {
  if (!reelSlides.length) return;
  reelIndex = (index + reelSlides.length) % reelSlides.length;
  reelSlides.forEach((slide, i) => { slide.hidden = i !== reelIndex; slide.classList.toggle('is-active', i === reelIndex); });
  if (reelStatus) reelStatus.textContent = `${String(reelIndex + 1).padStart(2, '0')} / ${String(reelSlides.length).padStart(2, '0')}`;
}
document.querySelector('[data-reel-prev]')?.addEventListener('click', () => showReel(reelIndex - 1));
document.querySelector('[data-reel-next]')?.addEventListener('click', () => showReel(reelIndex + 1));
const chartRoot = document.querySelector('[data-chart-rotator]');
const chartSlides = [...(chartRoot?.querySelectorAll('[data-chart-slide]') ?? [])];
const chartCount = chartRoot?.querySelector('[data-chart-count]');
const chartTitle = chartRoot?.querySelector('[data-chart-title]');
const chartNote = chartRoot?.querySelector('[data-chart-note]');
const chartProgress = chartRoot?.querySelector('[data-chart-progress]');
const chartPause = chartRoot?.querySelector('[data-chart-toggle]');
const chartInterval = Number(chartRoot?.dataset.interval) || 6000;
let chartIndex = 0;
let chartTimer;
let chartPaused = false;
function chartMotionBlocked() {
  return reducedMotion.matches || document.body.classList.contains('no-motion') || document.visibilityState === 'hidden';
}
function stopChartTimer() {
  clearTimeout(chartTimer);
  chartTimer = undefined;
  chartProgress?.classList.remove('is-running');
}
function refreshChartButton() {
  if (!chartPause) return;
  const blocked = chartMotionBlocked();
  chartPause.disabled = blocked;
  chartPause.textContent = blocked ? 'Motion off' : (chartPaused ? 'Resume' : 'Pause');
  chartPause.setAttribute('aria-pressed', String(chartPaused || blocked));
  chartPause.setAttribute('aria-label', blocked ? 'Automatic chart rotation is off' : (chartPaused ? 'Resume chart rotation' : 'Pause chart rotation'));
}
function scheduleChart() {
  stopChartTimer();
  refreshChartButton();
  if (!chartRoot || chartRoot.closest('[data-hero-panel]')?.hidden || chartSlides.length < 2 || chartPaused || chartMotionBlocked() || chartRoot.matches(':hover') || chartRoot.contains(document.activeElement)) return;
  if (chartProgress) { void chartProgress.offsetWidth; chartProgress.classList.add('is-running'); }
  chartTimer = setTimeout(() => showChart(chartIndex + 1), chartInterval);
}
function showChart(index) {
  if (!chartSlides.length) return;
  chartIndex = (index + chartSlides.length) % chartSlides.length;
  const slide = chartSlides[chartIndex];
  chartSlides.forEach((item, i) => { item.hidden = i !== chartIndex; item.classList.toggle('is-active', i === chartIndex); });
  if (chartCount) chartCount.textContent = `${String(chartIndex + 1).padStart(2, '0')} / ${String(chartSlides.length).padStart(2, '0')}`;
  if (chartTitle) chartTitle.textContent = slide.dataset.title || 'Research figure';
  if (chartNote) chartNote.textContent = slide.dataset.note || '';
  scheduleChart();
}
chartRoot?.querySelector('[data-chart-prev]')?.addEventListener('click', () => showChart(chartIndex - 1));
chartRoot?.querySelector('[data-chart-next]')?.addEventListener('click', () => showChart(chartIndex + 1));
chartPause?.addEventListener('click', () => { chartPaused = !chartPaused; scheduleChart(); });
chartRoot?.addEventListener('mouseenter', stopChartTimer);
chartRoot?.addEventListener('mouseleave', scheduleChart);
chartRoot?.addEventListener('focusin', stopChartTimer);
chartRoot?.addEventListener('focusout', () => setTimeout(scheduleChart, 0));
document.addEventListener('visibilitychange', scheduleChart);
reducedMotion.addEventListener('change', scheduleChart);
motionToggle?.addEventListener('change', scheduleChart);
window.addEventListener('atlas:hero-mode', scheduleChart);
scheduleChart();
document.getElementById('compact-toggle')?.addEventListener('change', event => document.body.classList.toggle('compact', event.target.checked));
assistantButton?.addEventListener('click', () => {
  if (activeCompanion === selectedCompanion || loadingCompanion === selectedCompanion) {
    stopAssistant();
    if (assistantState) assistantState.textContent = '';
  } else void startAssistant(selectedCompanion);
});

window.addEventListener('portfolio-companion-action', async event => {
  const command = event.detail || {};
  if (command.action && !activeCompanion && !command.passive) await startAssistant(selectedCompanion);
  if (!activeCompanion) return;
  if (command.action && motionRestricted()) {
    if (assistantState) assistantState.textContent = 'Turn off Reduce Motion to play gestures.';
    return;
  }
  if (activeCompanion === 'pixel-weaver' && command.action) assistantModule?.performPixelWeaverAction?.(command.action);
});
function openRequestedDialog() {
  const target = document.getElementById(location.hash.slice(1));
  if (target?.matches('[data-evidence-open]') && !document.querySelector('[data-evidence-dialog]')?.open) { target.click(); return; }
  if (target instanceof HTMLDialogElement && !target.open) {
    const opener = document.querySelector('[data-open="' + CSS.escape(target.id) + '"]');
    opener?.click();
  }
}
window.addEventListener('hashchange', openRequestedDialog);
openRequestedDialog();
initCompanionDock();
initResearchGuide();

initClickEffects({ isMotionRestricted: motionRestricted, motionPreference: reducedMotion });

initCitations();

initSiteSearch();
initHomeReading();
initResearchExplorers();
initAtlasLoader();
