> Current status — 2026-10-21: Live2D was removed at the user’s request. Only the research guide and Pixel Weaver sprite pet remain. Model assets and runtime dependencies are archived outside the preview directory. The notes below describe historical implementation and validation; see 2026-10-21-PET_ONLY.md for the current configuration.

# Local portfolio refinement — 2026-10-16

This is a local review implementation. No commit, push or publication was performed.

## Implemented behavior

- One canonical portfolio.json supplies the 12 rendered projects and 20 Related Materials records. Each project exposes Problem, Contribution, Method, Evidence and Limitations, with original technical notes retained. Existing URLs, IDs and source metadata are preserved.
- Static WebP previews use responsive widths and cached source hashes. Viewer/download links still target the original served images. Animated assets and the original Pixel Weaver sprite sheet are unchanged.
- Publications remain newest-first and add year navigation that follows filtering. Three verified DOI records provide citation text, BibTeX copying and .bib downloads. Clipboard denial opens a focused, selected manual-copy dialog. Venue metric/source explanations can be expanded; journal metrics are not represented as personal metrics.
- Both companions share a movable, keyboard-accessible, viewport-clamped dock with Reset and Collapse. Mobile scrolling tucks the dock until explicitly expanded. Short landscape screens resize the stage. Compact automatic notes link to full research answers. Pending speech is canceled after hide, switch or panel close.
- Relevant secondary text and touch controls are enlarged; chart footer contrast is corrected in light mode. Existing animation, click effects, themes, model actions and pet switching are retained.

## Rebuild and checks

Run from the portfolio-preview directory. Pillow is needed only for thumbnail generation.

~~~powershell
python scripts/build_thumbnails.py
python scripts/build_site.py
python scripts/verify_content.py
python scripts/test_portfolio_usability.py
node scripts/test_assistant_knowledge.mjs
node scripts/test_guide_lifecycle.mjs
node ".preview/usability/qa-all.mjs"
git diff --check
~~~

The generator builds citation exports automatically. The local browser harness requires Chrome, Node with WebSocket support, and the preview server on 127.0.0.1:8765.

Final verification: 10 content checks and 3 usability tests passed; assistant knowledge, delayed-speech lifecycle and changed JavaScript syntax checks passed. Real Chrome acceptance passed desktop, 390px mobile and 844×390 landscape paths with no JavaScript exceptions. It covers drag/clamp, scroll tuck, model switching, collapsed motion, year/empty filters, real clipboard copying, keyboard manual fallback, original evidence viewing/downloads and the five case-study sections. Independent review findings were fixed and regression-tested. git diff --check passed with line-ending warnings only.

## Local image observations

The 19 gallery source images total 5,702,693 bytes; their largest generated previews total approximately 731,336 bytes, about 87% smaller. The local gallery's initial resource observation decreased from about 5,099KB to 464KB. These are local comparison measurements, not a production performance score. Full-resolution evidence remains available in the viewer and download links.

## Visual evidence

Screenshots are in .preview/usability/: home-dock-desktop.png, mobile-reading-tucked.png, mobile-pixel-dock.png, landscape-dock.png, citation-manual-mobile.png, original-evidence-mobile.png, case-study-mobile.png, case-study-desktop.png and projects-light.png. The same directory retains the acceptance harness and progress ledger. Source/license history remains in COMPANION_IMPLEMENTATION.md, ASSET_SOURCES.json and THIRD_PARTY_NOTICES.md.

Landscape follow-up: the dock reserves navigation-header space and its move handle passes an actual hit test. Headless device emulation retained stale black pixels after rotation even with the frame hidden; fresh landscape reload renders correctly with and without the model. The harness checks rotation geometry and hit testing, then captures the fresh landscape render. No production rendering workaround was added for this automation artifact.
