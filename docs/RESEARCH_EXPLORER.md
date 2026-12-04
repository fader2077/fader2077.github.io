# Research results explorer

This adds a local, dependency-free enhancement to four existing sourced results sections. It does not edit `portfolio.json`, replace original tables or figures, fetch live external data, or run new experiments.

## Integration

Load `assets/css/research-explorer.css` after the shared styles, import `initResearchExplorers` from `assets/js/research-explorer.js`, and call it after the document is available:

```js
import { initResearchExplorers } from './research-explorer.js';
initResearchExplorers();
```

Mount with `<section data-research-explorer="pub-1"></section>` for ZELPHA. The same interface supports `pub-3` (ocular classification), `pub-4` (AIoT evaluation), and `pub-9` (VoVNet-OSA U-Net). Keep the original sourced table and figures outside the mount as the static fallback. Calling initialization again does not duplicate mounted explorers; a page without a mount makes no results-data request.

The enhancement appends DOM nodes using `textContent`. A failed request leaves the original content intact and adds a short availability message. The only runtime data request is to local `assets/data/explorable-results.json`; source links open only when selected. Download paths resolve relative to the module's site root and therefore work under a hosted subdirectory.

## Data and provenance

`assets/data/explorable-results.json` has `schemaVersion: 1`, `checked`, and `datasets`. Each dataset contains:

| Field | Meaning |
| --- | --- |
| `id`, `title`, `rowLabel` | Publication ID, short title, and selection label. |
| `scope`, `conditions`, `notes`, `chartNote` | Interpretation, evaluation conditions, and limitations kept with the measurements. |
| `source` | Source URL, basis, locator, and CSV hash; ZELPHA also pins a repository revision. For the other publications, the hash identifies the locally transcribed CSV, not a publisher PDF. |
| `download` | Local complete CSV URL and a label distinguishing an original export from a transcription. |
| `aggregation` | Method, row count and description; ZELPHA additionally records all five seeds. |
| `metrics` | Metric ID, label, actual unit, displayed precision, description, kind and named series keys. |
| `rows` | Stable row ID, original label and finite numeric `values` addressed by series keys. |

The ZELPHA source is the author CSV at revision `2fc13525808d9097bd01b9f3644ad642a1fd14dd`, `docs/results/final_results.csv`, already preserved in `assets/data/research/zelpha-final-results.csv`. The download `assets/data/downloads/zelpha-results.csv` is byte-identical, SHA-256 `4d14e81530ee200e13b3529ddf1bcbd5b25b515b4c8cd95a85b17ffe9f6c9af7`.

There are 140 rows: 14 backbones × two configurations × five seeds (222, 333, 444, 555, 666). `Zelpha=N` is labeled Vanilla; `Zelpha=Y` is labeled ZELPHA. `aggregateZelphaCSV` validates paired seeds, duplicate runs, finite fractions and agreement between the two source robust-accuracy columns. It takes each configuration's arithmetic seed mean and multiplies by 100 exactly once. The source column titled `robust accuracy (%)` actually contains fractions; `robust_acc` is used for aggregation after checking their agreement.

Available ZELPHA metrics are five-scale robust accuracy (%), scale 1.00 top-1 accuracy (%) from `scale_1.0_acc1`, and the difference in robust means (percentage points). Display precision is three decimals after aggregation of the supplied CSV values; this is not an uncertainty estimate. All 14 backbones appear by default and remain individually selectable. Nine improve; four InceptionNeXt configurations remain at 4.760% in both settings; RepVGG-B2 changes from 43.286% to 28.288%, a decline of 14.998 points. The all-backbone mean gain is 5.670 points. The paper's separate 7.94-point conditional result excludes the four InceptionNeXt configurations and is not substituted for the all-backbone result.

The author report records UC Merced, a 60/20/20 stratified split, and the scales 0.70, 0.85, 1.00, 1.15 and 1.30. The configuration comparison also changes fine-tuning duration and some hyperparameters. It cannot isolate one component. The supplied robust field is retained without deriving it from separate per-scale accuracy columns.

The other datasets are exact numeric transcriptions of the canonical, previously audited result tables:

| Publication | Complete rows | Metrics and units | Download |
| --- | --- | --- | --- |
| Ocular classification | All five models in official Table 3, printed p.20 | Accuracy (%), F1 (%), time per epoch (seconds) | `ocular-results.csv` |
| Sustainable AIoT | All five Type A questions in Table 3, p.16 | Reported p-value, chi-square statistic | `aiot-results.csv` |
| VoVNet-OSA U-Net | All nine author-copy classification datasets, p.2 | VovUnet_Var and UNet_VAR accuracy (%) | `vovunet-results.csv` |

The ocular timing inconsistency, AIoT goodness-of-fit scope, and lower VoVUnet RetinaMNIST result remain explicit. There is no conversion of p-values to accuracy/effect size and no claim of measured segmentation Dice/IoU gain. Existing source links, original figures and all four static result tables remain the publication record.

## Interaction and accessibility

Native selects switch metric and select all or one row. Percentage charts always use 0–100%; other metrics include zero. Selecting a model retains the full dataset's axis limits. A negative gain extends to the left of zero and uses a hatched fill, an explicit minus sign and a precise text value.

Every bar is a native focusable button. Hover, focus or click displays the exact number with model, series and unit in the persistent readout. Tab reaches each bar; arrow keys move between bars, Up/Down retain the series across rows, and Home/End reach the first/last bar. The current metric's complete exact-value table is available through a native details disclosure. Screen-reader labels include the model, configuration, metric, exact value and unit.

“Download selected values CSV” exports exactly the selected metric/model set, with explicit metric, unit and series columns. The separate complete CSV link preserves the original 140 experiment rows or the complete source-table transcription. Neither action requires a network data service.

The measured bar widths transition from zero to their actual values over 550 ms when a metric or model changes. There is no random motion or animated invented data. The OS `prefers-reduced-motion` setting and the existing site `html.no-motion`/`body.no-motion` controls disable the transition immediately. All labels and precise values remain available while widths transition.

The layout inherits Slate/Indigo colors, Inter and JetBrains Mono, existing border/radius tokens and the site's light/dark variables. Controls are at least 44 px tall and bar targets are 28 px tall. A container query stacks row labels above bars on narrow screens. The bounded chart scrolls vertically for the complete 14-backbone view; the original full table remains outside it.

## Verification

Run `node --test scripts/research-explorer.test.mjs`.

The tests were first run before implementation and failed on the missing enhancement. They cover quoted CSV fields, five-seed percentage aggregation, the negative RepVGG-B2 result, all four near-chance configurations, all-backbone mean/win counts, missing/duplicate/invalid source rows, full original CSV hash identity, metric/model switching, unchanged axis meaning, all numeric transcriptions against canonical tables, precise CSV export with units/signs, and absence of data requests on pages without explorer mounts.

The broader site validation commands are `python -m unittest discover -s scripts -p 'test_*.py' -v`, `python scripts/verify_content.py`, `node --test scripts/filters.test.mjs scripts/research-explorer.test.mjs`, `node scripts/test_assistant_knowledge.mjs`, and `node scripts/test_guide_lifecycle.mjs`. Final integrated browser checks belong to the site acceptance pass and should exercise hover/focus, both CSV links, mobile chart containment, retained original evidence and reduced motion.
