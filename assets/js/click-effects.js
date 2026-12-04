// Small, bounded click bursts; no animation loop or external assets.
export function initClickEffects({ isMotionRestricted, motionPreference }) {
  const toggle = document.getElementById('click-effects-toggle');
  let enabled = true;
  try { enabled = localStorage.getItem('jx-click-effects') !== 'off'; } catch {}
  if (toggle) toggle.checked = enabled;
  const bursts = new Map();
  const layers = new Map();
  const icons = ['💜', '✦', '☺', '♡', '✨', '✧'];
  let sequence = 0;

  function remove(burst) {
    clearTimeout(bursts.get(burst));
    bursts.delete(burst);
    const layer = burst.parentElement;
    burst.remove();
    if (layer && !layer.childElementCount) {
      for (const [host, current] of layers) if (current === layer) layers.delete(host);
      layer.remove();
    }
  }
  function clear() { for (const burst of bursts.keys()) remove(burst); }
  function sync() { if (!enabled || isMotionRestricted()) clear(); }
  toggle?.addEventListener('change', () => {
    enabled = toggle.checked;
    try { localStorage.setItem('jx-click-effects', enabled ? 'on' : 'off'); } catch {}
    sync();
  });
  document.getElementById('motion-toggle')?.addEventListener('change', sync);
  motionPreference.addEventListener('change', sync);
  document.addEventListener('visibilitychange', () => { if (document.hidden) clear(); });
  window.addEventListener('pagehide', clear);

  document.addEventListener('click', event => {
    if (!enabled || isMotionRestricted() || event.button !== 0 || event.detail === 0) return;
    const target = event.target instanceof Element ? event.target : null;
    if (!target || target.closest('input, textarea, select, label, [contenteditable]:not([contenteditable="false"])')) return;
    if (!window.getSelection()?.isCollapsed) return;
    if (bursts.size >= 8) remove(bursts.keys().next().value);
    // Modal dialogs occupy the top layer; their effects must live inside them too.
    const dialog = target.closest('dialog[open]');
    const host = dialog || document.body;
    let layer = layers.get(host);
    if (!layer) {
      layer = document.createElement('div');
      layer.className = 'click-effects-layer';
      layer.setAttribute('aria-hidden', 'true');
      host.append(layer);
      layers.set(host, layer);
    }
    const bounds = layer.getBoundingClientRect();
    const burst = document.createElement('span');
    burst.className = 'click-burst';
    burst.style.left = (event.clientX - bounds.left) + 'px';
    burst.style.top = (event.clientY - bounds.top) + 'px';
    const ring = document.createElement('span');
    ring.className = 'click-burst-ring';
    burst.append(ring);
    for (let i = 0; i < 6; i++) {
      const particle = document.createElement('span');
      particle.className = 'click-burst-particle';
      particle.textContent = i === 0 ? icons[sequence % icons.length] : ['✦', '♡', '✧'][i % 3];
      const angle = (i / 6) * Math.PI * 2 + sequence * 0.45;
      const distance = i === 0 ? 46 : 28 + Math.random() * 22;
      particle.style.setProperty('--burst-x', Math.cos(angle) * distance + 'px');
      particle.style.setProperty('--burst-y', Math.sin(angle) * distance - 30 + 'px');
      particle.style.setProperty('--burst-turn', (Math.random() * 50 - 25) + 'deg');
      particle.style.fontSize = i === 0 ? '23px' : (11 + i % 3 * 3) + 'px';
      burst.append(particle);
    }
    sequence++;
    layer.append(burst);
    bursts.set(burst, setTimeout(() => remove(burst), 1000));
  }, { passive: true });
}
