import { test } from 'node:test';
import assert from 'node:assert/strict';
import { matchesFilters } from '../assets/js/filters.mjs';
test('publication year, status and type apply together', () => {
  const record = {year:'2026',status:'review',category:'journal',search:'Edge intelligence EEG'};
  assert.equal(matchesFilters(record,{year:'2026',status:'published'}),false);
  assert.equal(matchesFilters(record,{year:2026,status:'review',category:'journal'}),true);
  assert.equal(matchesFilters(record,{year:'2025',status:'review'}),false);
});
test('search matches every term and has an empty-result path', () => {
  const record = {category:'agents',search:'Scientific Storytelling LangGraph React FFmpeg'};
  assert.equal(matchesFilters(record,{category:'agents',search:'  LANGGRAPH  react  '}),true);
  assert.equal(matchesFilters(record,{category:'all',search:'LangGraph missingword'}),false);
  assert.equal(matchesFilters(record,{search:'   '}),true);
});
