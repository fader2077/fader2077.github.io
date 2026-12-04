// Local, source-backed data only. Parsing exports are shared by the fidelity checks.
const SEEDS = [222, 333, 444, 555, 666];
const DATA_URL = new URL('../data/explorable-results.json', import.meta.url);
const SITE_URL = new URL('../../', import.meta.url);
const initialized = new WeakSet();
const pending = new WeakSet();
let dataRequest;
let instanceNumber = 0;

export function parseCSV(text) {
  const records = [];
  let record = [], field = '', quoted = false;
  const input = String(text).replace(/^\uFEFF/, '');
  for (let index = 0; index < input.length; index += 1) {
    const character = input[index];
    if (character === '"') {
      if (quoted && input[index + 1] === '"') { field += '"'; index += 1; }
      else quoted = !quoted;
    } else if (character === ',' && !quoted) { record.push(field); field = ''; }
    else if ((character === '\r' || character === '\n') && !quoted) {
      if (character === '\r' && input[index + 1] === '\n') index += 1;
      record.push(field);
      if (record.some(value => value !== '')) records.push(record);
      record = []; field = '';
    } else field += character;
  }
  if (quoted) throw new Error('Invalid CSV: unterminated quoted field.');
  if (field || record.length) { record.push(field); records.push(record); }
  if (!records.length) return [];
  const headers = records.shift();
  if (new Set(headers).size !== headers.length) throw new Error('Invalid CSV: duplicate headers.');
  return records.map(values => {
    if (values.length !== headers.length) throw new Error('Invalid CSV: inconsistent column count.');
    return Object.fromEntries(headers.map((header, index) => [header, values[index]]));
  });
}

function numericFraction(value, field) {
  if (value === undefined || String(value).trim() === '') throw new Error(`Invalid number in ${field}.`);
  const number = Number(value);
  if (!Number.isFinite(number) || number < 0 || number > 1) throw new Error(`Invalid fraction number in ${field}.`);
  return number;
}

const round = value => Number(value.toFixed(6));

export function aggregateZelphaCSV(text) {
  const groups = new Map();
  for (const record of parseCSV(text)) {
    if (!record.model || !['N', 'Y'].includes(record.Zelpha)) throw new Error('Invalid model or ZELPHA configuration.');
    const seed = Number(record.seed);
    if (!SEEDS.includes(seed)) throw new Error('Invalid experiment seed.');
    if (!groups.has(record.model)) groups.set(record.model, { N: new Map(), Y: new Map() });
    const group = groups.get(record.model)[record.Zelpha];
    if (group.has(seed)) throw new Error(`Duplicate model/configuration/seed: ${record.model}.`);
    const robust = numericFraction(record.robust_acc, 'robust_acc');
    // Despite its heading, this duplicate author field also stores fractions.
    if (numericFraction(record['robust accuracy (%)'], 'robust accuracy (%)') !== robust) throw new Error('Robust accuracy source columns disagree.');
    group.set(seed, { robust, scale1: numericFraction(record['scale_1.0_acc1'], 'scale_1.0_acc1') });
  }
  return [...groups].sort(([left], [right]) => left.localeCompare(right, 'en')).map(([id, group]) => {
    if (['N', 'Y'].some(config => group[config].size !== 5 || SEEDS.some(seed => !group[config].has(seed)))) {
      throw new Error(`Every model/configuration requires all five paired seeds: ${id}.`);
    }
    const mean = (config, metric) => round(SEEDS.reduce((sum, seed) => sum + group[config].get(seed)[metric], 0) / SEEDS.length * 100);
    const baseline = mean('N', 'robust'), zelpha = mean('Y', 'robust');
    return { id, label: id, values: {
      baseline_robust_accuracy: baseline, zelpha_robust_accuracy: zelpha, robust_gain: round(zelpha - baseline),
      baseline_scale1_accuracy: mean('N', 'scale1'), zelpha_scale1_accuracy: mean('Y', 'scale1')
    } };
  });
}

export function getMetricRows(dataset, metricId, modelId = 'all') {
  const metric = dataset.metrics.find(item => item.id === metricId);
  if (!metric) throw new Error(`Unknown metric: ${metricId}.`);
  const rows = modelId === 'all' ? dataset.rows : dataset.rows.filter(item => item.id === modelId);
  if (!rows.length) throw new Error(`Unknown model: ${modelId}.`);
  return rows.map(row => ({ id: row.id, label: row.label, series: metric.series.map(series => {
    const value = row.values[series.key];
    if (!Number.isFinite(value)) throw new Error(`Invalid numeric value for ${row.id}/${series.key}.`);
    return { ...series, value };
  }) }));
}

