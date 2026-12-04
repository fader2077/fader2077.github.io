# Research and navigation expansion — 2026-10-22 to 2026-10-23

This is the local implementation of the user's six approved items. No commit, push or publishing was performed. The existing visual language, themes, effects, rotations, source viewers, citations and sprite pet are retained; Live2D remains removed.

## 1. Research depth

Supplemental `paper-details.json` covers all18 papers. Six entries contain source abstracts with attribution and applicable license links; twelve are explicitly editorial summaries. Every record has method, findings/evaluation, limitations and sources. Inaccessible details remain stated as unavailable, rather than inferred. Original four numerical result objects and all canonical publication statuses remain unchanged.

The author-provided three-author MHTR poster supplied its architecture image. The exact-title three-author abstract documents contain no figures. The embedded architecture PNG is copied unchanged and served with responsive previews and an original link. Other poster plots were excluded because their 60-minute values conflict with that source version's summary. This does not upgrade the record's publication status. Source audit and version details: PAPER_ENRICHMENT_20261022.md.

## 2. Connected research resources

`resource-links.json` explicitly covers18 papers and12 projects. Seven confirmed publication/project pairs and seven publication/material matches are linked with stable IDs, alongside available paper, code, poster and data destinations. No demo, slide deck, dataset or award association is invented. The20 materials use stable material-1..material-20 IDs, preserving order. Deep links open existing image viewers; the non-image academic summary remains directly readable.

## 3. Long-page reading

Three highlight cards start with concise supported outcomes and native expandable question/contribution/evidence/scope. A sticky section navigation and progress bar provide position feedback. The current mobile chapter is horizontally brought into view without moving the page vertically. All original section content and project cards remain.

## 4. Shareable filtering and cross-site search

Supported filters own only `type/status/year/q`, preserve other parameters/fragments, hydrate controls, and restore Back/Forward. Search typing updates results immediately and writes URL after250ms; selects/buttons write immediately. Each page validates the values it actually supports.

Header Search and Ctrl/Cmd+K open a lazy native dialog over50 local publication/project/material records. The dialog preserves underlying filters. A permanent search.html page owns `q/kind` and provides a shareable link. Results use safe local destinations and text nodes; loading, retry and empty states are present. Escape closes even from a nonempty search input, restores focus, and restores prior page scrolling. No-script visitors retain a complete static paper index and topic links.

## 5. Source-backed interactive figures

Four datasets use the same native chart component: ZELPHA all14 backbones (five-seed robust/scale1/gain), JIC ocular accuracy/F1/training time, AIoT chi-square/p-value, and VoVUnet/UNet classification accuracy. Exact tables, source/protocol notes, keyboard/hover inspection, source CSV and selected-value export are available. Units are explicit and a fixed cross-model scale prevents selective-axis exaggeration. All negative/near-chance cases remain; reduced motion disables bar transitions. Static figures and tables remain the fallback. See RESEARCH_EXPLORER.md.

## 6. Shared profile and maintenance

Canonical profile fields drive identity, hero/CV text, social title, contact links and graduation date. Education display fields drive About cards, CV and guide answers. Source verification dates remain distinct from the overall content update date. An import map applies the content revision to transitive native modules, preventing fresh main.js from reusing an old child module.

Offline `python scripts/audit_site.py` checks all25 generated root pages, local paths/fragment IDs, image alts, all6 verified DOI exports, source registry coverage, 50-record search freshness and all18 PNG cover inputs/dimensions. It is read-only and offline by default. Optional HTTP checks distinguish confirmed404/410 from access restrictions/timeouts. Pure preconnect hints are excluded. See SITE_AUDIT.md.

## Rebuild and evidence

Keep the existing preview server on127.0.0.1:8765 running. Rebuild with build_thumbnails.py, build_site.py, then render_share_cards.mjs. No new runtime package is needed. The audit reports all18 cover images current.

Acceptance files and screenshots are under `.preview/expansion-20261022/`. `qa.mjs` checks URL reload/back, search/deep links/no-script, chapter position, exact negative results, all14 models, responsive light/dark, reduced motion, original figure preview and current child-module requests. Older research/sharing harnesses preserve the source viewer, citation fallback, project dialogs and companion behavior. Their initial wait now requires initialized modules; the old reset-on-reload assumption is replaced with explicit clean-URL navigation because filter persistence is intentional.

Independent source review confirmed abstracts, local poster identity and protected results; its missing-attribution/license finding was reproduced and fixed. A broader reviewer identified identity-copy drift and unversioned child modules before its run ended at a service usage limit. Both findings were reproduced and fixed; remaining acceptance was completed locally. No claim of a completed independent whole-branch review is made.

Latest HTTP pass:35 public endpoints verified,9 unverified,0 confirmed broken; exclusions/limits are in the JSON report. Unverified endpoints remain available and are not labeled broken. Reachability does not establish source authority or publication content.

## 7. Research Evidence Atlas

The local preview adds `atlas.html` and an opt-in homepage preview. `atlas.json` is generated from the same portfolio, resource-link and explorable-result registries as the existing pages; no research claim is restated manually in the scene. Its five visual kinds are publication, project, result, code and evidence. Only confirmed publication/project, record/evidence, record/result and record/code relationships become lines. Type and year affect grouping only and do not imply citations, collaboration or importance.

Three.js 0.186.0 and its core module are pinned locally under `assets/vendor/three/` with the MIT license. Five 3dicons V1 CC0 WebP images are stored locally as auxiliary interface cues; the actual scene symbols are site-authored mesh constructions. The homepage loader contains no Three.js import and dynamically imports the controller only after Atlas activation. Hidden tabs, offscreen scenes, reduced motion and the site motion setting stop idle rendering.

The semantic HTML index is the navigation authority. It exposes every title, year, summary, verified connection and destination without relying on canvas. A generated local poster remains visible for no-JavaScript, no-WebGL and initialization-error states. The offline audit checks canonical node coverage, unique IDs, finite coordinates, link endpoints, safe destinations, local runtime/license files, fallback markup and CC0 provenance.
