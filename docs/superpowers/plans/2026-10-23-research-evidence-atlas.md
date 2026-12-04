# Research Evidence Atlas Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a dedicated, source-auditable 3D Research Evidence Atlas and a lazy homepage preview with five true-3D category symbols and locally stored CC0 auxiliary icons.

**Architecture:** Generate one deterministic Atlas dataset from the existing canonical portfolio, result, and resource registries. A small loader dynamically imports a pinned local Three.js runtime only when the dedicated Atlas or homepage preview is activated; semantic HTML remains the complete fallback and navigation surface. The WebGL renderer uses stable orbital coordinates and verified relationship lines rather than a force simulation.

**Tech Stack:** Python static-site generator, vanilla ES modules, Three.js r186 vendored locally, HTML/CSS, JSON, Node test runner, Python `unittest`, existing site audit pipeline.

**Spec:** `docs/superpowers/specs/2026-10-23-research-evidence-atlas-design.md`

## Global Constraints

- Work only in `D:/resume (2)/portfolio-preview`; keep the current dirty worktree and unrelated user changes intact.
- Local preview only. Do not commit, push, publish, or mutate the remote repository. Task checkpoints update `.preview/atlas-20261023/progress.md` instead of committing.
- Preserve every existing route, slug, fragment, dialog, filter, chart, source viewer, assistant, Pixel Weaver pet, click effect, dark/light theme, and no-JavaScript path.
- Keep `Figures` as the default homepage hero mode and its six-second rotation unchanged until the visitor selects `Atlas`.
- Generate Atlas content from `portfolio.json`, `resource-links.json`, and `explorable-results.json`; do not duplicate or manually restate canonical research records.
- Show only verified semantic relationships. Type/year orbits are visual grouping and must never be labeled as citations, collaborations, dependencies, or importance.
- Do not encode h-index, impact factor, publication status, contribution size, or paper importance in node scale.
- Vendor all runtime and icon assets locally. No CDN or third-party runtime request is allowed.
- Respect the existing theme and site motion preference plus `prefers-reduced-motion`.
- Do not use `scrollIntoView`; use existing focus and scroll patterns.
- The WebGL canvas is an enhancement; semantic HTML must provide all titles, summaries, filters, relationships, and destination links.
- Five visual kinds are fixed: `publication`, `project`, `result`, `code`, and `evidence`.
- Initial homepage Atlas additions before activation must stay under 150KB transferred; the activated dedicated Atlas runtime and interface assets target under 900KB before optional record thumbnails.

## Review Focus

- WebGL initialization fails or is unavailable: show the local poster, status explanation, complete filtered record list, and canonical links without trapping focus.
- Duplicate code URLs appear in publication and project registries: emit one canonical code node with multiple verified parent relationships.
- URL state contains unknown `type`, `year`, or `node`: discard invalid values, preserve unrelated query parameters and the hash, and keep the Atlas usable.
- A record year is a range such as `2021–2025`: retain it as display text, derive deterministic ordering without parsing it as one unsupported integer, and expose it in the year filter exactly once.
- Motion is disabled or the page becomes hidden: stop idle rotation, pulses, camera interpolation, and render-loop scheduling; resume only when allowed and needed.

---

## File Map

### New production files

- `assets/data/atlas.json` — generated nodes, verified links, counts, dates, and stable coordinates.
- `assets/js/atlas-state.mjs` — pure URL state, filtering, selection, and graph-neighborhood functions.
- `assets/js/atlas-loader.js` — small DOM initializer and dynamic-import boundary; contains no Three.js import.
- `assets/js/atlas-symbols.mjs` — five geometry constructors and theme material updates.
- `assets/js/atlas-scene.mjs` — renderer, camera, raycasting, visibility, render scheduling, and scene lifecycle.
- `assets/js/research-atlas.js` — data fetch, controls, DOM list/detail synchronization, and scene orchestration.
- `assets/css/atlas.css` — dedicated page, hero mode switch, fallback, drawer, legend, and responsive/theme rules.
- `assets/vendor/three/three.module.mjs` and `assets/vendor/three/LICENSE` — pinned local Three.js r186 runtime and MIT license.
- `assets/img/atlas/aux-*.webp` — selected local 3dicons V1 CC0 renders.
- `assets/img/atlas/atlas-poster.webp` — local non-WebGL/no-JavaScript fallback generated from canonical Atlas data.
- `atlas.html` — generated dedicated Atlas page.

