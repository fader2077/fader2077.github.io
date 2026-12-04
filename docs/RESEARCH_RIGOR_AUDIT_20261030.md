# Research Portfolio Rigor Audit — 2026-10-30

This is a read-only scientific and engineering audit of the evidence currently available in the portfolio data, supplied manuscripts, local repository clones, raw result packages, and public GitHub repositories. It does not infer that missing public evidence means a study was not performed. Records without a manuscript, protocol, or result table are marked **not assessable**, rather than judged scientifically weak.

## Audit dimensions

- **Scientific validity:** whether the protocol supports the stated conclusion.
- **Claim calibration:** whether the wording matches what was measured.
- **Evidence completeness:** whether a reviewer can inspect data, tables, figures, and limitations.
- **Reproducibility:** whether code, configuration, environment, seeds, and frozen outputs are sufficient to reproduce the claim.
- **Research return:** whether additional work is likely to produce a stronger paper or flagship project.

Severity uses four levels: **P0** immediate credibility risk, **P1** major research gap, **P2** material but bounded gap, and **P3** documentation or packaging improvement.

## Executive judgment

The portfolio should concentrate research effort on **Verifier-Guided Agentic GraphRAG, MHTR-DGWN, and LGX-Audit**. ZELPHA is already the strongest completed research record and mainly needs a reproducibility release and follow-up robustness study. Scientific Storytelling is the strongest systems-engineering candidate, but it needs an evaluation benchmark before it can support research claims.

The largest current credibility risks are **SpatialInsight**, **Smart Microgrid**, **DueHeadNet's unreconciled public numbers**, and the **standalone AIMOOC repository's completion claims**. These projects should be corrected or relabeled before they are promoted more prominently.

## Highest-priority findings

| Priority | Work | Finding | Required action |
|---|---|---|---|
| P0 | SpatialInsight | The public README presents ScanNet support, semantic 3D fields, and local spatial reasoning as implemented. The active semantic query code returns random coordinates and scores; top-down rendering is simulated; the frontend generates random points instead of loading `.splat` or `.ply` data. Core LERF/NerfStudio integration remains TODO. | Label it **prototype / simulated integration scaffold** immediately. Implement one real scene end to end, freeze the model and outputs, and report localization accuracy/mIoU plus spatial-QA accuracy. Do not claim ScanNet validation until a measured ScanNet result exists. |
| P0 | Smart Microgrid | `Is_Anomaly` is a rule flag based on rolling `|z|>3` or frequency below 49.8 Hz. The reported 15.94% is the fraction flagged, not a detection rate. The LLM explains correlations; no causal identification or labeled root-cause benchmark supports “root-cause analysis.” “Real-time” is also not established by replaying a static dataset. | Rename outputs to **rule-based event flags** and **correlation-informed explanations**. Add labeled or controlled injected faults, time-split evaluation, precision/recall/F1, detection delay, false-alarm rate, and expert review. Reserve “real-time” for a streaming latency/load test. |
| P0 | DueHeadNet | The portfolio states 77.83% vs 77.88% and about 33% fewer parameters, but those exact values are not present in the current public repository. The public CIFAR JSON reports a single-run best accuracy of 89.21 for one DueHeadNet artifact; Caltech/Flowers aggregate files repeat the same model result across comparison groups rather than independent seeds. | Reconstruct a canonical experiment manifest and explain which commit/config produced every displayed number. Run at least 5 seeds, use a fixed train/validation/test protocol, report mean±CI, parameters, FLOPs and latency, and compare with parameter-matched single-backbone and ensemble baselines. Until reconciled, remove the exact portfolio claim. |
| P0 | AIMOOC standalone repository | Documentation calls the system production-ready in demo mode, while browser video composition is explicitly simplified and full FFmpeg.wasm composition remains unchecked. The portfolio also describes features implemented in the separate Scientific Storytelling repository as if they belong to the standalone AIMOOC repository. | Split the records into **AIMOOC legacy Flask demo** and **integrated course-generation module in Scientific Storytelling**, with the correct code link for each screenshot and claim. Demonstrate a complete generated course package from real sources and evaluate factuality, quiz alignment, completion rate, latency and failure recovery. |
| P0 | EcoGrid repository hygiene | The public repository contains a committed `.env`, a SQLite database, and a bundled Node runtime including a roughly 70 MB executable. The repository provides synthetic-data generators but the portfolio does not clearly state which results are synthetic. GitHub does not detect a license even though the README says MIT. | Rotate any credential ever committed, purge secrets from history, remove runtime binaries/database artifacts, add a real license file, data cards, and label every synthetic result. Validate forecasting with chronological backtests and optimization with cost/carbon constraints and sensitivity analysis. |

