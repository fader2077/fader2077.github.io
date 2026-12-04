const kinds = new Set(['all', 'publication', 'project', 'material']);
const labels = { publication: 'Publication', project: 'Project', material: 'Related material' };
const cleanQuery = value => String(value || '').trim().slice(0, 500);
const cleanKind = value => kinds.has(value) ? value : 'all';

export function normalizeSearchQuery(value) {
  return cleanQuery(value).normalize('NFKC').toLocaleLowerCase();
}

/** Every query term must occur; this also supports Chinese substring queries. */
export function searchRecords(records, query = '', kind = 'all') {
  const terms = normalizeSearchQuery(query).split(/\s+/).filter(Boolean);
  const selected = cleanKind(kind);
  return records.filter(record => {
    if (selected !== 'all' && record.kind !== selected) return false;
    const text = [record.title, record.summary, record.text, record.year].filter(value => value != null).join(' ').normalize('NFKC').toLocaleLowerCase();
    return terms.every(term => text.includes(term));
  });
}

export function readSearchState(search) {
  const params = new URLSearchParams(search);
  return { query: cleanQuery(params.get('q')), kind: cleanKind(params.get('kind')) };
}

export function writeSearchState(url, state = {}) {
  const next = new URL(String(url), globalThis.location?.href || 'https://portfolio.invalid/');
  const query = cleanQuery(state.query);
  const kind = cleanKind(state.kind);
  if (query) next.searchParams.set('q', query);
  else next.searchParams.delete('q');
  if (kind !== 'all') next.searchParams.set('kind', kind);
  else next.searchParams.delete('kind');
  return next;
}

/** Index destinations are local site links, never executable or external URLs. */
export function safeResultURL(value, base) {
  if (typeof value !== 'string' || !value.trim()) return null;
  try {
    const root = new URL(base);
    const target = new URL(value, root);
    if (!['http:', 'https:', 'file:'].includes(target.protocol) || target.origin !== root.origin) return null;
    return target.href;
  } catch { return null; }
}