### New tests and build support

- `scripts/test_atlas_data.py` — data generation and provenance contracts.
- `scripts/atlas-state.test.mjs` — query/filter/selection contracts.
- `scripts/atlas-symbols.test.mjs` — true-mesh symbol and palette contracts.
- `scripts/atlas-scene.test.mjs` — pure renderer-policy and lifecycle contracts.
- `scripts/test_atlas_pages.py` — generated page, fallback, lazy-load, and preserved-home contracts.
- `scripts/prepare_atlas_assets.py` — pinned vendor/icon manifest downloader and hash/provenance validator.

### Existing files to modify

- `scripts/portfolio_extensions.py:9-128` — Atlas data/page helpers and search utility record.
- `scripts/build_site.py:308-343,393-424` — homepage mode markup, Atlas page generation, asset hash/import map, sitemap, and build summary.
- `scripts/audit_site.py:87-242` — Atlas coverage, endpoint, destination, local-vendor, and provenance checks.
- `scripts/test_portfolio_expansion.py` — asset revision/import-map coverage.
- `assets/js/main.js:1-9,317-371,407-409` — initialize the lightweight loader and coordinate chart rotation with hero mode.
- `assets/css/style.css` and `assets/css/enhancements.css` — only shared hooks that cannot remain isolated in `atlas.css`.
- `docs/ASSET_SOURCES.json` — CC0 auxiliary assets and local Three.js provenance.
- `brand-spec.md` — Atlas material, icon, motion, and fallback rules.
- `README.md` and `docs/PORTFOLIO_EXPANSION.md` — local build, data, runtime, and verification notes.
- `sitemap.xml` and generated HTML files — rebuilt outputs.

---

### Task 1: Canonical Atlas data generator

**Files:**
- Create: `scripts/test_atlas_data.py`
- Modify: `scripts/portfolio_extensions.py:9-128`
- Create generated: `assets/data/atlas.json`

**Interfaces:**
- Consumes: `portfolio.json`, `resource-links.json`, `explorable-results.json`, `paper_path(record)`.
- Produces: `build_atlas_data(data: dict) -> dict` and `write_atlas_data(data: dict) -> dict`.
- Atlas node: `{id, kind, title, year, summary, url, parentIds, position: {x, y, z}}`.
- Atlas link: `{id, source, target, kind, label}`.

- [ ] **Step 1: Write failing primary-record coverage tests**

Add `AtlasDataTests.test_primary_record_coverage_and_kinds` asserting 18 `publication`, 12 `project`, and 20 `evidence` nodes; four result nodes keyed `result:pub-1`, `result:pub-3`, `result:pub-4`, `result:pub-9`; only the five approved kinds; and `updated == portfolio.updated`.

- [ ] **Step 2: Run the focused test and confirm RED**

Run: `python -m unittest scripts.test_atlas_data.AtlasDataTests.test_primary_record_coverage_and_kinds -v`  
Expected: FAIL because `build_atlas_data` does not exist.

- [ ] **Step 3: Implement primary-node and result-node generation**

Implement `build_atlas_data(data)` with canonical titles, summaries, years, and destinations. Result nodes use the dataset `scope` as summary and the paper page plus `#results` only if that fragment is generated; otherwise use the canonical paper URL without inventing a fragment.

- [ ] **Step 4: Write failing code-deduplication and relationship tests**

Add tests asserting one code node per canonical URL, multiple parent links where a repository occurs under both publication and project, no dangling endpoints, unique link IDs, and no external `paper`, `poster`, or `data` URL promoted to an unsupported sixth node kind.

- [ ] **Step 5: Run the relationship tests and confirm RED**

Run: `python -m unittest scripts.test_atlas_data.AtlasDataTests.test_code_urls_are_deduplicated scripts.test_atlas_data.AtlasDataTests.test_relationship_endpoints_exist -v`  
Expected: FAIL until code nodes and verified edges exist.

- [ ] **Step 6: Implement verified code/evidence/project relationships**

Read both publication/project sections of `resource-links.json` and canonical project `repo`/`extra_repos`; normalize URLs without removing pinned revisions; deduplicate by URL; create labeled `publication-project`, `record-evidence`, `record-result`, and `record-code` links only.

