/** Homepage section jumps and reading position; no animation preference is changed. */
export function initHomeReading(root = document) {
  const reader = root.querySelector('[data-home-reading]');
  if (!reader) return;
  const view = root.defaultView;
  const sections = [...root.querySelectorAll('[data-home-section]')];
  const links = [...reader.querySelectorAll('[data-reading-link]')];
  const progress = reader.querySelector('[data-reading-progress]');
  const label = reader.querySelector('[data-reading-current]');
  let queued = false;
  let current;
  const update = () => {
    queued = false;
    const bottom = reader.getBoundingClientRect().bottom + 40;
    let active;
    for (const section of sections) if (section.getBoundingClientRect().top <= bottom) active = section;
    if (active !== current) {
      current = active;
      label.textContent = active ? 'Now reading: ' + active.dataset.homeSection : 'Explore the research';
      for (const link of links) {
        const selected = active && link.dataset.readingLink === active.id;
        if (selected) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
        if (selected) {
          const nav = link.parentElement;
          const rect = link.getBoundingClientRect();
          const bounds = nav.getBoundingClientRect();
          if (rect.right > bounds.right) nav.scrollLeft += rect.right - bounds.right + 8;
          else if (rect.left < bounds.left) nav.scrollLeft -= bounds.left - rect.left + 8;
        }
      }
    }
    const main = root.querySelector('main');
    const start = main.getBoundingClientRect().top + view.scrollY;
    const distance = Math.max(1, main.scrollHeight - view.innerHeight);
    const percent = Math.round(Math.min(100, Math.max(0, (view.scrollY - start) / distance * 100)));
    progress.setAttribute('aria-valuenow', String(percent));
    progress.firstElementChild.style.width = percent + '%';
  };
  const schedule = () => { if (!queued) { queued = true; view.requestAnimationFrame(update); } };
  view.addEventListener('scroll', schedule, { passive: true });
  view.addEventListener('resize', schedule, { passive: true });
  root.addEventListener('toggle', schedule, true);
  if ('ResizeObserver' in view) new view.ResizeObserver(schedule).observe(root.querySelector('main'));
  update();
}