/** One lazy index request serves the header dialog and the permanent search page. */
export function initSiteSearch(documentRoot = document) {
  const dialog = documentRoot.querySelector('[data-site-search-dialog]');
  const page = documentRoot.querySelector('[data-site-search-page]');
  if (!dialog && !page) return;
  const view = documentRoot.defaultView;
  const siteRoot = new URL('../../', import.meta.url);
  const indexURL = new URL('assets/data/search-index.json', siteRoot);
  const searchPageURL = new URL('search.html', siteRoot);
  const panels = [];
  let indexPromise;
  let returnFocus;
  let previousOverflow = '';
  const loadIndex = retry => {
    if (retry) indexPromise = undefined;
    if (!indexPromise) indexPromise = view.fetch(indexURL).then(response => {
      if (!response.ok) throw new Error('Search index could not load');
      return response.json();
    }).then(index => {
      if (!Array.isArray(index.records)) throw new Error('Search index has no records');
      return index.records;
    }).catch(error => { indexPromise = undefined; throw error; });
    return indexPromise;
  };

  const bindPanel = (panel, standalone) => {
    if (panel.dataset.siteSearchReady === 'true') return;
    panel.dataset.siteSearchReady = 'true';
    const input = panel.querySelector('[data-site-search-input]');
    const kind = panel.querySelector('[data-site-search-kind]');
    const results = panel.querySelector('[data-site-search-results]');
    const status = panel.querySelector('[data-site-search-status]');
    const form = panel.querySelector('[data-site-search-form]');
    const share = panel.querySelector('[data-site-search-share]');
    if (!input || !results || !status) return;
    let revision = 0;
    let pendingURL;
    const state = () => ({ query: cleanQuery(input.value), kind: cleanKind(kind?.value) });
    const syncShare = () => {
      if (share) share.href = writeSearchState(searchPageURL, state()).href;
    };
    const persist = () => {
      clearTimeout(pendingURL);
      if (!standalone) return;
      const next = writeSearchState(view.location.href, state());
      if (next.href !== view.location.href) view.history.pushState(null, '', next);
    };
    const render = async (retry = false) => {
      const request = ++revision;
      syncShare();
      status.textContent = 'Loading search…';
      panel.setAttribute('aria-busy', 'true');
      try {
        const records = await loadIndex(retry);
        if (request !== revision) return;
        const current = state();
        const matches = searchRecords(records, current.query, current.kind);
        const fragment = documentRoot.createDocumentFragment();
        let shown = 0;
        for (const record of matches) {
          const href = safeResultURL(record.url, siteRoot);
          if (!href) continue;
          const article = documentRoot.createElement('article');
          article.className = 'site-search-result';
          const meta = documentRoot.createElement('p');
          meta.className = 'site-search-result-meta';
          meta.textContent = [labels[record.kind] || 'Record', record.year].filter(Boolean).join(' / ');
          const title = documentRoot.createElement('h3');
          const link = documentRoot.createElement('a');
          link.href = href;
          link.textContent = record.title || 'Untitled record';
          title.append(link);
          const summary = documentRoot.createElement('p');
          summary.textContent = record.summary || '';
          article.append(meta, title, summary);
          fragment.append(article);
          shown++;
        }
        results.replaceChildren(fragment);
        if (!shown) {
          const message = documentRoot.createElement('p');
          message.className = 'site-search-empty';
          message.textContent = 'No matching records. Try fewer words or choose all content.';
          results.append(message);
        }
        status.textContent = `${shown} ${shown === 1 ? 'result' : 'results'}${current.query ? ` for “${current.query}”` : ' across the portfolio'}`;
      } catch {
        if (request !== revision) return;
        status.textContent = 'Search could not load. Please try again.';
        const retryButton = documentRoot.createElement('button');
        retryButton.type = 'button';
        retryButton.className = 'site-search-retry';
        retryButton.textContent = 'Retry search';
        retryButton.addEventListener('click', () => void render(true));
        results.replaceChildren(retryButton);
      } finally {
        if (request === revision) panel.removeAttribute('aria-busy');
      }
    };
    const restore = () => {
      clearTimeout(pendingURL);
      const restored = readSearchState(view.location.search);
      input.value = restored.query;
      if (kind) kind.value = restored.kind;
      void render();
    };
    input.addEventListener('input', () => {
      void render();
      clearTimeout(pendingURL);
      if (standalone) pendingURL = setTimeout(persist, 250);
    });
    input.addEventListener('change', persist);
    kind?.addEventListener('change', () => { persist(); void render(); });
    form?.addEventListener('submit', event => { event.preventDefault(); persist(); void render(); });
    if (standalone) {
      view.addEventListener('popstate', restore);
      restore();
    } else syncShare();
    panels.push({ panel, input, render });
  };
  if (page) bindPanel(page, true);
  if (dialog) {
    bindPanel(dialog, false);
    const controller = panels.find(item => item.panel === dialog);
    if (!controller || dialog.dataset.siteSearchDialogBound === 'true') return;
    dialog.dataset.siteSearchDialogBound = 'true';
    const open = opener => {
      if (dialog.open) { controller.input.focus(); return; }
      returnFocus = opener || documentRoot.activeElement;
      previousOverflow = documentRoot.body.style.overflow;
      dialog.showModal();
      documentRoot.body.style.overflow = 'hidden';
      controller.input.focus();
      void controller.render();
    };
    for (const launcher of documentRoot.querySelectorAll('[data-site-search-open]')) launcher.addEventListener('click', event => {
      event.preventDefault();
      open(launcher);
    });
    for (const close of dialog.querySelectorAll('[data-site-search-close]')) close.addEventListener('click', () => dialog.close());
    // Search inputs otherwise consume the first Escape to clear their value.
    dialog.addEventListener('keydown', event => {
      if (event.key === 'Escape') {
        event.preventDefault();
        dialog.close();
      }
    });
    dialog.addEventListener('close', () => {
      documentRoot.body.style.overflow = previousOverflow;
      if (returnFocus?.isConnected) returnFocus.focus();
    });
    dialog.addEventListener('click', event => {
      const rect = dialog.getBoundingClientRect();
      if (event.target === dialog && (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom)) dialog.close();
    });
    documentRoot.addEventListener('keydown', event => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault();
        open(documentRoot.activeElement);
      }
    });
  }
}
