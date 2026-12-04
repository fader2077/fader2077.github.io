const fields = { category: 'type', status: 'status', year: 'year' };
const emptyState = () => ({ category: 'all', status: 'all', year: 'all', search: '' });
const cleanQuery = value => String(value || '').trim().slice(0, 500);

/** Only values advertised by the current page are restored from its URL. */
export function readFilterState(search, allowed = {}) {
  const params = new URLSearchParams(search);
  const state = emptyState();
  for (const [field, parameter] of Object.entries(fields)) {
    const value = params.get(parameter);
    if (value && [...(allowed[field] || [])].map(String).includes(value)) state[field] = value;
  }
  state.search = cleanQuery(params.get('q'));
  return state;
}

/** Return a new URL, owning only type/status/year/q and leaving its hash intact. */
export function writeFilterState(url, state = {}) {
  const next = new URL(String(url), globalThis.location?.href || 'https://portfolio.invalid/');
  for (const [field, parameter] of Object.entries(fields)) {
    const value = String(state[field] || 'all');
    const valid = field === 'year' ? /^\d{4}(?:[-–]\d{4})?$/.test(value) : /^[a-z0-9][a-z0-9_-]{0,63}$/.test(value);
    if (value !== 'all' && valid) next.searchParams.set(parameter, value);
    else next.searchParams.delete(parameter);
  }
  const query = cleanQuery(state.search);
  if (query) next.searchParams.set('q', query);
  else next.searchParams.delete('q');
  return next;
}

/** Bind the existing filter controls; call update(state) for hydration and changes. */
export function initShareableFilters(scope, update, options = {}) {
  if (!scope || scope.dataset.shareableFiltersReady === 'true') return;
  scope.dataset.shareableFiltersReady = 'true';
  const view = scope.ownerDocument.defaultView;
  const input = scope.querySelector('[data-filter-search]');
  const selects = [...scope.querySelectorAll('[data-filter-select]')];
  const groups = [...scope.querySelectorAll('[data-filter-group]')];
  const allowed = {};
  for (const select of selects) allowed[select.dataset.filterSelect] = [...select.options].map(option => option.value);
  for (const group of groups) allowed[group.dataset.filterGroup] = [...group.querySelectorAll('[data-filter]')].map(button => button.dataset.filter);
  let state;
  let pendingSearch;

  const render = () => {
    if (input) input.value = state.search;
    for (const select of selects) select.value = state[select.dataset.filterSelect];
    for (const group of groups) for (const button of group.querySelectorAll('[data-filter]')) {
      const selected = button.dataset.filter === state[group.dataset.filterGroup];
      button.classList.toggle('selected', selected);
      button.setAttribute('aria-pressed', String(selected));
    }
    update({ ...state });
  };
  const persist = () => {
    clearTimeout(pendingSearch);
    const next = writeFilterState(view.location.href, state);
    if (next.href !== view.location.href) view.history.pushState(null, '', next);
  };
  const restore = () => {
    clearTimeout(pendingSearch);
    state = readFilterState(view.location.search, allowed);
    render();
  };
  input?.addEventListener('input', () => {
    state.search = cleanQuery(input.value);
    // Preserve typing and caret position while results update immediately.
    update({ ...state });
    clearTimeout(pendingSearch);
    pendingSearch = setTimeout(persist, options.debounceMs ?? 250);
  });
  input?.addEventListener('change', persist);
  for (const select of selects) select.addEventListener('change', () => {
    state[select.dataset.filterSelect] = select.value;
    render();
    persist();
  });
  for (const group of groups) group.addEventListener('click', event => {
    const button = event.target.closest('[data-filter]');
    if (!button || !group.contains(button)) return;
    state[group.dataset.filterGroup] = button.dataset.filter;
    render();
    persist();
  });
  for (const button of scope.querySelectorAll('[data-filter-reset]')) button.addEventListener('click', event => {
    event.preventDefault();
    state = emptyState();
    render();
    persist();
  });
  view.addEventListener('popstate', restore);
  restore();
  return { getState: () => ({ ...state }) };
}
