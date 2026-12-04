# Paper enrichment and resource-link audit — 2026-10-22

This local update adds source-attributed detail for all 18 publication records in `assets/data/paper-details.json`, and conservative resource relationships for all 18 publications and 12 projects in `assets/data/resource-links.json`. It does not edit publication statuses, the four existing numeric results objects, original documents, or the public site. No commit, push or publishing is performed by this work.

## What the abstract labels mean

- **Original abstract** (`source-abstract`): reproduced English source text, with attribution and either a verified open license or an author-supplied local source.
- **Abstract summary** (`editorial-summary`): new website prose explaining the accessible evidence. It is not presented as an author's original abstract. The method and findings sections distinguish a documented implementation from a title, program listing or prospective plan.
- An empty `source_url` means the cited author document is local and not hosted. `local_source` records its basename or provenance; the renderer must display the source label without inventing a download link.

Six records have original English abstracts: pub-1, pub-3, pub-4, pub-13, pub-14 and pub-18. The remaining twelve use editorial summaries. Chinese author abstracts in the agricultural material are summarized in English rather than called original English abstracts.

## Publication coverage and evidence

| Record | Evidence inspected | Added detail and limits |
|---|---|---|
| pub-1 · ZELPHA | [IEEE Xplore article](https://ieeexplore.ieee.org/document/11419757/), [pinned author report](https://github.com/fader2077/Zelpha/blob/2fc13525808d9097bd01b9f3644ad642a1fd14dd/docs/report/Main.md), [pinned CSV](https://github.com/fader2077/Zelpha/blob/2fc13525808d9097bd01b9f3644ad642a1fd14dd/docs/results/final_results.csv), cached Crossref metadata | Original abstract under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Method covers equivariance, sensitivity constraints and prototype margins. Findings preserve the existing all-backbone interpretation and disclosed regressions. Continuous scaling and broader validation remain limitations. |
| pub-2 · Industrial maintenance IoT | Supplied résumé title/scope record; exact-title public search | No accessible full manuscript or publisher abstract found. Summary states the application scope; model, sensor and evaluation details remain unspecified. Canonical status is unchanged. |
| pub-3 · JIC ocular classification | [Official full-text PDF](https://www.itiptw.com/JIC/JIC-161-DOI-007.pdf), pp. 14–20; [publisher record and license](https://www.itip-submit.com/index.php/JIC/article/view/161) | Original abstract under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/), with attribution. The original abstract's broad self-attention claim is retained as source text, while editorial findings follow Table 3. Epoch-time/narrative inconsistency and missing external validation remain explicit. |
| pub-4 · Sustainable AIoT education | [Publisher-deposited Crossref abstract](https://api.crossref.org/works/10.4018%2FJOEUC.361716), cached license metadata, prior full-text audit; local hydroponic project report | Original abstract under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Sustainability and net-zero wording is identified as the source abstract's intended benefit, not measured savings. Existing Type A table remains unchanged. |
| pub-5 · ITAOI ocular comparison | Supplied résumé; visually inspected author award certificate | Award title matches the conference contribution. No conference abstract or table found. JIC numerical results are not transferred to this paper. |
| pub-6 · Weakly supervised watermark removal | [IEEE Xplore proceedings abstract](https://ieeexplore.ieee.org/document/11550015), [DOI](https://doi.org/10.1049/icp.2026.1954); visually inspected Paper 59 presentation certificate | Editorial summary adds multi-view preprocessing, ensemble voting, response-map fusion and inpainting from the official abstract. Model names and restoration metrics remain unavailable. Full abstract is not reproduced because a suitable reuse license was not established. |
| pub-7 · Steel-industry power usage | [NCWIA official program, paper 89](https://ncwia.org.tw/resource/datas/NCWIA2025_%E5%A4%A7%E6%9C%83%E8%AD%B0%E7%A8%8B_V5.pdf), prior program verification | Program verifies title/authors only. No prediction model, correlation coefficient, energy savings or performance score is invented. |
| pub-8 · Global/local medical multi-task framework | Supplied résumé; related MobileViT/U-Net author proposal in Downloads/中正114成績專題.pdf, printed pp. 6–8 | The proposal grounds the intended down/up-sampling feature-sharing design. It uses prospective language and is not treated as the completed conference paper. Proposed FLOP reductions and expected gains are not reported as results. |
| pub-9 · VoVNet-OSA U-Net | [Official IEEE Xplore abstract](https://ieeexplore.ieee.org/document/10853025), [DOI](https://doi.org/10.1049/icp.2024.4192), existing results audit; visually inspected title-matching acceptance notice | Method adds DownOsa/UpOsa, adaptive pooling and classification head. Existing author-copy table is immutable; it is not reattributed to newly retrieved publisher full text. Fresh author-copy access was restricted. No segmentation Dice/IoU improvement is asserted. |
| pub-10 · Tree-model data cartography | [ACM DOI record](https://doi.org/10.1145/3698263.3698266), cached Crossref metadata, résumé | Public record confirms publication, while algorithm coordinates and experiment details remain unavailable. Related local text is incomplete. Alternate-title MLPR acceptance evidence is deliberately not treated as an exact-title match. |
| pub-11 · Natural-language hydroponics | Downloads/備審資料交大 (1) (自動儲存).docx; Downloads/專題研究成果.docx; Downloads/中正114成績專題.pdf, printed pp. 9–12; title-matching TANET notice | Editorial summary grounds the knowledge/sensor/control integration and question-type comparison. Local project observations are identified as project evidence rather than exact full conference text. No crop-yield, accuracy effect-size or resource-saving claim is added. |
| pub-12 · Agricultural KG and PEFT | Author-supplied .sources/hydroponic-poster.pptx, slide 1 text; title-matching ITAOI presentation certificate | Graph schema links crop stages to nutrients, disease management and climate. Poster identifies Raspberry Pi, pH sensing and candidate language models. PEFT settings and quantitative comparisons are absent. English summary is editorial. |
| pub-13 · Smart nutrition | Full author poster assets/img/smart-nutrition-poster.webp, visually inspected | Original English abstract transcribed with line breaks normalized. Method and prototype examples are separated from health-effect claims. Edge deployment is future work in the poster. |
| pub-14 · GPS recycling | Full author poster assets/img/gps-recycling-poster.webp, visually inspected | Original English abstract transcribed with line breaks normalized. Edge classification, Socket/SQLite and map/dashboard pipeline are documented. Carbon calculations and low-power/performance claims lack independent measurements. |
| pub-15 · Bottle sorting | Full author poster assets/img/bottle-sorter-poster.webp, visually inspected | Editorial summary grounds model/device/data integration. No accuracy, throughput or cost saving is invented. Conflicting dataset-total wording is not resolved by guessing. |
| pub-16 · EEG edge intelligence | Supplied résumé title/scope; exact-title public search | No public abstract, dataset or full protocol found. Summary makes clear that physical priors, self-supervision and edge operation are title-level scope. |
| pub-17 · Early-childhood material generation | Supplied résumé title/scope; exact-title public search | No public abstract or educational evaluation found. No assumed age range, model, user study or measured learning outcome. AIMOOC is not linked merely because both involve education. |
| pub-18 · MHTR-DGWN | Downloads/MHTR-DGWN_TANET2026_English_Abstract_3Authors.docx; D:/ICETA2026_MHTR_DGWN_Delivery_20260917/main_mhtr_with_router_fig.tex | Exact-title, three-author English abstract reproduced from the user's local document. Method explains fixed node/horizon weights and held-out calibration. Manuscript outcomes remain under-review author results. TANET filename versus IET-ICETA canonical venue is disclosed as unresolved version identity; no status/venue change is made. |

## Retrieval and source-quality notes

Internet retrieval followed the agent-reach web route (Jina Reader) and primary publisher/registry sources. IEEE Xplore supplied readable source text for ZELPHA and both IET proceedings entries. The ACM and IET library pages returned security challenges; no attempt was made to defeat them. Publisher-deposited Crossref metadata supplied the JOEUC abstract and license.

Several previous cache filenames overstate the content actually saved:

- `.preview/research-20261021/zelpha-publisher.pdf` cannot be opened as a PDF. The present ZELPHA enrichment is instead grounded in the accessible IEEE Xplore article.
- `.preview/research-20261021/aiot-publisher.txt` contains a 429 response. The JOEUC original abstract comes from Crossref, while its numeric results continue to cite the prior full-text audit.
- `.preview/research-20261021/vovunet-author.pdf` is a PDF of an OpenReview 403 page. The newly retrieved official abstract verifies architecture only. The previously recorded numeric table remains untouched and keeps its prior author-copy provenance.

The local `Downloads/備審資料交大 (1) (自動儲存).docx` contains copied bottle-sorting descriptions under unrelated agricultural/GPS headings and incomplete descriptions for other work. Those paragraphs were not used to infer methods. Poster text and title-matching records take precedence for those entries.

An award-application DOCX groups IJAHUC with submission/review material, while the current canonical portfolio records it as accepted. The supporting document's chronology is uncertain. This task neither resolves nor changes that status; its new summary avoids repeating an unsupported acceptance claim.

The public traffic repository's `main.tex` has a different title and placeholder authors. Its baseline experiment is therefore not substituted for the local MHTR manuscript or original abstract.

## Resource identity review

All 18 publication keys and all 12 project keys are explicit, including empty relationships where a match was not supported. Seven publication/project pairs are confirmed by title and content:

| Publication | Project | Related material |
|---|---|---|
| pub-1 | zelpha | — |
| pub-11 | hydroponics | material-11 |
| pub-12 | hydroponics | material-8 |
| pub-13 | smart-nutrition | material-6 |
| pub-14 | gps-recycling | material-5 |
| pub-15 | bottle-sorter | — |
| pub-18 | traffic | — |

Additional publication/material matches are pub-5 → material-2, pub-6 → material-3 and pub-9 → material-9. These match the title visible in the award, presentation or acceptance evidence. Project/publication relationships are reciprocal.

The other project records were reviewed: graphrag, storytelling, microgrid, animal-rag, lgx-audit and aimooc. Their source repositories are linked from their project resource sets, but none is assigned to a publication from similarity alone. Git remotes under `.sources/repos/*/.git/config` confirm repository names. The animal project includes its separately confirmed goat GraphRAG repository.

The JOEUC paper and hydroponic project share a documented prototype/evaluation context, but the local report is not the exact journal manuscript. No automatic pub-4/project link was added. The tree-model paper does not receive an LGX-Audit link, and the early-childhood manuscript does not receive an AIMOOC or storytelling link.

All 20 material records were considered:

| Material | Decision |
|---|---|
| material-1 · NYCU award | Personal academic award; no publication match. |
| material-2 · ITAOI 2025 award | Exact ocular-contribution title → pub-5. |
| material-3 · ICETA 2025 presentation | Exact watermark title and authors → pub-6. |
| material-4 · Health App competition | Distinct app competition; no publication match. |
| material-5 · GPS recycling | Exact poster title → pub-14 and gps-recycling. |
| material-6 · Smart nutrition | Exact poster title → pub-13 and smart-nutrition. |
| material-7 · AI Forum presentation | Generic attendance/presentation certificate with no paper title; not attached to pub-15. |
| material-8 · ITAOI agricultural expert system | Exact title → pub-12 and hydroponics. |
| material-9 · ICETA 2024 acceptance | Exact VoVNet-OSA title → pub-9. |
| material-10 · ACM MLPR acceptance | Alternate title, “Revolutionizing Tree-Based Machine Learning: An Innovative Approach”; not linked without a verified version bridge. |
| material-11 · TANET acceptance | Exact natural-language hydroponics title → pub-11 and hydroponics. |
| material-12 · Academic summary | Academic record; no publication match. |
| material-13 · Book Award 2022 | Academic award; no publication match. |
| material-14 · Book Award 2023 | Academic award; no publication match. |
| material-15 · Book Award 2024 | Academic award; no publication match. |
| material-16 · Kaggle ranking | Separate competition record; no ocular-paper identity inferred. |
| material-17 · TOEIC | Language credential; no publication match. |
| material-18 · Fortinet Associate | Expired credential; no publication match. |
| material-19 · Fortinet Fundamentals | Expired credential; no publication match. |
| material-20 · IET Autumn School | Training record; no publication match. |

No unaudited demo, slide deck or dataset download is invented. The traffic project links its public baseline source with an explicit baseline label, while the manuscript publication does not imply the public repository contains the calibrated router.

## Validation

`python scripts/test_paper_details.py` first failed because the two new data files did not exist, then passed all seven checks after implementation. Checks cover complete IDs, attribution fields, supported abstract kinds, original-text license/local-source basis, reciprocal project links, valid material IDs, local asset existence, conservative identity exclusions and absence of unsupported numeric outcomes in records without result evidence.

SHA-256 checks pin the complete pre-existing results objects for pub-1, pub-3, pub-4 and pub-9. This validates that all four numeric tables and their protocol, source and caveat text remain unchanged. Enrichment does not add or alter canonical publication status fields.


## Original figure follow-up — 2026-10-23

The exact-title, three-author English MHTR abstract DOCX/PDF files contain no figures. The author-provided `MHTR_DGWN_TANET2026_Poster_v3_official_compliant.pptx` matches the same title, three authors and Paper 2026-P-0141. Its embedded `ppt/media/image1.png` is extracted unchanged as `assets/img/paper-details/mhtr-author-architecture.png`, with responsive previews and a separate original link. It illustrates the same forecast/last/day/week router and is labeled as a poster draft, not a published result. Other embedded plot images were excluded: the 60-minute plotted value differs from the poster summary/author abstract. No poster contact details or complete private source document is served. Canonical publication status and all four existing result tables remain unchanged.
