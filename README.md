# Jie-Xin Li - Research and Engineering Portfolio

A static portfolio built with HTML, CSS, and native JavaScript. The pages can run on GitHub Pages without a frontend build step or runtime package installation.

This checkout is a local review copy. It has not been committed, pushed, or published.

## Preview

```powershell
cd "D:\resume (2)\portfolio-preview"
python -m http.server 8765 --bind 127.0.0.1
```

Open http://localhost:8765. The chart carousel and filters use JavaScript modules, so use the local HTTP server instead of opening a file directly.

## Pages and interactions

The site includes About, Research Evidence Atlas, Projects, Publications, Related Materials, CV, and Search pages. Project cards reveal details on hover, keyboard focus, and touch, and open accessible native dialogs. Search and category/status filters cover projects, publications, and records. The theme switch saves dark or light mode.

`atlas.html` maps the canonical publications, projects, explorable results, public code and supporting records into a source-auditable 3D view. The homepage keeps Figures as its default visual and loads the local Three.js Atlas only after Atlas is selected. Filters and selection are shareable in the Atlas URL. The complete linked HTML index, local poster and canonical destinations remain usable when JavaScript or WebGL is unavailable. See `docs/RESEARCH_EVIDENCE_ATLAS.md`.

The About page rotates three research and prototype figures every six seconds. Visitors can pause it or move between figures; hover, keyboard focus, a hidden tab, and reduced-motion preferences pause automatic movement. A separate photo reel has manual controls. The education section lists undergraduate and graduate advisors.

The floating research guide answers documented questions about papers, projects, education and awards, with source links and optional browser text-to-speech. Pixel Weaver Q is the sole optional animated companion, with Wave, Jump, Think, Work and React controls plus sixteen-direction pointer response. Its original sprite sheet is unchanged. The pet can be dragged, reset, collapsed or hidden; Reduce Motion keeps a still frame. The assistant retains the user-selected hatless violet-haired avatar. Live2D models, model choices, renderers and runtime dependencies were removed on 2026-10-21; the original model files are archived outside this preview directory.

The companion shares a movable dock with pointer and keyboard controls, saved position, Reset and Collapse. On mobile it stays tucked after scrolling until explicitly expanded. Compact automatic notes lead to full guide answers; hiding, switching or closing the guide cancels pending speech. Publications have filtered year navigation, citation copying with a selectable manual fallback, and BibTeX downloads for verified DOI records.

## Content and sources

`assets/data/portfolio.json` is the canonical source for publications, CV sections, the full project archive, 12 illustrated project case studies, and Related Materials descriptions. Each case study distinguishes the problem, contribution, method, evidence and limitations. Verified DOI citation text and BibTeX exports are generated from the same records. After content or image changes, use the full regeneration workflow below; preparing HTML alone does not refresh the PNG share covers. Preview cards use responsive WebP variants; the enlarged viewer and downloads retain the original served evidence images.

The current publication audit contains 18 records: 6 published outputs, 1 accepted article, 8 other conference contributions, and 3 manuscripts under review. A conference contribution is not described as a journal publication. Six records now include source-backed DOI identifiers: five verified through Crossref and the JIC identifier printed in its official PDF (resolver availability unconfirmed). Two IET conference papers now have formal proceedings records; their conference edition and publication year are displayed separately. Each Publications title opens a research note with the question, approach, supported takeaway, source basis, and an authentic figure or poster where available. The card itself shows a short overview; unverified metrics are omitted and under-review manuscript results are labeled as such.

The Related Materials page opens cropped or redacted excerpts in an enlarged viewer with zoom, previous/next controls, and a separate download action. It covers awards, presentation records, academic results, training, and credentials. Personal identifiers, contact details, validation codes, and QR codes are redacted from the displayed derivatives. Full source documents remain outside the served site tree. Image sources and treatments are listed in `docs/ASSET_SOURCES.json`.

Eight projects are selected for the homepage and twelve illustrated projects appear on the Projects page. The additional research projects include AIMOOC, a 3D-printed bottle sorter, GPS-aided recycling, and smart nutrition. The hydroponic project includes physical prototype and controller photographs. Paired authentic images on selected cards cycle every nine seconds, with reduced-motion support. Animal Medicine RAG and Goat GraphRAG remain featured. The preview shows the Animal RAG interface, but does not claim the full API, vector store, speech stack, or local model was running. Other local-run limits are recorded in `docs/LOCAL_PREVIEW_NOTES.md`.

Project cards use prominent site-authored category SVGs. Profile-link icons use an inline Simple Icons GitHub mark and Lucide OpenReview-book/email SVGs. License texts are included in `docs/third-party/` and summarized in `docs/THIRD_PARTY_NOTICES.md`.

## Homepage highlights and paper sharing

