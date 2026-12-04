# Local preview notes

Preview: http://localhost:8765

This is a local review copy. Nothing has been committed, pushed, or published. The source resume and original documents remain unchanged.

## Updated pages

- The navigation label is **Related Materials**. The page contains 20 searchable records spanning awards, research presentations, academic results, credentials, and training. Image records open in an enlarged viewer with zoom and gallery navigation; downloading is a separate button.
- The project cards restore image reveals on hover and keyboard focus; touch layouts keep the details accessible. Project dialogs include technical notes and repository links.
- The About page has an accessible figure carousel with a six-second interval, manual controls, a visible pause state, hover/focus pausing, and reduced-motion handling. It displays both a conference presentation photo and a user-provided travel photo.
- Education lists both undergraduate and graduate programs and names each advisor. The Selected Courses subsection has been removed.
- Light and dark themes persist across pages. A floating assistant provides site shortcuts and uses a distinct original illustration; its optional Live2D companion loads only on request. The About page uses the user's document headshot as a circular portrait, with the Taipei travel photo in the reel.
- Eight featured homepage projects remain concise; the full Projects page now has twelve illustrated entries. AIMOOC, the 3D-printed bottle sorter, GPS recycling, and smart nutrition have separate technical dialogs and real interface/poster imagery. Hydroponics adds prototype and controller photos. Prominent category icons and timed paired-image transitions appear on project cards. Project details distinguish poster and repository evidence from local service runs.

## Publication audit

The portfolio lists 18 research records: 4 verified Published records, 1 Accepted article, 10 Conference contributions, and 3 Under review manuscripts. Publisher pages or DOI records support the Published label. DOI-less conference items remain conference contributions. The JIC ocular-disease article now links to its publisher page and carries no unverified DOI.

## Local execution and privacy

The Animal RAG interface was opened locally from its public repository. The API, FAISS store, local model, reranker, and speech services were not started. Goat GraphRAG, SpatialInsight, and EcoGrid service or hardware dependencies were not run. The portfolio describes these limits next to the work.

The academic record excerpt shows class rank 3/53, department rank 6/101, GPA 3.85/4.0, and average 91.36/100. Displayed derivatives mask identifiers and private validation details. Fortinet credentials show their expiry date, 2025-11-04. Full documents and extracted originals are not part of the served tree.

The assistant switches between Pixel Weaver Q and the official Hiyori Live2D sample, both loaded only on request. Research lookup uses the curated local publication/project records, with source links and optional browser speech. The prior character-specific reference list and video embed remain removed. Hiyori model, motions, physics, and expression assets are self-hosted with copyright and license notices. Chrome checks confirmed actual model rendering, unclipped bounds at desktop and 390px, speech start/stop, the mouth-animation bridge, gestures, reduced-motion display, switching/close, and research deep links. See `COMPANION_IMPLEMENTATION.md`.

The About page includes the OpenReview profile URL supplied by the user. The profile endpoint challenged automated access during review, so the link is presented as supplied without a claim that its destination content was verified.

## Rebuild

```powershell
cd "D:\resume (2)\portfolio-preview"
python scripts/build_site.py
python scripts/verify_content.py
python -m http.server 8765 --bind 127.0.0.1
```

Original files, temporary checkouts, API credentials, and unredacted source documents are not served by this preview.
