# Portfolio highlights and paper sharing Implementation Plan

> For agentic workers: implement inline with superpowers:executing-plans. The user approved the three-item design in the preceding message.

**Goal:** Add three homepage research outcomes, one static shareable page per paper and responsive home-reel previews with original-image inspection.
**Architecture:** Keep the existing static generator, canonical portfolio.json and native JavaScript. Use root-level paper-<slug>.html URLs so existing local assets and guide links continue to resolve. Reuse the same paper content renderer for dialogs and standalone articles. Render per-paper 1200×630 share images from HTML using the existing local Chrome runner.
**Tech Stack:** Python/Pillow thumbnail helper, native HTML/CSS/JS, local Chrome CDP. No new browser dependency.
**Spec:** User-approved three-item request, 2026-10-21.

## Global Constraints
- Local review only; no commit, push or publishing. Keep the current explicitly authorized preview directory and URL.
- Preserve existing pages, dialog fragment URLs, publication status/year sorting, source provenance, assistants, pet, themes and effects. Live2D stays removed.
- Source imagery is preserved; missing paper figures use an explicitly labeled profile cover, never an invented experiment.
- All claims and selected-record copy come from canonical research/project records.

## Review Focus
- Long paper titles and figure-less/under-review papers have readable, status-accurate share cards.
- Standalone content, assets, canonical tags, structured data and links work without JavaScript.
- Multiple openers of the same project dialog return focus to the actual opener.
- Reel lists load preview variants; original files load only on deliberate enlargement.
- Existing source/citation/assistant behavior remains valid on every new route.

### Task 1: Homepage outcomes
Files: portfolio.json, build_site.py, sharing.css, main.js, scripts/test_portfolio_sharing.py.
- [x] Add three canonical project/publication references for ZELPHA, GraphRAG and Scientific Storytelling.
- [x] Write/run failing output checks for exactly three sourced outcomes and their links.
- [x] Render concise problem/contribution/evidence cards before the media reel; preserve the existing project grid.
- [x] Fix shared-dialog focus ownership and verify each opener returns focus correctly.

### Task 2: Static paper pages and share images
Files: portfolio.json slugs, build_site.py, scripts/build_share_cards.py, scripts/render_share_cards.mjs, sharing.css, tests.
- [x] Write/run failing checks for all 18 independent pages, article metadata, sources/status and unique 1200×630 PNG previews.
- [x] Add stable paper slugs; extract shared publication body rendering; retain existing native dialogs and add visible standalone links.
- [x] Generate canonical/OG/Twitter/ScholarlyArticle metadata and sitemap entries, including explicit manuscript status.
- [x] Render HTML share covers using authentic paper images when available, with labeled portrait fallback otherwise; inspect long-title and figure-bearing cases.

### Task 3: Responsive reel and acceptance
Files: portfolio.json media_reel, build_thumbnails.py, build_site.py, main.js, sharing.css, docs.
- [x] Write/run failing checks for responsive raster previews and original viewer targets.
- [x] Move the existing nine reel records into canonical data; use preview_image() and a lazy native original-image dialog. Preserve SVG originals and the existing controls.
- [x] Verify builds, domain/content tests, desktop/mobile/no-script routes, source links, citation fallback, reel enlargement/focus and zero JS exceptions.
- [x] Complete final independent review, address important findings and deliver the local preview.