- [ ] **Step 7: Write failing deterministic-layout and range-year tests**

Assert identical input returns byte-equivalent positions, coordinates are finite, primary orbital radii follow publication < project < evidence, result/code satellites remain nearer a parent than the evidence orbit, and range years remain displayable/filterable.

- [ ] **Step 8: Implement stable orbital coordinates and write output**

Sort by kind, normalized year key, then ID; derive fixed angles and bounded z offsets; use parent-centroid offsets for result/code satellites. Implement `write_atlas_data` with UTF-8, `ensure_ascii=False`, two-space indentation, and trailing newline.

- [ ] **Step 9: Run Task 1 tests and record the checkpoint**

Run: `python -m unittest scripts.test_atlas_data -v`  
Expected: PASS. Update `.preview/atlas-20261023/progress.md` with counts and SHA-256 of `atlas.json`; do not commit.

### Task 2: Shareable Atlas state and filtering

**Files:**
- Create: `assets/js/atlas-state.mjs`
- Create: `scripts/atlas-state.test.mjs`

**Interfaces:**
- Consumes: Atlas nodes/links from Task 1.
- Produces: `readAtlasState(search, allowed)`, `writeAtlasState(url, state)`, `filterAtlasNodes(nodes, state)`, `connectedNodeIds(links, nodeId)`, and `selectableYears(nodes)`.

- [ ] **Step 1: Write failing URL round-trip tests**

Cover valid `type/year/q/node`, unknown values, 500-character query trimming, unrelated query preservation, hash preservation, and range-year values.

- [ ] **Step 2: Run the state test and confirm RED**

Run: `node --test scripts/atlas-state.test.mjs`  
Expected: FAIL because the module is missing.

- [ ] **Step 3: Implement strict Atlas state parsing and serialization**

Own only `type`, `year`, `q`, and `node`; approved types are the five fixed kinds plus `all`; validate years against values from `selectableYears`; validate selected IDs against the current node set.

- [ ] **Step 4: Write failing filter and graph-neighborhood tests**

Assert NFKC/case-insensitive all-term matching across title/summary/year, kind/year intersection, no mutation of input arrays, and symmetric neighbor lookup regardless of stored link direction.

- [ ] **Step 5: Implement filters and run Task 2 tests**

Run: `node --test scripts/atlas-state.test.mjs`  
Expected: PASS. Record the checkpoint; do not commit.

### Task 3: Pinned local runtime and CC0 assets

**Files:**
- Create: `scripts/prepare_atlas_assets.py`
- Create: `assets/vendor/three/three.module.mjs`
- Create: `assets/vendor/three/LICENSE`
- Create: `assets/img/atlas/aux-{publication,project,result,code,evidence}.webp`
- Modify: `docs/ASSET_SOURCES.json`

**Interfaces:**
- Consumes: pinned official URLs and expected licenses.
- Produces: `ASSETS` manifest and `prepare_assets(root: Path, fetch: bool) -> list[dict]` with local path, source URL, license, retrieval date, size, media type, and SHA-256.

- [ ] **Step 1: Write failing offline manifest-validation tests in `test_atlas_data.py`**

Assert the manifest pins Three.js `0.186.0`, the MIT text, five named 3dicons V1 CC0 files, expected media types, nonzero files, hashes matching disk, and matching `docs/ASSET_SOURCES.json` records.

- [ ] **Step 2: Run the asset tests and confirm RED**

Run: `python -m unittest scripts.test_atlas_data.AtlasAssetTests -v`  
Expected: FAIL because the asset preparation module/files are missing.

- [ ] **Step 3: Implement the pinned asset preparation script**

Use standard-library HTTPS download, explicit timeouts, atomic temporary files under `.preview/atlas-20261023/downloads`, MIME/signature checks, and exact local destinations. Sources are Three.js r186 official/npm distribution and the official 3dicons V1 records for File Text, Lab/Computer, Chart, Tools/Link, and Medal/Trophy; select one final auxiliary image per fixed Atlas kind.

- [ ] **Step 4: Fetch assets once, record provenance, and validate offline**

Run: `python scripts/prepare_atlas_assets.py --fetch` then `python scripts/prepare_atlas_assets.py --check`  
Expected: five WebP assets, local Three.js module/license, all hashes and provenance PASS. Runtime HTML must reference only local paths.

- [ ] **Step 5: Record the checkpoint**