The homepage leads its research section with three source-linked outcomes: ZELPHA, Verifier-Guided Agentic GraphRAG, and Scientific Storytelling. Each separates the question, contribution, evidence and limitations. The original project grid remains available.

All 18 research records also have root-level `paper-<slug>.html` pages with their own title, overview, figures, status, canonical URL, Open Graph/Twitter tags and ScholarlyArticle metadata. Existing title-click dialogs and fragment links still work. Paper-specific 1200 × 630 PNG covers use authentic figures where available; other records use a clearly labeled profile cover. Public sharing previews require publishing these pages and assets; local checks cannot verify a platform's external unfurl cache.

All nine homepage reel slides use responsive raster previews or the original small SVG. View original opens an in-page viewer with zoom, Escape/backdrop dismissal, restored opener focus and a separate download action.

With the preview server above running, regenerate in another terminal:

```powershell
python scripts/prepare_atlas_assets.py --check
python scripts/build_thumbnails.py
python scripts/build_i18n.py
python scripts/build_site.py
node scripts/render_share_cards.mjs
```

The thumbnail helper requires Pillow. The cover renderer uses local Chrome and Node's built-in APIs; no browser package is installed. Set `CHROME_BIN` for another Chrome path or `PREVIEW_URL` for another preview address. The final command refreshes changed covers and reports unchanged ones as current. See `docs/PORTFOLIO_SHARING.md`.

## Research and navigation expansion

All 18 paper records now include source-attributed abstract text or an explicitly labeled editorial abstract summary, plus methods, findings/evaluation and limitations. Six abstracts are reproduced from licensed or author-supplied sources; the other twelve are website summaries. Attribution and license links are rendered. Confirmed paper/project/material relationships appear together under Research resources. Unavailable public files are omitted rather than guessed.

The homepage has compact expandable highlights, a sticky chapter navigation and reading progress. The active chapter remains visible in the horizontally scrollable mobile navigation. Existing effects, chart rotation, image viewers and companion remain available.

Publication/project/material filters persist supported type/status/year/query values in the URL and restore them on reload and Back/Forward. Header Search (or Ctrl/Cmd+K) opens a native cross-site search dialog over 50 records without changing underlying page filters. `search.html?q=ZELPHA&kind=publication` is a shareable full search page, with a no-script paper index fallback.

Four papers have interactive results: ZELPHA, ocular classification, sustainable AIoT education and VoVNet-OSA U-Net. Model/metric controls, hover/keyboard exact values, original/selected CSV downloads and reduced-motion support preserve source conditions and units. All 14 ZELPHA backbones, including failures and the negative RepVGG-B2 difference, remain visible by default. Static figures/tables are retained. The MHTR page additionally includes an extracted author architecture figure; inconsistent poster result plots were excluded.

Shared identity, About/CV/advisor content and update dates come from canonical records. An import map versions all child modules with the entry revision. Default offline audit checks local assets/fragments, search index, citations and cover freshness; HTTP checks are explicitly optional. See `docs/PORTFOLIO_EXPANSION.md`, `docs/PAPER_ENRICHMENT_20261022.md`, `docs/RESEARCH_EXPLORER.md` and `docs/SITE_AUDIT.md`.

## Validation

```powershell
python scripts/build_site.py
python scripts/verify_content.py
python scripts/audit_site.py
python -m unittest discover -s scripts -p "*test*.py" -v
python -m py_compile scripts/portfolio_extensions.py scripts/build_site.py scripts/audit_site.py scripts/prepare_atlas_assets.py
node --check assets/js/main.js
node --check assets/js/atlas-loader.js
node --check assets/js/research-atlas.js
node --check assets/js/assistant-guide.js
node --check assets/js/pixel-weaver-pet.js
node --test scripts/*.test.mjs scripts/test_assistant_knowledge.mjs scripts/test_guide_lifecycle.mjs
```

Publication and project lists use newest-first year ordering, including the detailed archive and CV. Source-linked venue metrics include publisher-reported Impact Factors and OpenAlex journal h-indices, checked on 2026-10-16. Metric-year/release labels and verification details are recorded in docs/JOURNAL_METRICS_AUDIT.md.

The 2026-10-16 refinement, local Chrome acceptance coverage, image-size comparison and screenshot locations are documented in `docs/USABILITY_REFINEMENT.md`.

The three research usability features (year navigation/citations, responsive evidence previews and canonical JSON content) were reverified after the 2026-10-21 model removal. See `docs/2026-10-21-PET_ONLY.md`.

Four publication dialogs include result tables, evaluation conditions, interpretation limits and source links. The JIC paper also includes its original Table 3 excerpt. ZELPHA numbers are explicitly labeled as an author-repository snapshot. See `docs/PUBLICATION_RESULTS_AUDIT.md` and `assets/data/research-sources.json` for provenance. Run `python scripts/test_publication_results.py` to check numerical fidelity.
