# Portfolio research and navigation expansion Implementation Plan

> Execute the user-approved six-item specification in this session. Use subagent-driven-development for disjoint modules and root integration. No commit, push or publish.

**Goal:** Deepen all18 paper records, connect research resources, improve long-page navigation, enable shareable and cross-site search, expose source-grounded interactive charts, and unify profile/date maintenance.
**Architecture:** Extend the current Python static generator and native ES modules. Keep canonical portfolio.json for shared profile and status records, with source-backed supplemental paper/resource JSON keyed by stable IDs. Preserve all existing paper routes, fragments, viewers, source figures, themes, animation and pet. No Live2D.
**Spec:** User's six numbered requirements, approved 2026-10-22. Existing local preview directory remains the authorized implementation workspace.
**Tech stack:** Python standard library/Pillow, native browser HTML/CSS/SVG/JavaScript, existing Chrome CDP validation. No new frontend dependency.

## Tasks
- [x] 1. Source audit + enrichment: all18 records distinguish quoted/licensed source abstracts from editorial summaries, with grounded method/findings/limitations, provenance and verified resource mappings. Owner enrich_papers; files paper-details.json, resource-links.json, tests and evidence doc.
- [x] 2. Shareable filters + full-site search: URL type/status/year/q roundtrip, back/forward, local search index50records, keyboard dialog and search.html shared URL. Owner shareable_search; root shell/index/main integration.
- [x] 3. Interactive source-backed results: all14 ZELPHA backbones and actual metrics, exact values, CSV, provenance, reduced-motion. Owner explorable_results; root mounting in existing paper bodies. Original static figures remain.
- [x] 4. Home reading: source-linked highlights become compact with expandable detail; sticky section jumps, current section + reading progress, responsive layout. Root; new home-reading.js, enhancement.css.
- [x] 5. Canonical shared profile + update audit: move hero/CV/advisor copies into profile data, derive all update dates, add local asset/fragment/citation/share cache audit and optional external link checking with honest blocked status. Root; tests before implementation.
- [x] 6. Integrate, regenerate covers/index, verify Python/Node/browser desktop/mobile/no-script/existing interactions, independent final review, fix material findings, document and deliver local preview.

## Interfaces / decisions
- Material IDs material-1..material-20 assigned preserving original order; evidence.html#material-N opens corresponding viewer, including non-image record fallback.
- Supplemental resource maps reference existing project/publication/material IDs, never guess relationships.
- Supplemental paper text does not mutate current publication statuses or four pre-existing numeric result tables.
- Source-abstract text requires user-owned local source or compatible license and attribution; all other abstracts are explicitly editorial summaries.
- filter-state.mjs exports readFilterState,writeFilterState,initShareableFilters(scope,update); state{category,status,year,search}. Underlying page URL remains unchanged when the global search dialog is used.
- Site search uses search.html?q=&kind= and search-index.json {updated,records:[id,kind,title,summary,text,url,year]}.
- research-explorer.js exports initResearchExplorers(root=document), mounts [data-research-explorer=pub-ID].
- Existing 6pages+18paper routes retained; search.html added. Root owns build_site.py and main.js exclusively.

## Acceptance focus
Meaningful tests fail before new implementation and pass after. Validate empty/invalid/back URL states; no-JS access; shared dialog focus; all14 failcases; long labels; phone overflow; light/reducedmotion; unchanged publication statuses; crosslink ID/fragment validity; no external runtime API dependency; stale cover/citation changes detected.