Add source URLs, licenses, sizes, and hashes to the progress ledger; do not commit.

### Task 4: Viewable v0 page and homepage mode shell

**Files:**
- Create: `assets/css/atlas.css`
- Create: `assets/js/atlas-loader.js`
- Modify: `scripts/portfolio_extensions.py`
- Modify: `scripts/build_site.py:308-343,393-424`
- Create: `scripts/test_atlas_pages.py`
- Create generated: `atlas.html`
- Modify generated: `index.html`, `sitemap.xml`

**Interfaces:**
- Consumes: Task 1 `atlas.json` and existing `page_html`, header/footer, hero chart markup.
- Produces: `atlas_page(data: dict, atlas: dict) -> str`, `[data-atlas-root]`, `[data-atlas-list]`, `[data-hero-mode]`, and lazy loader events `atlas:activate`, `atlas:ready`, `atlas:error`.

- [ ] **Step 1: Write failing generated-markup tests**

Assert `atlas.html` has title/intro, all five filters, search, reset/motion controls, legend/help, status region, scene mount, detail drawer, complete grouped static list, no-script fallback, local poster, and no external scripts/assets. Assert homepage has `Figures` and `Atlas` controls, `Figures` pressed by default, existing chart slides/controls unchanged, and no static Three.js import.

- [ ] **Step 2: Run page tests and confirm RED**

Run: `python -m unittest scripts.test_atlas_pages -v`  
Expected: FAIL because `atlas_page`, route, and mode shell are absent.

- [ ] **Step 3: Generate v0 markup and CSS without the final WebGL scene**

Build the dedicated page and homepage two-state shell using the approved navy/indigo tokens, ivory/clay placeholder symbols, responsive drawer/list layout, loading/empty/error/fallback states, and 44px controls. `atlas-loader.js` switches modes and dynamically imports a temporary module boundary only after activation; it must not import Three.js statically.

- [ ] **Step 4: Build and run v0 tests**

Run: `python scripts/build_site.py` then `python -m unittest scripts.test_atlas_pages -v`  
Expected: PASS; build reports 8 index pages plus 18 paper pages.

- [ ] **Step 5: Present the local v0 checkpoint to the user**

Provide `http://127.0.0.1:8765/atlas.html` and the homepage hero switch for review. Stop full-build work until the user confirms the spatial tone, density, controls, and homepage placement. Update the progress ledger; do not commit.

### Task 5: Five true-3D symbol factory

**Files:**
- Create: `assets/js/atlas-symbols.mjs`
- Create: `scripts/atlas-symbols.test.mjs`

**Interfaces:**
- Consumes: local `three.module.mjs`, fixed kind, palette `{accent, accentStrong, clay, line, surface}`.
- Produces: `createAtlasSymbol(kind, palette) -> THREE.Group`, `updateAtlasSymbolTheme(group, palette)`, and `symbolMetrics(kind)`.

- [ ] **Step 1: Write failing symbol-contract tests**

For each fixed kind, assert one `THREE.Group`, at least two true `Mesh` descendants, finite bounding box, nonzero depth, unique geometry signature, `userData.atlasKind`, no texture/network dependency, and materials using only supplied palette values.

- [ ] **Step 2: Run symbol tests and confirm RED**

Run: `node --test scripts/atlas-symbols.test.mjs`  
Expected: FAIL because the symbol factory is missing.

- [ ] **Step 3: Implement the five approved mesh constructions**

Create publication paper slabs/spine, project open cube/core, result bars/measured point, code terminal/chevrons/baseline, and evidence seal/ribbon/inset. Normalize each to the shared symbol bounds from the spec and name important child meshes for later theming.

- [ ] **Step 4: Implement theme updates and run Task 5 tests**

Run: `node --test scripts/atlas-symbols.test.mjs`  
Expected: PASS in both dark and light palettes. Record the checkpoint; do not commit.

### Task 6: Deterministic Three.js scene and lifecycle

**Files:**
- Create: `assets/js/atlas-scene.mjs`
- Create: `scripts/atlas-scene.test.mjs`

**Interfaces:**
- Consumes: Atlas dataset, `createAtlasSymbol`, canvas mount, callbacks `{onHover, onSelect}`, motion/theme getters.
- Produces: `createAtlasScene(options) -> {setData, setVisibleIds, selectNode, setMotionAllowed, setTheme, resetView, resize, destroy}` plus pure `limitPixelRatio`, `shouldRenderFrame`, and `cameraTargetForNode` helpers.

