import { test } from 'node:test';
import assert from 'node:assert/strict';

const api = await import('../assets/js/filter-state.mjs').catch(error => {
  if (error.code === 'ERR_MODULE_NOT_FOUND') return {};
  throw error;
});
const allowed = { category: ['all', 'journal', 'conference'], status: ['all', 'published', 'review'], year: ['all', '2026', '2025'] };

test('shared filters hydrate all constraints and a decoded multilingual query', () => {
  assert.equal(typeof api.readFilterState, 'function', 'filter URL reader is implemented');
  assert.deepEqual(api.readFilterState('?type=journal&status=review&year=2026&q=EEG+%E9%82%8A%E7%B7%A3', allowed), {
    category: 'journal', status: 'review', year: '2026', search: 'EEG 邊緣'
  });
});

test('unknown filter values fall back independently without blocking a valid query', () => {
  assert.equal(typeof api.readFilterState, 'function');
  assert.deepEqual(api.readFilterState('?type=unknown&status=published&year=2099&q=  ocular  ', allowed), {
    category: 'all', status: 'published', year: 'all', search: 'ocular'
  });
});

test('constraints without a declared page option cannot hide every record', () => {
  assert.equal(typeof api.readFilterState, 'function');
  assert.deepEqual(api.readFilterState('?type=journal&year=2026'), {
    category: 'all', status: 'all', year: 'all', search: ''
  });
});

test('sharing filters preserves unrelated query parameters and the page anchor', () => {
  assert.equal(typeof api.writeFilterState, 'function');
  const url = api.writeFilterState('https://portfolio.test/publications.html?ref=lab&year=2025#selected', {
    category: 'journal', status: 'review', year: '2026', search: 'Graph RAG'
  });
  assert.equal(url.href, 'https://portfolio.test/publications.html?ref=lab&year=2026&type=journal&status=review&q=Graph+RAG#selected');
  assert.deepEqual(api.readFilterState(url.search, allowed), { category: 'journal', status: 'review', year: '2026', search: 'Graph RAG' });
});

test('reset removes every owned parameter and does not mutate the supplied URL', () => {
  assert.equal(typeof api.writeFilterState, 'function');
  const original = new URL('https://portfolio.test/publications.html?type=journal&type=conference&q=EEG&status=review&year=2026&utm_source=cv#papers');
  assert.equal(api.writeFilterState(original, {}).href, 'https://portfolio.test/publications.html?utm_source=cv#papers');
  assert.equal(original.searchParams.get('q'), 'EEG');
});

test('query text stays bounded and malformed parameter values are omitted when sharing', () => {
  assert.equal(typeof api.writeFilterState, 'function');
  const result = api.writeFilterState('https://portfolio.test/projects.html', { category: '<script>', year: 'yesterday', search: 'x'.repeat(800) });
  assert.equal(result.searchParams.has('type'), false);
  assert.equal(result.searchParams.has('year'), false);
  assert.equal(result.searchParams.get('q').length, 500);
});

test('year ranges advertised by related-material controls survive shared URL roundtrips', () => {
  const result = api.writeFilterState('https://portfolio.test/evidence.html', { year: '2023–2025' });
  assert.equal(result.searchParams.get('year'), '2023–2025');
  assert.equal(api.readFilterState(result.search, { year: ['all', '2023–2025'] }).year, '2023–2025');
});
