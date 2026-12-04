# Portfolio usability and research presentation Implementation Plan

> For agentic workers: Use superpowers:executing-plans to implement this plan task by task.

**Goal:** Implement the six improvements approved by the user on 2026-10-16 in the local portfolio.
**Architecture:** Preserve the static generator and current visual design. Store project/case-study/evidence records in portfolio.json; generate image variants and citation exports; use small native browser modules for docking and copying.
**Tech Stack:** Python/Pillow, HTML/CSS, native JavaScript, existing Live2D/Pixi and sprite pet. No new browser dependency.
**Spec:** The accepted six-point review in this conversation.

## Global Constraints
- Local preview only; no commits, push, or publishing.
- Preserve English interface, year sorting, sources, status labels, full original evidence, user avatar, Live2D, pet switching, chart motion and click effects.
- Never invent contribution claims, measured results, bibliographic fields, or personal h-index.

## Review Focus
- Mobile companions must tuck away while scrolling and stay in viewport after dragging/resizing.
- Reduced-motion, close/switch cancellation, and voice lifecycle must still work.
- Gallery thumbnails must never replace original full-resolution viewer/download targets.
- Filtered year groups and links must reflect only visible records.
- Clipboard failure must leave a keyboard-accessible manual-copy path.

### Task 1: Canonical records and project case studies
- [x] Move rendered project/evidence records from build_site.py into portfolio.json, preserving every stable ID, URL and image.
- [x] Add problem/contribution/method/evidence/limitations fields from existing documented records.
- [x] Render these sections and verify generator/assistant share exact project records.

### Task 2: Responsive images
- [x] Add scripts/build_thumbnails.py and image-variants.json; create 480/960px WebP previews without altering originals or animated sprites.
- [x] Use previews in cards/reels; lazy-load dialog originals only when opened.
- [x] Check viewer and download target original files; compare gallery resource bytes.

### Task 3: Research navigation and citation exports
- [x] Generate year groups/navigation and canonical citation text/BibTeX for verified DOI records.
- [x] Add native copy controls with manual-copy fallback and .bib downloads.
- [x] Collapse metric/source explanations; verify filtering, jumps, citation contents and scope.

### Task 4: Companion dock and unobtrusive messages
- [x] Add assets/js/companion-dock.js with drag handle, viewport clamping, collapse/expand and reading tuck behavior for both companions.
- [x] Replace large automatic messages with compact notes; hide notes when reading or opening the full guide.
- [x] Verify motion policy, speech bridge, native actions, mobile, keyboard and close/switch.

### Task 5: Readability and touch targets
- [x] Raise relevant secondary type to 12–14px and interactive targets to 44px.
- [x] Fix light-theme figure footer contrast; preserve effects and focus states.

### Task 6: Acceptance and documentation
- [x] Run meaningful content/domain checks and desktop/mobile browser acceptance.
- [x] Inspect screenshots, image byte reductions, keyboard/manual-copy path, and zero JS errors.
- [x] Update implementation notes and deliver local preview.