- [ ] **Step 1: Write failing renderer-policy tests**

Assert DPR caps at 1.5 desktop/1.25 compact, hidden/offscreen/reduced-motion scenes do not schedule idle frames, interaction/resize/selection does schedule a frame, and finite camera targets exist for every node position.

- [ ] **Step 2: Run scene tests and confirm RED**

Run: `node --test scripts/atlas-scene.test.mjs`  
Expected: FAIL because scene helpers are missing.

- [ ] **Step 3: Implement renderer, stable scene graph, and verified links**

Use one renderer/camera/light rig; instanced orbit markers and relationship lines; one symbol group per visible node; raycasting for pointer selection; visibility-aware render scheduling; resize handling without `scrollIntoView`; clean disposal of geometries, materials, listeners, and animation frames.

- [ ] **Step 4: Implement camera/motion/theme lifecycle**

Apply the 36-second idle orbit, 600ms maximum camera transition, 2.4-second selected pulse, page-visibility pause, site-motion pause, theme material update, and reduced-label compact mode. Any pointer/keyboard/detail interaction pauses idle motion.

- [ ] **Step 5: Run Task 5–6 Node tests**

Run: `node --test scripts/atlas-symbols.test.mjs scripts/atlas-scene.test.mjs`  
Expected: PASS. Record the checkpoint; do not commit.

### Task 7: Accessible Atlas controller and homepage lazy preview

**Files:**
- Create: `assets/js/research-atlas.js`
- Modify: `assets/js/atlas-loader.js`
- Modify: `assets/js/main.js:1-9,317-371,407-409`
- Modify: `assets/css/atlas.css`
- Modify: `scripts/atlas-state.test.mjs`
- Modify: `scripts/test_atlas_pages.py`

**Interfaces:**
- Consumes: Task 1 data, Task 2 state helpers, Task 6 scene lifecycle, existing motion/theme state.
- Produces: `initResearchAtlas(root, options)`, synchronized controls/list/drawer, shareable URL state, and hero mode coordination.

- [ ] **Step 1: Write failing controller-contract tests**

Add pure/controller tests for initial URL hydration, invalid node removal, filtered counts, connected-record ordering, Back/Forward restoration, selected detail content, and empty-state behavior. Add generated-page assertions for DOM hooks, status announcement, canonical `Open record` links, and no immediate navigation from selection.

- [ ] **Step 2: Run focused tests and confirm RED**

Run: `node --test scripts/atlas-state.test.mjs && python -m unittest scripts.test_atlas_pages -v`  
Expected: FAIL until controller hooks and state transitions exist.

- [ ] **Step 3: Implement data loading, filters, list, drawer, and URL state**

Fetch the local Atlas JSON once; hydrate normal HTML controls; update the semantic record list and count before the canvas; synchronize scene visibility/selection; push state for deliberate filter/select actions; restore on `popstate`; use a polite, concise selection announcement.

- [ ] **Step 4: Implement error, no-WebGL, keyboard, and focus behavior**

WebGL/data failure keeps the poster and full list. Arrow keys move within visible record controls, Enter selects, Escape clears selection first, and drawer close restores the actual triggering control. Canvas remains outside the semantic focus order.

- [ ] **Step 5: Integrate homepage mode without regressing chart rotation**

`atlas-loader.js` dynamically imports `research-atlas.js` only after `Atlas` is selected. Switching to Atlas stops the chart timer/progress; returning to Figures resumes the existing schedule from the current chart. Mobile/no-WebGL uses the local poster and full-page CTA without downloading Three.js.

- [ ] **Step 6: Run Task 7 tests and all existing JavaScript tests**

Run: `node --test scripts/*.test.mjs scripts/test_assistant_knowledge.mjs scripts/test_guide_lifecycle.mjs`  
Expected: all Atlas and existing tests PASS. Record the checkpoint; do not commit.

### Task 8: Build integration, audit, documentation, and final verification

**Files:**
- Modify: `scripts/build_site.py:393-424`
- Modify: `scripts/audit_site.py:87-242`
- Modify: `scripts/test_site_audit.py`
- Modify: `scripts/test_portfolio_expansion.py`
- Modify: `brand-spec.md`
- Modify: `README.md`
- Modify: `docs/PORTFOLIO_EXPANSION.md`
- Create: `docs/RESEARCH_EVIDENCE_ATLAS.md`
- Modify generated: root HTML pages, `sitemap.xml`, import map, asset revision.

