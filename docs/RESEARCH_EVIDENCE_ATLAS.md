# Research Evidence Atlas

Status: implemented in the local review copy on 2026-10-28. It has not been committed, pushed or published.

## Purpose and routes

`atlas.html` provides the complete Atlas. The homepage offers a compact Atlas mode beside the existing Figures mode; Figures remains selected by default and retains its six-second chart rotation. Selecting Atlas triggers the dynamic module boundary.

The Atlas helps a visitor move between a research claim and its available implementation or supporting record. It does not rank the work and does not infer relationships from visual proximity.

## Canonical data

`scripts/portfolio_extensions.py` builds `assets/data/atlas.json` from:

- `assets/data/portfolio.json`: publication, project and related-material records;
- `assets/data/resource-links.json`: verified publication/project/material/code relationships;
- `assets/data/explorable-results.json`: the four source-backed result datasets.

The generated schema contains `nodes`, `links`, per-kind counts, the canonical update date and deterministic coordinates. The five node kinds are `publication`, `project`, `result`, `code` and `evidence`. Repository URLs are normalized and deduplicated, so one code node may have multiple verified parents.

Allowed relationship kinds are:

- `publication-project`;
- `record-evidence`;
- `record-result`;
- `record-code`.

Year and type determine orbit and filter grouping. They are not relationships and do not represent citation, collaboration, dependency, quality or importance.

## Visual system

The scene uses five site-authored Three.js mesh groups:

- publication: layered paper slabs and spine;
- project: open cube frame and core;
- result: measured bars, point and baseline;
- code: terminal panel, chevrons and baseline;
- evidence: seal, inset and ribbons.

Every symbol has real depth, normalized bounds and palette-bound materials. Dark and light palettes reuse the portfolio's indigo, slate and restrained clay tokens. Node scale never encodes h-index, journal Impact Factor, publication status or contribution size.

Five locally stored 3dicons V1 renders are auxiliary legend/fallback cues. Their CC0-1.0 source URLs, byte sizes and SHA-256 values are in `docs/ASSET_SOURCES.json`.

## Runtime and motion

Three.js 0.186.0 is pinned locally as `assets/vendor/three/three.module.mjs` plus `three.core.js`; its MIT license is stored beside them. HTML contains no CDN runtime. `assets/js/atlas-loader.js` stays small and imports `research-atlas.js` only after activation; that controller imports the scene and local Three.js graph.

The scene uses stable generated coordinates rather than a force simulation. Verified links are line segments. Pointer selection uses raycasting; the accessible record buttons provide equivalent keyboard selection. Selection updates the details panel and URL without navigating away. `type`, `year`, `q` and `node` are the only Atlas-owned URL parameters; unrelated parameters and hashes survive.

Idle motion completes one orbit in 36 seconds. Camera transitions are at most 600 ms and the selected pulse ends after 2.4 seconds. Reduced motion, the site's motion setting, a hidden document or an offscreen scene stops idle scheduling. Renderer DPR is capped at 1.5 on the full page and 1.25 in the compact preview.

## Fallback and accessibility

The semantic HTML index contains every generated node with title, year, summary, verified connections and its canonical destination. It is the primary navigation surface. The canvas is `aria-hidden`; status changes use a live region. Filters, search, reset and motion controls have labels and at least 44 px targets.

If JavaScript is disabled, WebGL initialization fails or the runtime cannot load, the local poster and complete index remain. The poster is generated from `atlas.json`; it is not an additional research claim.

## Rebuild

From the repository root:

```powershell
python scripts/prepare_atlas_assets.py --check
python scripts/build_thumbnails.py
python scripts/build_site.py
node scripts/render_share_cards.mjs
python scripts/audit_site.py --report .preview/atlas-20261023/site-audit-local.json
```

Use `python scripts/prepare_atlas_assets.py --fetch` only when intentionally refreshing the pinned public files. Update the hard-coded SHA-256 manifest and `docs/ASSET_SOURCES.json` together.

## Audit and performance contracts

The offline audit validates canonical primary-node coverage, unique IDs, declared counts, finite coordinates, parent IDs, relationship endpoints/kinds, safe destinations, semantic record coverage, local Three.js files/license, absence of remote runtime URLs, homepage lazy loading and CC0 icon provenance.

The inactive homepage addition targets at most 150 KB transferred. The activated dedicated Atlas interface, data and local runtime target at most 900 KB before optional record thumbnails. Raw and compressed measurements are recorded in `.preview/atlas-20261023/progress.md` during final verification.
