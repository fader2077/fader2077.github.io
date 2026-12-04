# Year ordering and journal metrics — 2026-10-16

Publications, project cards, the detailed project archive, and CV lists are generated newest first. Multi-year projects use the latest recorded year. Present/Ongoing/Current records appear first. Ties preserve their existing order. Stable publication/project IDs and all research dialogs remain intact. Homepage publication highlights retain published/accepted/conference records while active manuscripts remain visible in Publications.

Metrics are maintained in assets/data/journal-metrics.json. Links appear on publication cards and inside research dialogs, including CV/homepage reuse. They describe journals, not individual papers or the author. Under-review manuscripts identify the figures as submission-venue metrics.

| Journal | Publisher-reported Impact Factor | Source label | OpenAlex journal h-index |
|---|---:|---|---:|
| IEEE J-STARS | 6.3 | Metric year not stated on publisher page | 164 |
| IJAHUC | 0.7 | 2025 | 32 |
| JOEUC | 5.1 | 2026 JCR release, not an asserted metric year | 58 |
| Computers, Materials & Continua | 2.4 | 2025 | 77 |
| Big Data | 2.0 | Metric year not stated on publisher page | 55 |

Impact Factor sources: [IEEE GRSS](https://www.grss-ieee.org/publications/journal-of-selected-topics-in-applied-earth-observations-and-remote-sensing/), [Inderscience](https://www.inderscience.com/jhome.php?jcode=IJAHUC), [IGI Global announcement](https://www.igi-global.com/newsroom/archive/igi-global-scientific-publishing-open/6779/) (publisher-authored announcement verified through the public BYU OpenCafe archive; archive URL is retained in JSON), [Tech Science Press](https://www.techscience.com/cmc/info/journal_overview), and [Sage](https://services.sagepub.com/journal/big-data/).

OpenAlex sources were matched by ISSN, not by fuzzy title lookup. Raw selected API fields and retrieval URLs are preserved in journal-metrics-openalex-snapshot.json. h-index is cumulative and specific to OpenAlex coverage; it must not be called the Scopus/SCImago h-index. OpenAlex two-year mean citedness is deliberately excluded from the Impact Factor field.

Personal h-index is not displayed. The known ZELPHA DOI has a Jie-Xin Li author ID affiliated with NYCU, but the known JOEUC and ACM records return no linked author ID for Jie-Xin Li. A complete public author profile could not be verified across these works. Journal of Information and Computing has no verified metric recorded; conference contributions receive no journal metric.

Validation: 10 content checks pass, including year order, multi-year/ongoing handling, complete archive, metric provenance and status labels. Chrome checks pass for the publication dialog, year/type filtering, sorted project/archive/CV lists, 390px layout with no horizontal overflow, and no JavaScript exceptions. Screenshots and the browser harness are under .preview/.