**Interfaces:**
- Consumes: all prior task outputs.
- Produces: repeatable build, offline audit results, documented local operation, and reviewable local preview.

- [ ] **Step 1: Write failing audit tests**

Add fixtures for missing primary node, duplicate ID, dangling relationship, stale date, unsafe destination, missing Three.js license, external runtime URL, missing icon provenance, and homepage static Three.js import. Each fixture must produce one targeted audit error.

- [ ] **Step 2: Run audit tests and confirm RED**

Run: `python -m unittest scripts.test_site_audit -v`  
Expected: new Atlas cases FAIL before audit integration.

- [ ] **Step 3: Extend build, hashing, sitemap, and offline audit**

Generate `atlas.json` before pages; add `atlas.html`; add Atlas modules/styles/vendor files to revision handling; add the route to sitemap and utility search. Audit the generated dataset, markup, local assets, import graph, fallback content, destinations, and provenance without network by default.

- [ ] **Step 4: Update documentation and brand constraints**

Document data classes, relationship semantics, five symbols, palette/material rules, CC0/MIT sources, rebuild commands, lazy-loading boundary, fallback behavior, performance targets, and local-only delivery status.

- [ ] **Step 5: Rebuild all generated artifacts**

Run in order:

1. `python scripts/prepare_atlas_assets.py --check`
2. `python scripts/build_thumbnails.py`
3. `python scripts/build_site.py`
4. `node scripts/render_share_cards.mjs`

Expected: 8 index pages + 18 paper pages; all 18 share images current; no remote runtime dependencies.

- [ ] **Step 6: Run the complete automated verification suite**

Run:

1. `python scripts/verify_content.py`
2. `python -m unittest discover -s scripts -p '*test*.py' -v`
3. `node --test scripts/*.test.mjs scripts/test_assistant_knowledge.mjs scripts/test_guide_lifecycle.mjs`
4. `python scripts/audit_site.py --report .preview/atlas-20261023/site-audit-local.json`
5. `python -m py_compile scripts/portfolio_extensions.py scripts/build_site.py scripts/audit_site.py scripts/prepare_atlas_assets.py`
6. `node --check assets/js/main.js assets/js/atlas-loader.js assets/js/research-atlas.js`
7. `git diff --check`

Expected: all checks PASS with zero local-audit errors.

- [ ] **Step 7: Measure asset budgets without browser automation**

Record raw and compressed sizes for the homepage poster/control additions, Three.js module, Atlas modules, five auxiliary icons, and Atlas JSON. Confirm the 150KB inactive-home and 900KB activated-Atlas transfer targets or apply the specified fallback reductions.

- [ ] **Step 8: Hand off the local visual/interaction review**

Keep `http://127.0.0.1:8765/` and `http://127.0.0.1:8765/atlas.html` available. Ask the user to inspect desktop/mobile responsive modes, dark/light themes, Figures↔Atlas switching, filters, selection, motion pause, and canonical links. Do not use alternate browser automation after the browser-control denial; incorporate the user's visible feedback directly.

- [ ] **Step 9: Final local checkpoint**

Update `.preview/atlas-20261023/progress.md` with exact tests, counts, sizes, limitations, and reviewed URLs. Report changed files and any remaining visual concern. Do not commit, push, or publish.

---

## Plan Self-Review Record

- Spec coverage: dedicated page, homepage preview, five true meshes, CC0 icons, data provenance, deterministic layout, URL state, motion, themes, keyboard, no-JavaScript/WebGL fallback, performance, privacy, audit, and rollback all map to Tasks 1–8.
- Step scan: each step has one checkable outcome; implementation signatures are fixed without scripting full bodies.
- Type consistency: the five kind strings and Atlas node/link fields are identical across generator, state, scene, controller, tests, and audit.
- Review Focus coverage: WebGL failure (Task 7), duplicate URLs (Task 1), invalid URL state (Task 2/7), range years (Task 1/2), and hidden/reduced motion (Task 6/7) each have explicit tests.
- Proportion: the plan defines interfaces, tests, and boundaries while leaving renderer and layout implementation bodies to execution.