## Flagship research candidates

### 1. Verifier-Guided Agentic GraphRAG — P1, highest research return

**What is strong:** the code contains hybrid text/vector/graph retrieval, evidence sufficiency and answer-verification logic, HotpotQA preparation, and retrieval metrics including supporting-fact recall, MRR, nDCG and path recall. The research question is coherent and aligned with evidence-grounded multi-hop QA.

**Main problems:** the public repository root documentation is nearly empty, and the checked clone contains no frozen `tests`, `runs`, or result package matching the portfolio's benchmark claim. Configurations hard-code a user-specific `api.txt` path and a default Neo4j password. Some judge configurations evaluate only ten examples per method and continue on judge errors. The use of validation-context and train-to-validation variants is not documented clearly enough for a reviewer to rule out protocol mixing.

**Minimum convincing study:**

1. Freeze an exact benchmark split and corpus manifest, with hashes and a strict ban on the synthetic fallback for reported runs.
2. Evaluate LLM-only, vector RAG, GraphRAG, IRCoT and the full agent with the same retrieved-token budget and model-call budget.
3. Report retrieval recall/precision/nDCG, path or supporting-fact recall, answer EM/F1, citation precision/recall, claim faithfulness, abstention calibration, latency, token cost and failure rate.
4. Run ablations for graph retrieval, sufficiency gate, evidence admission, iterative loop and answer verifier.
5. Use multiple judges or human adjudication on a preregistered sample; report judge disagreement and failures rather than silently continuing.
6. Publish the test suite, frozen run artifacts, environment lock, CI, license and a root README that reproduces one small run.

Recent GraphRAG evaluation work explicitly separates textual correctness from structural traceability and provenance; a 2026 evaluation found lexical metrics can correlate weakly with grounding metrics. The thesis will be stronger if it makes this separation central rather than treating answer F1 as the main outcome: <https://doi.org/10.1109/acdsa67686.2026.11468256>.

### 2. MHTR-DGWN — P1, strong numbers but narrow validation

**What is strong:** raw JSON, manuscript tables and the supplied summary agree. The chronological 60/20/20 split, train-only normalization and train-derived high-demand threshold are documented. Across seeds 42/43/44, the 60-minute MAE is approximately 14.49 versus 16.69 for demand-calibrated DGWN, a relative reduction of about 13.2%. Candidate-removal results are consistent across seeds.

**Main problems:** the router is a static node-and-horizon-specific calibration layer, not an input-dependent router. Mean weights assign roughly one third to the weekly pattern; removing weekly periodicity worsens MAE by about 1.84, so much of the gain may come from a strong seasonal prior rather than adaptive routing. Only PEMS08 and three seeds are reported. The public traffic repository contains only a small baseline implementation, not the complete MHTR method and raw package. The TANET/ICETA version identity remains unresolved.

**Minimum convincing study:**

1. Add PEMS03/04/07 or METR-LA/PEMS-BAY with the same chronological protocol.
2. Compare with seasonal naive, validation-tuned global convex ensemble, per-node ensemble, per-horizon ensemble, linear stacking and a truly input-dependent gate. This determines whether the proposed 8,160-parameter router is more than post-hoc calibration.
3. Evaluate missing sensors, distribution shift, holidays/events, peak periods and horizons beyond 60 minutes.
4. Add stronger public traffic baselines under a matched split and preprocessing pipeline, plus confidence intervals and paired tests.
5. Release the exact MHTR code, data-preparation hashes, raw per-seed predictions and calibration-only fitting script in the linked repository.

Multi-dataset traffic studies commonly use several PeMS datasets rather than only PEMS08, so cross-dataset validation is the most important next experiment: <https://arxiv.org/abs/2012.09641>.

### 3. LGX-Audit — P1, well-audited protocol but novelty and utility gap

**What is strong:** the repository has raw tables, per-seed/per-ratio analyses, protocol checks, an explicit no-label-leakage design, and clear separation between detection and the simulated human-relabeling step. The manuscript properly admits that removal provides only about +0.001 accuracy and frames the method as review prioritization.

**Main problems:** the chosen mean-plus-standard-deviation score obtains about 0.9870 AUROC, while the simpler all-epoch mean loss reaches about 0.9902. The current evidence therefore does not show that the proposed composite score is the best method. Evaluation is limited to CIFAR-10 with random symmetric flips, three seeds, and a narrow ConvNeXt sensitivity check. Comparisons omit standard label-error and training-dynamics baselines such as Confident Learning, AUM, EL2N/GraNd and forgetting events. High detection AUROC does not yet translate into strong downstream recovery.

