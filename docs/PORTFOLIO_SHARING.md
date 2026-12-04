# Portfolio outcomes, paper pages and image previews — 2026-10-21

Local review only. No commit, push or deployment was performed.

## Result

- Three homepage highlights reference canonical project/publication records rather than duplicating scientific claims: ZELPHA, Verifier-Guided Agentic GraphRAG and Scientific Storytelling. Question, contribution, evidence and expandable limitations remain distinct.
- All 18 records have static root URLs, e.g. paper-zelpha.html and paper-mhtr-dgwn-traffic-forecasting.html. Publications lists and dialogs link to them. Existing fragment links still open the original research dialogs.
- The same body renderer serves the standalone page and dialog, including results, interpretation limits, figures, journal metrics, source links and verified citation controls.
- Every paper has a unique 1200 × 630 PNG share cover, canonical URL, article OG tags, Twitter tags and ScholarlyArticle JSON-LD. Corresponding-author asterisks are excluded from structured author names; all three authors of the traffic manuscript are retained. Under-review records have no datePublished.
- Existing paper figures are used where available. Missing figures use the existing portrait with an explicit profile-cover label. No experimental chart or result was invented.
- All nine homepage reel slides use responsive thumbnails (eight rasters) or the small original SVG. The original viewer image has no initial src; opening it loads the original, with zoom, fit, explicit download, Escape and opener-focus restoration.

## Update workflow

Keep python -m http.server 8765 --bind 127.0.0.1 running in the site root. In another terminal run, in order:

1. python scripts/build_thumbnails.py
2. python scripts/build_site.py
3. node scripts/render_share_cards.mjs

build_site.py generates HTML and prepares cover sources; render_share_cards.mjs rasterizes changed cover sources. Both steps are required after changing title, status, overview or imagery. The renderer caches source/image hashes. It uses a temporary owned Chrome profile and removes that profile on exit. CHROME_BIN and PREVIEW_URL override local defaults. Generated PNGs are served from assets/img/shares/; .preview/share-cards/ holds local intermediate HTML.

Public unfurling will only be possible after the user publishes the generated pages and images. Platform cache behavior has not been externally tested.

## Acceptance evidence

- verify_content.py: 10 checks passed.
- Python unit discovery: 11 checks passed, including independent page metadata, all cover dimensions and pub-18 author completeness.
- Node domain checks: filters, source-grounded guide knowledge and delayed-response lifecycle passed.
- Chrome sharing acceptance: three outcome cards and image-panel alignment, all three shared project-dialog openers, all nine reel slides, original zoom/download/Escape focus, 390px layout, article results, no-script under-review content, legacy publication fragments, zero JavaScript exceptions.
- Preserved-feature Chrome regression: pet drag/collapse/actions, guide speech lifecycle, light theme, desktop/mobile, filtered year groups, citation/manual fallback, four result tables, evidence previews and original downloads passed.
- Independent final review found the starred-author omission and incomplete rebuild instructions. Both were corrected; the new author assertion failed before the fix and passed afterward.

Screenshots: .preview/sharing-20261021/home-outcomes-desktop.png, home-outcomes-mobile.png, reel-preview-mobile.png, reel-original-desktop.png, reel-original-mobile.png, paper-zelpha-desktop.png, paper-zelpha-mobile.png, paper-results-mobile.png, paper-review-no-js.png. Browser harness: .preview/sharing-20261021/qa.mjs. Existing regression: .preview/research-20261021/qa.mjs.

Test-only correction: the first reel timeout came from issuing two competing smooth-scroll commands in one evaluation; the lazy image remained below the viewport. Acceptance scrolling now uses explicit instant commands, while site animation settings are unchanged. Screenshot review also found intrinsic image heights misaligning the three panels; an assertion reproduced it before the CSS fix and passed afterward.

Live2D remains removed. The existing assistant, sprite pet, effects, theme controls and source image files remain in use.
