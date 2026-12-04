# Publication results audit — 2026-10-21

The update adds four source-linked results sections without changing the 18-record total. Data remains in assets/data/portfolio.json. DOI bibliographic exports are generated from it. This is a local preview; no commit, push or publishing was performed.

## Verified additions

| Record | Result and scope | Source |
|---|---|---|
| ZELPHA | 14 backbones × 2 configurations × 5 seeds = 140 CSV rows; mean robust-accuracy delta +5.67 percentage points, 9/14 improve. Four InceptionNeXt configurations remain near chance; RepVGG-B2 drops 15.00 points. This is a repository snapshot, not a new run or a substituted claim about the final journal tables. | Author repository revision 2fc13525808d9097bd01b9f3644ad642a1fd14dd, docs/results/final_results.csv and docs/report/Main.md |
| Ocular classification | All five Table 3 rows, pp.20; EfficientNet-B7 accuracy 87.16%, EVA-02_large 79.83%. Includes the original cropped Table 3 image. Full text supersedes the previous abstract-only interpretation. | Official JIC PDF: https://www.itiptw.com/JIC/JIC-161-DOI-007.pdf |
| Sustainable AIoT | Type A chi-square goodness-of-fit results; Q2–Q4 p-values 0.00077, 0.047, 0.015. Not an accuracy effect size or measured carbon saving. The inconsistent Type B significance label is disclosed rather than promoted. | Publisher-supplied full text at https://www.researchgate.net/publication/386342386_Building_a_Sustainable_Development_Education_System_for_Large_Organizations_Based_on_Artificial_Intelligence_of_Things, Table 3, p.16 |
| VoVNet-OSA U-Net | Nine author-copy classification results. BloodMNIST 98.77%; RetinaMNIST 57.25% versus UNet_VAR 58.25%. No claim of measured segmentation Dice/IoU gain. | Public author copy: https://openreview.net/pdf/596fb92d3793e2ebf352b0ac6cfb21c1c240bd4b.pdf, p.2 |

All tables include evaluation conditions, limits, source links and a checked date. The canonical summaries also update the text assistant's answers.

## DOI and year corrections

- JIC: 10.30211/JIC.202503.007 is printed on the official PDF cover. The identifier and citation can be exported; live resolver availability was not confirmed. The main card retains the working publisher-record link.
- Watermark paper: Crossref verifies 10.1049/icp.2026.1954, IET Conference Proceedings 2025(53), pp.95–96, published 1 June 2026. Conference edition remains 2025; the list and citation use publication year 2026. No restoration metric was found.
- VoVNet-OSA: Crossref verifies 10.1049/icp.2024.4192, IET Conference Proceedings 2024(22), pp.94–95, with publication date November 2025. Conference edition remains 2024; list/citation publication year is 2025. Result values are explicitly from the public author copy rather than asserted as independently checked against the final publisher PDF.
- NCWIA 2025: official program paper 89 verifies the steel-power title and four authors. This confirms the conference record, not numerical prediction performance.

The current status counts are 6 published outputs (3 journal, 3 conference), 1 accepted article, 8 other conference contributions and 3 manuscripts under review. Six entries now have a source-backed DOI identifier: five registry-verified plus the JIC identifier printed in its publisher PDF. A proceedings article remains type conference even when a registry represents its container as a serial publication. Unavailable accepted/under-review results are not invented or relabeled as published.

## Evidence and validation

assets/data/research-sources.json records links, scope, date, source hashes and the pinned repository revision. assets/data/research/zelpha-final-results.csv preserves the original author CSV. The original JIC PDF and retrieved registry metadata are cached under .preview/research-20261021/ for local audit; they are not added as published site assets.

10 content checks, 8 usability/results checks and all existing filtering/assistant/lifecycle checks passed. New result-fidelity checks failed against the old content before implementation, then passed. Chrome acceptance verified all four result tables at 390px mobile width, desktop rendering, original excerpt loading, clipboard/manual-copy fallback, year filtering and retained pet-only behavior with no JavaScript exceptions. Screenshots and the harness are under .preview/research-20261021/.

Final ZELPHA cross-check: the public article copy, Section IV-B (printed p.9420), explicitly reports the same +5.67-point all-backbone gain and +7.94-point ten-backbone conditional gain. The site now links this passage alongside the pinned CSV; its per-backbone table is still labeled as reconstructed from the author CSV, not independently rerun.
