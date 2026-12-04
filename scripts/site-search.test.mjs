import { test } from 'node:test';
import assert from 'node:assert/strict';

const api = await import('../assets/js/site-search.js').catch(error => {
  if (error.code === 'ERR_MODULE_NOT_FOUND') return {};
  throw error;
});
const records = [
  { id: 'eeg', kind: 'publication', title: 'Resilient EEG', summary: 'Edge intelligence', text: 'EEG privacy healthcare 邊緣智慧', year: '2026', url: 'paper-eeg.html' },
  { id: 'kg', kind: 'project', title: 'Graph RAG', summary: 'Evidence-grounded retrieval', text: 'LangGraph Python knowledge graph', year: '2025', url: 'projects.html#dialog-kg' },
  { id: 'award', kind: 'material', title: 'Research award', summary: 'Conference recognition', text: 'EEG research honours 研究獎項', year: '2026', url: 'evidence.html#award' }
];

test('search requires every term across title, summary, and text regardless of case', () => {
  assert.equal(typeof api.searchRecords, 'function', 'site search matching is implemented');
  assert.deepEqual(api.searchRecords(records, '  EEG  EDGE ').map(record => record.id), ['eeg']);
  assert.deepEqual(api.searchRecords(records, 'EEG missingword'), []);
});

test('Chinese substrings and compatibility Unicode match without a tokenizer library', () => {
  assert.equal(typeof api.searchRecords, 'function');
  assert.deepEqual(api.searchRecords(records, '邊緣').map(record => record.id), ['eeg']);
  assert.deepEqual(api.searchRecords(records, 'ｇｒａｐｈ').map(record => record.id), ['kg']);
});

test('kind filtering is combined with query terms and an empty query browses all records', () => {
  assert.equal(typeof api.searchRecords, 'function');
  assert.deepEqual(api.searchRecords(records, 'eeg', 'material').map(record => record.id), ['award']);
  assert.deepEqual(api.searchRecords(records, '', 'project').map(record => record.id), ['kg']);
  assert.equal(api.searchRecords(records, '').length, 3);
  assert.equal(api.searchRecords(records, '', 'unknown').length, 3);
});

test('year metadata is searchable and input records retain their original order', () => {
  assert.equal(typeof api.searchRecords, 'function');
  assert.deepEqual(api.searchRecords(records, '2026').map(record => record.id), ['eeg', 'award']);
  assert.deepEqual(records.map(record => record.id), ['eeg', 'kg', 'award']);
});

test('missing index fields do not crash search or match absent text', () => {
  assert.equal(typeof api.searchRecords, 'function');
  assert.deepEqual(api.searchRecords([{ id: 'empty', kind: 'material' }], 'undefined'), []);
});

test('search page URLs roundtrip query and kind while retaining unrelated parameters', () => {
  assert.equal(typeof api.writeSearchState, 'function');
  const result = api.writeSearchState('https://portfolio.test/search.html?ref=cv#results', { query: '知識 Graph', kind: 'publication' });
  assert.equal(result.href, 'https://portfolio.test/search.html?ref=cv&q=%E7%9F%A5%E8%AD%98+Graph&kind=publication#results');
  assert.deepEqual(api.readSearchState(result.search), { query: '知識 Graph', kind: 'publication' });
});

test('invalid search kinds fall back and defaults are omitted in shared search URLs', () => {
  assert.equal(typeof api.readSearchState, 'function');
  assert.deepEqual(api.readSearchState('?kind=javascript%3Aalert(1)&q=  EEG  '), { query: 'EEG', kind: 'all' });
  assert.equal(api.writeSearchState('https://portfolio.test/search.html?ref=cv&q=EEG&kind=publication', {}).href, 'https://portfolio.test/search.html?ref=cv');
});

test('search result links allow local pages and anchors while rejecting executable or external URLs', () => {
  assert.equal(typeof api.safeResultURL, 'function');
  assert.equal(api.safeResultURL('paper-eeg.html#results', 'https://portfolio.test/search.html'), 'https://portfolio.test/paper-eeg.html#results');
  assert.equal(api.safeResultURL('javascript:alert(1)', 'https://portfolio.test/search.html'), null);
  assert.equal(api.safeResultURL('https://other.test/page', 'https://portfolio.test/search.html'), null);
  assert.equal(api.safeResultURL('//other.test/page', 'https://portfolio.test/search.html'), null);
});