export function getChartDomain(metric, rows) {
  if (metric.unit === '%') return [0, 100];
  const values = rows.flatMap(row => row.series.map(series => series.value));
  const min = Math.min(0, ...values), max = Math.max(0, ...values);
  if (min === max) return [0, 1];
  return [min, max];
}

function csvField(value) {
  const text = String(value);
  return /[",\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
}

export function metricRowsToCSV(dataset, metricId, modelId = 'all') {
  const metric = dataset.metrics.find(item => item.id === metricId);
  const rows = getMetricRows(dataset, metricId, modelId);
  const output = [['Model', 'Metric', 'Unit', 'Series', 'Value']];
  for (const row of rows) for (const series of row.series) output.push([row.label, metric.label, metric.unit, series.label, series.value]);
  return `${output.map(row => row.map(csvField).join(',')).join('\r\n')}\r\n`;
}

function make(document, tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}

function preciseValue(value, metric) {
  const sign = metric.kind === 'difference' && value > 0 ? '+' : '';
  return `${sign}${value.toFixed(metric.decimals)}`;
}

function valueWithUnit(value, metric) {
  const number = preciseValue(value, metric);
  return metric.unit === 'p-value' ? `p = ${number}` : `${number}${metric.unit === '%' ? '%' : ` ${metric.unit}`}`;
}

function buildExplorer(container, dataset) {
  const document = container.ownerDocument;
  const view = document.defaultView;
  const id = `research-explorer-${++instanceNumber}`;
  const explorer = make(document, 'div', 'research-explorer');
  explorer.dataset.explorerReady = dataset.id;
  const header = make(document, 'div', 'rx-header');
  const heading = make(document, 'h4', 'rx-title', 'Explore the reported values');
  heading.id = `${id}-title`;
  header.append(heading, make(document, 'span', 'rx-badge', `${dataset.rows.length} ${dataset.rowLabel.toLowerCase()}s · ${dataset.source.basis}`));
  explorer.setAttribute('role', 'region');
  explorer.setAttribute('aria-labelledby', heading.id);
  const scope = make(document, 'p', 'rx-scope', dataset.scope);
  const controls = make(document, 'div', 'rx-controls');
  const metricLabel = make(document, 'label', 'rx-control', 'Metric');
  const metricSelect = make(document, 'select', 'rx-metric');
  metricSelect.dataset.explorerMetric = '';
  metricSelect.setAttribute('aria-label', 'Result metric');
  for (const metric of dataset.metrics) {
    const option = make(document, 'option', '', `${metric.label} (${metric.unit})`);
    option.value = metric.id; metricSelect.append(option);
  }
  metricLabel.append(metricSelect);
  const modelLabel = make(document, 'label', 'rx-control', dataset.rowLabel);
  const modelSelect = make(document, 'select', 'rx-model');
  modelSelect.dataset.explorerModel = '';
  modelSelect.setAttribute('aria-label', dataset.rowLabel);
  const all = make(document, 'option', '', `All ${dataset.rows.length} ${dataset.rowLabel.toLowerCase()}s`);
  all.value = 'all'; modelSelect.append(all);
  for (const row of dataset.rows) { const option = make(document, 'option', '', row.label); option.value = row.id; modelSelect.append(option); }
  modelLabel.append(modelSelect);
  controls.append(metricLabel, modelLabel);
  const description = make(document, 'p', 'rx-metric-note');
  description.id = `${id}-description`;
  const legend = make(document, 'div', 'rx-legend');
  legend.setAttribute('aria-hidden', 'true');
  const inspector = make(document, 'div', 'rx-inspector');
  inspector.id = `${id}-value`;
  inspector.setAttribute('role', 'status');
  inspector.setAttribute('aria-live', 'polite');
  inspector.setAttribute('aria-atomic', 'true');
  const figure = make(document, 'figure', 'rx-figure');
  const chart = make(document, 'div', 'rx-chart');
  chart.dataset.explorerChart = '';
  chart.setAttribute('role', 'group');
  chart.setAttribute('aria-describedby', description.id);
  const axis = make(document, 'div', 'rx-axis');
  axis.setAttribute('aria-hidden', 'true');
  const summary = make(document, 'figcaption', 'rx-chart-summary');
  summary.setAttribute('aria-live', 'polite');
  figure.append(axis, chart, summary);
  const tableDetails = make(document, 'details', 'rx-table-details');
  tableDetails.append(make(document, 'summary', '', 'Exact values as a table'));
  const tableScroll = make(document, 'div', 'rx-table-scroll');
  tableScroll.tabIndex = 0;
  tableScroll.setAttribute('role', 'region');
  tableScroll.setAttribute('aria-label', 'Exact values table; scroll horizontally if needed');
  tableDetails.append(tableScroll);
  const footer = make(document, 'div', 'rx-downloads');
  const selectionDownload = make(document, 'button', 'rx-download', 'Download selected values CSV ↓');
  selectionDownload.type = 'button';
  selectionDownload.dataset.explorerDownload = '';
  const originalDownload = make(document, 'a', 'rx-source-download', dataset.download.label);
  originalDownload.href = new URL(dataset.download.href, SITE_URL).href;
  originalDownload.download = '';
  footer.append(selectionDownload, originalDownload);
  const evidence = make(document, 'details', 'rx-evidence');
  evidence.append(make(document, 'summary', '', 'Source, aggregation & limits'));
  const sourceLink = make(document, 'a', 'rx-source', dataset.source.label);
  sourceLink.href = dataset.source.url;
  sourceLink.target = '_blank'; sourceLink.rel = 'noopener';
  evidence.append(sourceLink, make(document, 'p', '', dataset.conditions));
  if (dataset.aggregation?.description) evidence.append(make(document, 'p', '', dataset.aggregation.description));
  for (const note of dataset.notes) evidence.append(make(document, 'p', '', note));
  evidence.append(make(document, 'p', 'rx-checked', `Source checked ${dataset.checked}. ${dataset.source.locator || ''}`));
  if (dataset.source.revision) evidence.append(make(document, 'p', 'rx-revision', `Pinned revision ${dataset.source.revision}`));
  explorer.append(header, scope, controls, description, legend, inspector, figure, tableDetails, footer, evidence);
  // Append the enhancement; the original sourced result table and figures stay intact.
  container.append(explorer);
  let animationFrame = 0;
  let inspectionActive = null;
  const instruction = 'Hover a bar or use Tab and arrow keys to inspect its exact value.';

  function render() {
    if (animationFrame) view.cancelAnimationFrame(animationFrame);
    const metric = dataset.metrics.find(item => item.id === metricSelect.value);
    const rows = getMetricRows(dataset, metric.id, modelSelect.value);
    // Keep one domain across model filters, so selecting a model never exaggerates a change.
    const domain = getChartDomain(metric, getMetricRows(dataset, metric.id));
    const span = domain[1] - domain[0];
    const origin = (0 - domain[0]) / span * 100;
    const position = value => (value - domain[0]) / span * 100;
    const noMotion = view.matchMedia('(prefers-reduced-motion: reduce)').matches || document.documentElement.classList.contains('no-motion') || document.body.classList.contains('no-motion');
    description.textContent = metric.description;
    inspector.textContent = instruction;
    inspectionActive = null;
    legend.replaceChildren();
    metric.series.forEach((series, index) => {
      const item = make(document, 'span', `rx-legend-item rx-series-${index}`, series.label);
      legend.append(item);
    });
    axis.replaceChildren(make(document, 'span', '', valueWithUnit(domain[0], metric)), make(document, 'span', '', valueWithUnit(domain[1], metric)));
    chart.replaceChildren();
    chart.setAttribute('aria-label', `${metric.label}; ${rows.length} of ${dataset.rows.length} ${dataset.rowLabel.toLowerCase()}s`);
    const fills = [];
    for (const row of rows) {
      const group = make(document, 'div', 'rx-row');
      group.dataset.explorerRow = row.id;
      const rowLabel = make(document, 'div', 'rx-row-label', row.label);
      const tracks = make(document, 'div', 'rx-tracks');
      row.series.forEach((series, index) => {
        const button = make(document, 'button', `rx-bar rx-series-${index}${series.value < 0 ? ' rx-negative' : ''}`);
        button.type = 'button';
        button.dataset.explorerValue = String(series.value);
        button.setAttribute('aria-label', `${row.label}, ${series.label}, ${metric.label}: ${valueWithUnit(series.value, metric)}`);
        button.setAttribute('aria-describedby', inspector.id);
        button.title = `${row.label} · ${series.label}: ${valueWithUnit(series.value, metric)}`;
        button.style.setProperty('--rx-origin', `${origin}%`);
        const baseline = make(document, 'span', 'rx-zero');
        baseline.setAttribute('aria-hidden', 'true');
        const fill = make(document, 'span', 'rx-fill');
        fill.setAttribute('aria-hidden', 'true');
        const width = Math.abs(position(series.value) - origin);
        fill.style.left = `${Math.min(origin, position(series.value))}%`;
        fill.style.width = noMotion ? `${width}%` : '0%';
        if (noMotion) fill.style.transition = 'none';
        fills.push({ fill, width });
        const value = make(document, 'span', 'rx-bar-value', valueWithUnit(series.value, metric));
        value.setAttribute('aria-hidden', 'true');
        const showValue = () => {
          inspectionActive?.classList.remove('is-inspected');
          inspectionActive = button;
          button.classList.add('is-inspected');
          inspector.replaceChildren(make(document, 'strong', '', row.label), make(document, 'span', '', `${series.label} · ${valueWithUnit(series.value, metric)}`));
        };
        button.addEventListener('pointerenter', showValue);
        button.addEventListener('focus', showValue);
        button.addEventListener('click', showValue);
        button.addEventListener('keydown', event => {
          const buttons = [...chart.querySelectorAll('.rx-bar')];
          const current = buttons.indexOf(button);
          const steps = { ArrowDown: metric.series.length, ArrowUp: -metric.series.length, ArrowLeft: -1, ArrowRight: 1 };
          let next;
          if (event.key in steps) next = Math.max(0, Math.min(buttons.length - 1, current + steps[event.key]));
          else if (event.key === 'Home') next = 0;
          else if (event.key === 'End') next = buttons.length - 1;
          else if (event.key === 'Escape') { inspector.textContent = instruction; button.classList.remove('is-inspected'); return; }
          if (next !== undefined) { event.preventDefault(); buttons[next].focus(); }
        });
        button.append(baseline, fill, value);
        tracks.append(button);
      });
      group.append(rowLabel, tracks); chart.append(group);
    }
    const visible = rows.length === dataset.rows.length ? `All ${dataset.rows.length} ${dataset.rowLabel.toLowerCase()}s shown` : `1 of ${dataset.rows.length} ${dataset.rowLabel.toLowerCase()}s shown`;
    summary.textContent = `${visible}. ${metric.kind === 'difference' ? 'Bars extend from zero; negative values remain visible.' : `Shared ${metric.unit === '%' ? '0–100%' : 'zero-based'} scale.`} ${dataset.chartNote || ''}`;
    const table = make(document, 'table', 'rx-table');
    table.append(make(document, 'caption', '', `${metric.label} (${metric.unit}) · ${dataset.aggregation?.shortLabel || dataset.source.basis}`));
    const head = make(document, 'thead');
    const headings = make(document, 'tr');
    for (const label of [dataset.rowLabel, ...metric.series.map(series => `${series.label} (${metric.unit})`)]) { const cell = make(document, 'th', '', label); cell.scope = 'col'; headings.append(cell); }
    head.append(headings);
    const body = make(document, 'tbody');
    for (const row of rows) {
      const tr = make(document, 'tr');
      const label = make(document, 'th', '', row.label); label.scope = 'row'; tr.append(label);
      for (const series of row.series) tr.append(make(document, 'td', '', preciseValue(series.value, metric)));
      body.append(tr);
    }
    table.append(head, body); tableScroll.replaceChildren(table);
    if (!noMotion) {
      // Commit zero width first; then transition each bar to its real measurement.
      void chart.offsetWidth;
      animationFrame = view.requestAnimationFrame(() => {
        for (const { fill, width } of fills) fill.style.width = `${width}%`;
        animationFrame = 0;
      });
    }
  }
  metricSelect.addEventListener('change', render);
  modelSelect.addEventListener('change', render);
  selectionDownload.addEventListener('click', () => {
    const blob = new Blob([metricRowsToCSV(dataset, metricSelect.value, modelSelect.value)], { type: 'text/csv;charset=utf-8' });
    const url = view.URL.createObjectURL(blob);
    const link = make(document, 'a');
    link.href = url; link.download = `${dataset.id}-${metricSelect.value}-${modelSelect.value === 'all' ? 'all' : 'selected'}.csv`;
    document.body.append(link); link.click(); link.remove();
    view.setTimeout(() => view.URL.revokeObjectURL(url), 1000);
  });
  render();
}

export async function initResearchExplorers(root = globalThis.document) {
  if (!root?.querySelectorAll) return [];
  const containers = [...root.querySelectorAll('[data-research-explorer]')].filter(container => !initialized.has(container) && !pending.has(container));
  if (!containers.length) return [];
  containers.forEach(container => pending.add(container));
  try {
    dataRequest ||= fetch(DATA_URL).then(response => {
      if (!response.ok) throw new Error('Result data unavailable.');
      return response.json();
    }).then(data => {
      if (data.schemaVersion !== 1 || !Array.isArray(data.datasets)) throw new Error('Unsupported results data.');
      return data;
    }).catch(error => { dataRequest = undefined; throw error; });
    const data = await dataRequest;
    const ready = [];
    for (const container of containers) {
      const dataset = data.datasets.find(item => item.id === container.dataset.researchExplorer);
      if (!dataset) continue;
      // Validate every plotted numeric value before adding an interactive surface.
      for (const metric of dataset.metrics) getMetricRows(dataset, metric.id);
      buildExplorer(container, dataset);
      initialized.add(container); ready.push(container);
    }
    return ready;
  } catch {
    for (const container of containers) {
      if (!container.querySelector('.rx-error')) container.append(make(container.ownerDocument, 'p', 'rx-error', 'Interactive values are unavailable. The original reported results remain below.'));
    }
    return [];
  } finally { containers.forEach(container => pending.delete(container)); }
}
