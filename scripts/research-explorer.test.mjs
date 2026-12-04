import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';

const project = new URL('../', import.meta.url);
const moduleURL = new URL('assets/js/research-explorer.js', project);
let api = null;
try { api = await import(moduleURL); } catch (error) {
  if (error.code !== 'ERR_MODULE_NOT_FOUND') throw error;
}
const requireAPI = () => assert.ok(api, 'The source-grounded research explorer module must exist.');
const readJSON = async () => JSON.parse(await readFile(new URL('assets/data/explorable-results.json', project), 'utf8'));
const csv = await readFile(new URL('assets/data/research/zelpha-final-results.csv', project), 'utf8');

test('CSV parsing retains quoted commas, newlines and escaped quotes', () => {
  requireAPI();
  assert.deepEqual(api.parseCSV('model,note\r\n"Model, A","a ""quoted""\nnote"\r\n'), [
    { model: 'Model, A', note: 'a "quoted"\nnote' }
  ]);
});

test('five-seed means use fractions as percentages and preserve the negative result', () => {
  requireAPI();
  const rows = api.aggregateZelphaCSV(csv);
  assert.equal(rows.length, 14);
  const b2 = rows.find(row => row.id === 'repvgg_b2.rvgg_in1k');
  assert.deepEqual(b2.values, {
    baseline_robust_accuracy: 43.286, zelpha_robust_accuracy: 28.288, robust_gain: -14.998,
    baseline_scale1_accuracy: 76.202, zelpha_scale1_accuracy: 54.796
  });
  assert.equal(rows.filter(row => row.values.robust_gain > 0).length, 9);
  assert.ok(Math.abs(rows.reduce((sum, row) => sum + row.values.robust_gain, 0) / 14 - 5.67) < 1e-10);
  for (const row of rows.filter(row => row.id.startsWith('inception_next_'))) {
    assert.equal(row.values.baseline_robust_accuracy, 4.76);
    assert.equal(row.values.zelpha_robust_accuracy, 4.76);
    assert.equal(row.values.robust_gain, 0);
  }
});

test('incomplete seed pairs, duplicate runs and invalid numbers are rejected', () => {
  requireAPI();
  const lines = csv.trim().split(/\r?\n/);
  assert.throws(() => api.aggregateZelphaCSV(lines.slice(0, -1).join('\n')), /five|seed/i);
  assert.throws(() => api.aggregateZelphaCSV(`${csv.trim()}\n${lines[1]}`), /duplicate/i);
  assert.throws(() => api.aggregateZelphaCSV(csv.replace('0.3595,True', 'NaN,True')), /number|finite|invalid/i);
});

test('the local data and original CSV download retain every source row', async () => {
  requireAPI();
  const data = await readJSON();
  const dataset = data.datasets.find(item => item.id === 'pub-1');
  assert.equal(data.schemaVersion, 1);
  assert.equal(dataset.aggregation.rowCount, 140);
  assert.deepEqual(dataset.aggregation.seeds, [222, 333, 444, 555, 666]);
  assert.deepEqual(dataset.rows, api.aggregateZelphaCSV(csv));
  const download = await readFile(new URL(dataset.download.href.replace(/^\//, ''), project));
  assert.equal(createHash('sha256').update(download).digest('hex'), '4d14e81530ee200e13b3529ddf1bcbd5b25b515b4c8cd95a85b17ffe9f6c9af7');
  assert.equal(dataset.source.sha256, '4d14e81530ee200e13b3529ddf1bcbd5b25b515b4c8cd95a85b17ffe9f6c9af7');
});

test('metric switching returns actual clean-scale or gain values and all models by default', async () => {
  requireAPI();
  const dataset = (await readJSON()).datasets.find(item => item.id === 'pub-1');
  assert.equal(api.getMetricRows(dataset, 'robust').length, 14);
  const gain = api.getMetricRows(dataset, 'gain', 'repvgg_b2.rvgg_in1k');
  assert.equal(gain.length, 1);
  assert.deepEqual(gain[0].series.map(item => item.value), [-14.998]);
  const scale = api.getMetricRows(dataset, 'scale1', 'deit3_small_patch16_224.fb_in1k');
  assert.deepEqual(scale[0].series.map(item => item.value), [94.794, 96.984]);
  assert.deepEqual(api.getChartDomain(dataset.metrics[0], api.getMetricRows(dataset, 'robust')), [0, 100]);
  const domain = api.getChartDomain(dataset.metrics.find(item => item.id === 'gain'), api.getMetricRows(dataset, 'gain'));
  assert.ok(domain[0] <= -14.998 && domain[1] >= 20.714, 'Gain domain must show the entire decline and improvement.');
  assert.throws(() => api.getMetricRows(dataset, 'invented'), /metric/i);
  assert.throws(() => api.getMetricRows(dataset, 'robust', 'invented'), /model/i);
});

test('publication chart values match all original canonical rows with their actual units', async () => {
  requireAPI();
  const data = await readJSON();
  const canonical = JSON.parse(await readFile(new URL('assets/data/portfolio.json', project), 'utf8'));
  for (const id of ['pub-3', 'pub-4', 'pub-9']) {
    const source = canonical.publications.find(item => item.id === id).results;
    const chart = data.datasets.find(item => item.id === id);
    assert.equal(chart.rows.length, source.rows.length);
    for (const [index, row] of source.rows.entries()) {
      assert.equal(chart.rows[index].label, row[0]);
      assert.deepEqual(Object.values(chart.rows[index].values), row.slice(1).map(Number));
    }
  }
  const aiot = data.datasets.find(item => item.id === 'pub-4');
  assert.equal(api.getMetricRows(aiot, 'p')[1].series[0].value, 0.00077);
  assert.equal(aiot.metrics.find(metric => metric.id === 'p').unit, 'p-value');
});

test('selected CSV preserves precise values, units and negative signs', async () => {
  requireAPI();
  const dataset = (await readJSON()).datasets.find(item => item.id === 'pub-1');
  const result = api.metricRowsToCSV(dataset, 'gain', 'repvgg_b2.rvgg_in1k');
  assert.equal(result, 'Model,Metric,Unit,Series,Value\r\nrepvgg_b2.rvgg_in1k,Robust accuracy gain,pp,ZELPHA minus Vanilla,-14.998\r\n');
});

test('pages without explorer containers do not fetch data', async () => {
  requireAPI();
  const fetchOriginal = globalThis.fetch;
  globalThis.fetch = () => { throw new Error('Unexpected request without an explorer'); };
  try {
    assert.deepEqual(await api.initResearchExplorers({ querySelectorAll: () => [] }), []);
  } finally { globalThis.fetch = fetchOriginal; }
});
