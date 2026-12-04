const OWNED_KEYS = ['type', 'year', 'q', 'node'];

function clippedQuery(value) {
  return String(value || '').trim().slice(0, 500);
}

export function selectableYears(nodes) {
  const unique = [...new Set(nodes.map((node) => String(node.year)).filter(Boolean))];
  const key = (value) => {
    const years = value.match(/\d{4}/g)?.map(Number) || [0];
    return [Math.max(...years), /^\d{4}$/.test(value) ? 0 : 1, value];
  };
  return unique.sort((left, right) => {
    const a = key(left);
    const b = key(right);
    return b[0] - a[0] || a[1] - b[1] || a[2].localeCompare(b[2]);
  });
}

export function readAtlasState(search, allowed) {
  const params = new URLSearchParams(search);
  const requestedType = params.get('type') || 'all';
  const requestedYear = params.get('year') || 'all';
  const requestedNode = params.get('node') || '';
  return {
    type: requestedType === 'all' || allowed.types.has(requestedType) ? requestedType : 'all',
    year: requestedYear === 'all' || allowed.years.has(requestedYear) ? requestedYear : 'all',
    q: clippedQuery(params.get('q')),
    node: allowed.nodes.has(requestedNode) ? requestedNode : '',
  };
}

export function writeAtlasState(url, state) {
  const next = new URL(url);
  for (const key of OWNED_KEYS) next.searchParams.delete(key);
  if (state.type && state.type !== 'all') next.searchParams.set('type', state.type);
  if (state.year && state.year !== 'all') next.searchParams.set('year', state.year);
  const q = clippedQuery(state.q);
  if (q) next.searchParams.set('q', q);
  if (state.node) next.searchParams.set('node', state.node);
  return next.toString();
}

function normalizedWords(value) {
  return String(value || '').normalize('NFKC').toLocaleLowerCase().trim().split(/\s+/u).filter(Boolean);
}

export function filterAtlasNodes(nodes, state) {
  const terms = normalizedWords(state.q);
  return nodes.filter((node) => {
    if (state.type && state.type !== 'all' && node.kind !== state.type) return false;
    if (state.year && state.year !== 'all' && String(node.year) !== state.year) return false;
    const haystack = [node.title, node.summary, node.year].join(' ').normalize('NFKC').toLocaleLowerCase();
    return terms.every((term) => haystack.includes(term));
  });
}

export function connectedNodeIds(links, nodeId) {
  const connected = new Set();
  for (const link of links) {
    if (link.source === nodeId && link.target !== nodeId) connected.add(link.target);
    if (link.target === nodeId && link.source !== nodeId) connected.add(link.source);
  }
  return [...connected].sort();
}
