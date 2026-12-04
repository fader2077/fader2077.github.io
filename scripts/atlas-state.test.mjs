import test from 'node:test';
import assert from 'node:assert/strict';
import {
  connectedNodeIds,
  filterAtlasNodes,
  readAtlasState,
  selectableYears,
  writeAtlasState,
} from '../assets/js/atlas-state.mjs';
import {
  buildAtlasView,
  createSceneSafely,
  detailForNode,
  historyModeForAction,
  nextStateForSelection,
  nextVisibleRecordId,
} from '../assets/js/research-atlas.js';

const nodes = [
  { id: 'pub-1', kind: 'publication', title: 'Zoom Robustness', summary: 'Scale stable aerial scenes', year: '2026' },
  { id: 'project-a', kind: 'project', title: 'Graph RAG', summary: 'Evidence retrieval', year: '2025–2026' },
  { id: 'material-1', kind: 'evidence', title: 'Conference Record', summary: 'Oral presentation', year: '2024' },
];
const allowed = {
  types: new Set(['publication', 'project', 'result', 'code', 'evidence']),
  years: new Set(selectableYears(nodes)),
  nodes: new Set(nodes.map((node) => node.id)),
};

test('valid Atlas URL state roundtrips while unrelated parameters and hash survive', () => {
  const state = readAtlasState('?utm_source=cv&type=project&year=2025%E2%80%932026&q=Graph&node=project-a', allowed);
  assert.deepEqual(state, { type: 'project', year: '2025–2026', q: 'Graph', node: 'project-a' });
  assert.equal(
    writeAtlasState('https://example.test/atlas.html?utm_source=cv#records', state),
    'https://example.test/atlas.html?utm_source=cv&type=project&year=2025%E2%80%932026&q=Graph&node=project-a#records',
  );
});

test('unknown state is discarded and long search text is trimmed to 500 characters', () => {
  const state = readAtlasState(`?type=paper&year=1999&node=missing&q=${'x'.repeat(520)}`, allowed);
  assert.equal(state.type, 'all');
  assert.equal(state.year, 'all');
  assert.equal(state.node, '');
  assert.equal(state.q.length, 500);
});

test('default Atlas state removes only owned URL parameters', () => {
  const next = writeAtlasState(
    'https://example.test/atlas.html?type=project&year=2024&q=x&node=project-a&utm_medium=profile#map',
    { type: 'all', year: 'all', q: '', node: '' },
  );
  assert.equal(next, 'https://example.test/atlas.html?utm_medium=profile#map');
});

test('filters use normalized case-insensitive all-term matching without mutating records', () => {
  const snapshot = structuredClone(nodes);
  const filtered = filterAtlasNodes(nodes, { type: 'project', year: '2025–2026', q: 'graph evidence', node: '' });
  assert.deepEqual(filtered.map((node) => node.id), ['project-a']);
  assert.deepEqual(nodes, snapshot);
  assert.deepEqual(
    filterAtlasNodes(nodes, { type: 'all', year: 'all', q: 'ＺＯＯＭ aerial', node: '' }).map((node) => node.id),
    ['pub-1'],
  );
});

test('neighbor lookup is symmetric and excludes the selected node', () => {
  const links = [
    { source: 'pub-1', target: 'project-a' },
    { source: 'material-1', target: 'pub-1' },
    { source: 'pub-1', target: 'project-a' },
  ];
  assert.deepEqual(connectedNodeIds(links, 'pub-1'), ['material-1', 'project-a']);
  assert.deepEqual(connectedNodeIds(links, 'project-a'), ['pub-1']);
});

test('selectable years retain ranges once and order newest first', () => {
  assert.deepEqual(selectableYears([...nodes, { ...nodes[1], id: 'project-b' }]), ['2026', '2025–2026', '2024']);
});

test('Atlas view drops an invisible selection and reports filtered records', () => {
  const data = {
    nodes,
    links: [{ source: 'pub-1', target: 'project-a', kind: 'publication-project', label: 'Related work' }],
  };
  const view = buildAtlasView(data, { type: 'evidence', year: 'all', q: '', node: 'pub-1' });
  assert.equal(view.selectedId, '');
  assert.deepEqual(view.visibleNodes.map((node) => node.id), ['material-1']);
  assert.equal(view.count, 1);
});

test('selected detail orders connected records by kind, newest year, then title', () => {
  const extended = [
    ...nodes,
    { id: 'code-a', kind: 'code', title: 'Repository', summary: 'Source', year: '2025' },
  ];
  const data = {
    nodes: extended,
    links: [
      { source: 'pub-1', target: 'material-1', kind: 'record-evidence', label: 'Proof' },
      { source: 'code-a', target: 'pub-1', kind: 'record-code', label: 'Code' },
      { source: 'pub-1', target: 'project-a', kind: 'publication-project', label: 'Project' },
    ],
  };
  const detail = detailForNode(data, 'pub-1');
  assert.equal(detail.node.id, 'pub-1');
  assert.deepEqual(detail.connected.map((item) => item.node.id), ['project-a', 'code-a', 'material-1']);
  assert.deepEqual(detail.connected.map((item) => item.label), ['Project', 'Code', 'Proof']);
  assert.equal(detailForNode(data, 'missing'), null);
});

test('relationship selection clears filters that would hide the selected record', () => {
  const state = { type: 'publication', year: '2026', q: 'zoom', node: 'pub-1' };
  assert.deepEqual(nextStateForSelection(state, nodes[1]), {
    type: 'all', year: 'all', q: '', node: 'project-a',
  });
});

test('deliberate filter and reset actions create browser history entries', () => {
  for (const action of ['type', 'year', 'reset', 'selection']) {
    assert.equal(historyModeForAction(action), 'push');
  }
  assert.equal(historyModeForAction('search'), 'replace');
  assert.equal(historyModeForAction('hydrate'), 'none');
});

test('keyboard navigation cycles visible records and Escape clears selection', () => {
  const ids = ['pub-1', 'project-a', 'material-1'];
  assert.equal(nextVisibleRecordId(ids, 'pub-1', 'ArrowRight'), 'project-a');
  assert.equal(nextVisibleRecordId(ids, 'pub-1', 'ArrowLeft'), 'material-1');
  assert.equal(nextVisibleRecordId(ids, 'project-a', 'Escape'), '');
});

test('scene construction failure returns a complete no-op fallback', async () => {
  const result = await createSceneSafely(async () => { throw new Error('WebGL unavailable'); }, {});
  assert.equal(result.enhanced, false);
  assert.match(result.error.message, /WebGL unavailable/);
  for (const method of ['setVisibleIds', 'selectNode', 'clearSelection', 'setHoveredId', 'setMotionAllowed', 'setTheme', 'resetView', 'destroy']) {
    assert.equal(typeof result.scene[method], 'function');
  }
});
