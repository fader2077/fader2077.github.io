# Local portfolio preview

Approved scope: update the existing static HTML/CSS/JavaScript portfolio locally using resume.tex, resume.docx, the student-award supporting document, and relevant Drive assets. Preserve index.html, projects.html, publications.html, cv.html, GitHub Pages compatibility, and the existing Slate/Indigo identity. Do not push, publish, or change Drive files.

Design: restrained research portfolio; information density 6/10, visual variance 4/10, motion 3/10, asset dependence 6/10, identity fidelity 9/10. Inter and system Chinese sans-serif, JetBrains Mono labels, 4px spacing scale, 12–16px radii, soft shadows, 150–250ms transitions.

1. Clone into portfolio-preview and use a local preview branch.
2. Inventory source documents and extract only relevant images into web assets, retaining provenance. Keep raw private files outside the served site.
3. Use one content source to generate the four static pages. Prioritize current research, representative projects, publication statuses, experience, awards, and a readable CV.
4. Consolidate native interactions, combined filters, accessible dialogs, mobile navigation, reduced motion, and optional version-pinned Live2D. Remove unused runtime libraries.
5. Build, verify content and local asset links, start a localhost preview, and present the result for the user's review. Repository updates require a later explicit instruction.

Ruling: the user's approval authorizes the complete local preview, so intermediate design checkpoints do not halt local implementation. Preserve all source documents.

Content rules: never infer acceptance from submission; treat the October resume as newer than September application text, retaining unresolved claims as dated records. Avoid publishing private review emails, manuscript tracking IDs, signatures, student IDs, or confidential project internals. Project diagrams must be identified as diagrams, not screenshots.
