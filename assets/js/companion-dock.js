// Movable, collapsible dock for the optional sprite pet.
export function initCompanionDock() {
  const dock = document.createElement('section');
  dock.id = 'companion-dock';
  dock.className = 'companion-dock';
  dock.hidden = true;
  dock.setAttribute('aria-label', 'Companion dock');
  dock.innerHTML = '<div class="companion-dock-bar"><button type="button" class="companion-drag-handle" data-dock-handle title="Drag to move; arrow keys also move the dock" aria-label="Move companion; use arrow keys"><span aria-hidden="true">⠿</span><span data-dock-name>Companion</span></button><button type="button" data-dock-reset aria-label="Reset companion position" title="Reset position">↺</button><button type="button" data-dock-collapse aria-controls="companion-dock-stage" aria-expanded="true" aria-label="Minimize companion" title="Minimize">−</button></div><div class="companion-dock-stage" id="companion-dock-stage"></div>';
  document.body.append(dock);
  const stage = dock.querySelector('.companion-dock-stage');
  const handle = dock.querySelector('[data-dock-handle]');
  const collapse = dock.querySelector('[data-dock-collapse]');
  let active = null;
  let collapsed = false;
  let saved;
  let dragging;
  let restoreTimer;
  let temporarilyTucked = false;
  try { saved = JSON.parse(localStorage.getItem('jx-companion-position')); collapsed = localStorage.getItem('jx-companion-collapsed') === 'true'; } catch {}
  const smallScreen = () => innerWidth < 768;
  function move(left, top, persist = false) {
    const rect = dock.getBoundingClientRect();
    const x = Math.max(12, Math.min(left, innerWidth - rect.width - 12));
    const maxTop = Math.max(12, innerHeight - rect.height - 12);
    const headerBottom = document.querySelector('.site-header')?.getBoundingClientRect().bottom ?? 0;
    const minTop = Math.min(maxTop, Math.max(12, headerBottom + 12));
    const y = Math.max(minTop, Math.min(top, maxTop));
    dock.style.left = x + 'px'; dock.style.top = y + 'px'; dock.style.bottom = 'auto';
    if (persist) { saved = { left: x, top: y }; try { localStorage.setItem('jx-companion-position', JSON.stringify(saved)); } catch {} }
  }
  function place() {
    if (!active) return;
    const rect = dock.getBoundingClientRect();
    move(saved?.left ?? 12, saved?.top ?? innerHeight - rect.height - (smallScreen() && collapsed ? 12 : 76));
  }
  function setCollapsed(value, persist = false) {
    collapsed = value;
    stage.hidden = value;
    dock.dataset.collapsed = String(value);
    collapse.textContent = value ? '+' : '−';
    collapse.setAttribute('aria-expanded', String(!value));
    collapse.setAttribute('aria-label', value ? 'Expand companion' : 'Minimize companion');
    collapse.title = value ? 'Expand' : 'Minimize';
    if (persist) { try { localStorage.setItem('jx-companion-collapsed', String(value)); } catch {} }
    place();
    window.dispatchEvent(new CustomEvent('companion-dock-change', { detail: { collapsed: value } }));
  }
  collapse.addEventListener('click', () => {
    clearTimeout(restoreTimer); temporarilyTucked = false;
    setCollapsed(!collapsed, true);
  });
  dock.querySelector('[data-dock-reset]').addEventListener('click', () => {
    saved = undefined;
    try { localStorage.removeItem('jx-companion-position'); } catch {}
    place();
  });
  handle.addEventListener('pointerdown', event => {
    if (event.button !== 0) return;
    const rect = dock.getBoundingClientRect();
    dragging = { x: event.clientX, y: event.clientY, left: rect.left, top: rect.top };
    handle.setPointerCapture(event.pointerId);
    dock.classList.add('is-dragging');
  });
  handle.addEventListener('pointermove', event => {
    if (!dragging) return;
    move(dragging.left + event.clientX - dragging.x, dragging.top + event.clientY - dragging.y);
  });
  function endDrag() {
    if (!dragging) return;
    dragging = undefined; dock.classList.remove('is-dragging');
    const rect = dock.getBoundingClientRect(); move(rect.left, rect.top, true);
  }
  handle.addEventListener('pointerup', endDrag);
  handle.addEventListener('pointercancel', endDrag);
  handle.addEventListener('lostpointercapture', endDrag);
  handle.addEventListener('keydown', event => {
    const vector = { ArrowLeft: [-16, 0], ArrowRight: [16, 0], ArrowUp: [0, -16], ArrowDown: [0, 16] }[event.key];
    if (!vector) return;
    event.preventDefault();
    const rect = dock.getBoundingClientRect(); move(rect.left + vector[0], rect.top + vector[1], true);
  });
  window.addEventListener('companion-status', event => {
    clearTimeout(restoreTimer); temporarilyTucked = false;
    active = event.detail?.kind || null;
    dock.hidden = !active;
    document.body.classList.toggle('has-companion-dock', Boolean(active));
    if (!active) return;
    dock.dataset.kind = active;
    dock.querySelector('[data-dock-name]').textContent = smallScreen() ? 'Pixel' : 'Pixel Weaver';
    const target = document.getElementById('pixel-weaver-pet');
    if (target && target.parentElement !== stage) stage.append(target);
    setCollapsed(collapsed);
  });
  window.addEventListener('research-guide-panel', event => {
    if (active && event.detail.open && smallScreen()) setCollapsed(true);
  });
  window.addEventListener('scroll', () => {
    if (!active || dragging) return;
    if (smallScreen()) { if (!collapsed) setCollapsed(true); return; }
    if (!collapsed) { temporarilyTucked = true; setCollapsed(true); }
    if (temporarilyTucked) {
      clearTimeout(restoreTimer);
      restoreTimer = setTimeout(() => { if (active && temporarilyTucked) { temporarilyTucked = false; setCollapsed(false); } }, 900);
    }
  }, { passive: true });
  window.addEventListener('resize', place, { passive: true });
  window.addEventListener('pagehide', () => clearTimeout(restoreTimer), { once: true });
}