**Minimum convincing study:**

1. Compare final loss, mean loss, mean+std, AUM, EL2N, forgetting events, Confident Learning and at least one recent noisy-label baseline under the same review budget.
2. Add asymmetric, class-dependent, instance-dependent and real-world label noise; do not present trigger-based backdoors as the same problem.
3. Add CIFAR-100 and at least one real noisy-label dataset; report confidence intervals and ranking stability.
4. Justify the selected score with a preregistered selection rule or adopt the empirically stronger simple score.
5. Evaluate human-review cost: accuracy recovered per 100 reviewed samples, calibration of suspiciousness, false-positive harm and inter-reviewer agreement.

Useful comparison anchors include Confident Learning (<https://jmlr.org/papers/v22/19-140.html>), AUM (<https://proceedings.mlr.press/v139/pleiss21a.html>) and EL2N/GraNd (<https://arxiv.org/abs/2107.07075>).

### 4. ZELPHA — P2, strongest completed paper

The paper has a DOI, a 14-backbone × 2-configuration × 5-seed experiment and an author CSV that reproduces the reported +5.67 percentage-point mean robust-accuracy gain. Negative cases are preserved, including near-chance InceptionNeXt results and the RepVGG-B2 decline.

The next work should test continuous/random scale changes, additional remote-sensing datasets, cross-dataset transfer, matched training budgets, calibration and statistical uncertainty. The public repository needs a license, environment lock, tests, CI, split manifest and one-command reproduction. This is a follow-up/reproducibility task, not a rescue task.

### 5. Scientific Storytelling — P1 as research, P2 as engineering

The system has meaningful architecture and API tests and appears more complete than the standalone AIMOOC repository. It lacks a research evaluation of factual support, figure grounding, content coverage, narration/visual alignment, pedagogical value, latency, cost, failure rate and repair-loop benefit.

A credible benchmark should include source-supported atomic claims, figure/table correspondence, concept coverage, slide/narration coherence, human preference and post-view comprehension. Paper2Video evaluates paired papers, slides and author videos with multimodal similarity, pairwise preference and comprehension-oriented measures (<https://arxiv.org/abs/2510.05096>); PresentAgent also uses quiz-based comprehension and subjective visual/coherence scoring (<https://aclanthology.org/2025.emnlp-demos.58/>). These are suitable external anchors.

## Other projects

| Work | Severity | Judgment and next step |
|---|---:|---|
| Animal Medicine RAG / Goat GraphRAG | P1 | The medication assistant uses four hand-written ground-truth questions and embedding cosine similarity. Goat experiments include more questions but still emphasize lexical/embedding similarity. Build a domain-expert-reviewed test set; add retrieval recall/MRR, claim faithfulness, citation accuracy, abstention, harmful-answer and contradiction tests. Keep the explicit “not a validated veterinary service” disclaimer. |
| Ultra-FGVC / SHIT | P1 | The training framework is more mature than the proposed ViT/Swin–BiLSTM architecture evidence. Separate the reusable trainer from the research model. Publish per-dataset baselines, multiple seeds, ablations for LSTM/cross-attention/metric loss, parameter/FLOP/latency comparisons and held-out test results. Rename the public project/repository before professional use; the current acronym is inappropriate for a research portfolio. |
| AIoT Hydroponics | P1 | The physical integration is credible, but user preference on question types does not establish agronomic quality, control safety or educational benefit. Add sensor calibration, uptime, control error, crop outcomes, expert answer scoring, unsafe-command handling and a real learning study. |
| EcoGrid Audit Predict | P1 | Architecture alone does not establish forecast or optimization value. Use chronological rolling backtests, naive/seasonal baselines, probabilistic intervals, tariff sensitivity, MILP feasibility checks, and measured cost/carbon outcomes. |
| Edge AI Fruit Recognition | P2 | Add the exact dataset/split, mAP/precision/recall, quantization loss, FPS, end-to-end latency, power and memory on the KV260, plus failure cases. |
| Bottle sorter | P2 | Add class-balanced recognition metrics, repeated mechanical-cycle success, throughput, jam rate, cost, energy and a confusion matrix under real lighting/backgrounds. |
| GPS recycling | P2 | Treat dashboard carbon values as estimates. Validate image recognition, GPS accuracy, upload failure handling, device power and the carbon model assumptions. |
| Smart nutrition | P2 | Add food-detection mAP, portion-estimation error, nutrient error against a reference database, uncertainty and unsafe-advice refusal. Do not imply clinical effectiveness without a qualified study. |
| AI Job Radar / crypto platform / course projects | P3 | These are engineering portfolio items. Add concise architecture, tests, deployment screenshots and security/data-handling notes; they do not need research-style claims unless evaluated as research. |

## Publication-by-publication triage

| Records | Assessment |
|---|---|
| pub-1 ZELPHA | Strongest completed record; extend robustness and reproducibility. |
| pub-3 ocular classification | Published evidence exists, but the next study needs patient- or subject-grouped splitting, duplicate/leakage checks, class-wise sensitivity/specificity, calibration and external-site validation. Image-level accuracy alone is not enough for a medical claim. |
| pub-4 sustainable AIoT education | The paper measures response preferences and prototype operation, not learning gain, carbon reduction or sustainability impact. Rewrite claims accordingly and add validated educational and resource outcomes. |
| pub-9 VoVNet-OSA U-Net | Results exist, including the negative RetinaMNIST result. Clarify why classification/reconstruction is a multi-task medical contribution, add segmentation/reconstruction metrics where applicable, stronger baselines, more training and uncertainty. |
| pub-6 watermark removal | Publication identity is verified, but method quality cannot be judged without datasets, model identities, PSNR/SSIM/LPIPS, localization metrics, baselines and ablations. High evidence-recovery priority. |
| pub-10 tree-model data cartography | Publication is verified, but the accessible record does not show the algorithm or quantitative evaluation. Obtain an author manuscript and code before using it as a methodological flagship. |
| pub-2, pub-5, pub-7, pub-8 | **Not scientifically assessable from current evidence.** Obtain the accepted manuscript/abstract, dataset, protocol and result tables. Do not transfer results from a related paper merely because titles or topics overlap. |
| pub-11, pub-12 | System concepts are supported, but PEFT settings, QA baselines, numerical expert evaluation and long-duration reliability are missing. |
| pub-13, pub-14, pub-15 | Treat as conference prototypes until model/device/user/energy evidence is added. |
| pub-16 EEG, pub-17 early-childhood GenAI | **Not scientifically assessable from title and status alone.** The next step is evidence recovery, not method criticism: manuscript, protocol, datasets, outcomes, ethics/participant details where applicable. |
| pub-18 MHTR-DGWN | Strong raw internal evidence; cross-dataset and simpler-ensemble comparisons are decisive next steps. |

## Recommended order of work

1. **Correct public credibility risks:** relabel SpatialInsight; correct Microgrid metrics and causal wording; separate AIMOOC implementations; reconcile DueHeadNet numbers; clean EcoGrid secrets/artifacts.
2. **Finish one defensible flagship at a time:** GraphRAG first if it is the thesis, then MHTR, then LGX-Audit.
3. **Recover evidence for published/accepted records:** pub-2, 5, 6, 7, 8 and 10 before spending time polishing their website prose.
4. **Build shared research infrastructure:** immutable manifests, fixed splits, environment locks, raw predictions, per-seed tables, claim-to-artifact links, CI, licenses and model/data cards.
5. **Keep prototypes honest:** hydroponics, animal RAG, nutrition, recycling and sorting can remain strong engineering work when their measured limits are explicit.

## Evidence inspected

- Canonical portfolio data: `assets/data/portfolio.json`, `paper-details.json`, `research-sources.json`, and `explorable-results.json`.
- Existing evidence audits: `docs/PUBLICATION_RESULTS_AUDIT.md` and `docs/PAPER_ENRICHMENT_20261022.md`.
- MHTR raw package: `D:/ICETA2026_MHTR_DGWN_Delivery_20260917`, including both raw JSON files and the manuscript source.
- Local repositories under `D:/resume (2)/.sources/repos`: GraphRAG, LGX-Audit, Microgrid, Animal RAG, Goat GraphRAG, Scientific Storytelling, AIMOOC, SpatialInsight, Traffic and ZELPHA.
- Public repositories and current GitHub metadata under `fader2077`, inspected read-only on 2026-10-30.

## Limits of this audit

No unpublished result is treated as peer reviewed. No missing manuscript is assumed to be methodologically weak. Heavy training runs and external services were not rerun. Findings about code completion are based on the checked commits and files; a newer private implementation may change the assessment. The audit distinguishes direct evidence from recommended reviewer expectations.
