# Research Evidence Atlas — Design Specification

Date: 2026-10-23  
Status: Draft for user review  
Delivery boundary: Local preview only. Do not commit, push, or publish without a later explicit request.

## 1. Purpose

Add a memorable, useful 3D exploration layer to Jie-Xin Li's academic portfolio. The Atlas must help researchers, hiring teams, and collaborators understand how publications, projects, code, results, and supporting evidence connect. It must remain a research-navigation tool rather than decorative animation.

Success means that a visitor can:

1. Recognize the five record classes from their 3D symbols.
2. Find a publication, project, result, code resource, or evidence record.
3. Inspect why two records are connected.
4. Open the existing canonical destination without losing current routes or content.
5. Use the same information without WebGL, animation, a pointer, or JavaScript.

## 2. Approved Direction

The approved direction is:

- A dedicated `atlas.html` page.
- A compact homepage preview that preserves the existing chart rotation.
- Five custom true-3D category symbols.
- A small, locally stored set of CC0 3dicons assets for labels and fallback presentation.

The implementation is a preserve-mode architectural extension. It keeps the current navy/indigo identity, JX wordmark, English copy, dark/light themes, content hierarchy, assistant, Pixel Weaver pet, chart rotation, click effects, project dialogs, source viewers, search, filters, deep links, and static GitHub Pages delivery.

## 3. Scope

### Included

- Generate one Atlas data file from the existing canonical portfolio, result, and resource-link data.
- Render an interactive Three.js scene on `atlas.html`.
- Add a compact Atlas mode to the homepage hero visual without removing the existing figure mode.
- Add filters, search, selection details, verified relationship descriptions, and canonical links.
- Add accessible DOM equivalents and static/no-JavaScript fallback content.
- Add local CC0 icon assets and provenance records.
- Add unit, integration, audit, and responsive browser checks.

### Excluded

- New research claims, inferred collaborations, invented metrics, or unsupported relationship lines.
- A 3D avatar, Live2D, VR mode, WebXR, game controls, physics simulation, or audio.
- Remote runtime APIs, hotlinked assets, analytics, login, databases, or an LLM backend.
- Replacing existing pages, changing existing slugs, or removing the current chart carousel and media reel.

## 4. Information Architecture

### Dedicated page

`atlas.html` uses the existing site header and footer. The route is added to the sitemap and to the global search index as a utility destination. Existing primary navigation labels remain unchanged; the homepage preview and relevant contextual links provide the initial entry points.

The page has four layers:

1. A compact title and explanation.
2. Atlas controls and legend.
3. The 3D scene with a synchronized detail drawer.
4. A complete accessible record list grouped by type and year.

The 3D scene occupies most of the first viewport on desktop. On small screens, the title and essential controls remain above a shorter scene, followed immediately by the accessible list.

### Homepage preview

The existing hero figure gains a native two-state control: `Figures` and `Atlas`. `Figures` remains the default and preserves the six-second chart rotation. Selecting `Atlas` shows a compact, reduced-node preview and an `Open full Atlas` action.

The homepage does not load the 3D runtime until the visitor selects `Atlas`. Mobile and no-WebGL visitors receive a locally rendered poster preview with the same action. This avoids adding another long homepage section and protects initial loading performance.

## 5. Records and Relationships

The Atlas generator produces `assets/data/atlas.json` from existing canonical files. Atlas content is not edited independently.

### Primary records

- 18 publication nodes from `portfolio.json`.
- 12 project nodes from `portfolio.json`.
- 20 related-material/evidence nodes from `portfolio.json`.

### Verified satellite records

- Result nodes from the four source-backed datasets in `explorable-results.json`.
- Code and other resource nodes from confirmed links in `resource-links.json`, deduplicated by canonical URL.

### Relationship rules

Only confirmed relationships are drawn as semantic lines:

- Publication to project.
- Publication or project to related material.
- Publication or project to source-backed result.
- Publication or project to confirmed code, paper, data, poster, or other registered resource.

Type and year determine position but do not create a claimed scholarly relationship. The interface calls these arrangements `clusters` or `orbits`, never citations, collaborations, or dependencies.

Each rendered line has a readable relationship label in the detail drawer. The generator rejects dangling IDs, duplicate node IDs, unsafe destinations, unsupported record kinds, and relationship endpoints that are absent from canonical data.

## 6. Spatial Model

The scene uses a deterministic orbital layout rather than a continuously changing force simulation.

- The central JX research hub anchors the camera and is an orientation marker, not a content claim.
- Publications form the nearest orbital band.
- Projects form the middle band.
- Evidence and related materials form the outer band.
- Results and code resources sit near the publication or project they support.
- Year controls angular ordering inside each band, so nearby time periods remain visually understandable.
- Verified relationships use restrained lines with direction markers only when the underlying resource relation is directional.

Deterministic coordinates give stable screenshots, predictable keyboard order, easier regression testing, and a calmer academic character than a force-directed graph.

## 7. Five True-3D Symbols

The category symbols are constructed from Three.js geometry and materials, so they remain true meshes at any camera angle.

1. **Publication** — two offset paper slabs with a small bound spine.
2. **Project** — an open technical cube containing a central research core.
3. **Result** — three rising bars with a small measured point above the final bar.
4. **Code** — a shallow terminal block with inset chevrons and a baseline.
5. **Evidence** — a seal/medal disc with a short ribbon and verification inset.

Symbols share one dimensional system, edge treatment, light rig, and material family. Record status is communicated through labels and small state rings, not by inventing extra icon shapes.

### CC0 auxiliary icons

The auxiliary set comes from the official [3dicons V1 collection](https://3dicons.co/collection/b68cf8-v1), which identifies the collection as CC0 and supplies PNG, FBX, and Blender formats. Candidate assets are File Text, Lab, Computer, Chart, Tools, Link, Medal, and Trophy.

Only selected assets are copied locally. They are used as compact labels, poster/fallback imagery, and supporting interface cues; they do not replace the five custom meshes. Every copied file receives a source URL, license, retrieval date, original filename, and local path in `docs/ASSET_SOURCES.json`.

Microsoft Fluent Emoji, Icons8, IconScout, and unstable remote GLB catalogues are excluded from the initial build because their tone, per-item licensing, attribution, or runtime reliability is less suitable.

## 8. Visual System

### Design read

- Artifact: academic portfolio data visualization and navigation surface.
- Audience: AI/ML researchers, hiring teams, and industry collaborators.
- Visual language: institutional data-first with a crafted developer-tool finish.
- Mode: preserve plus architectural extension.
- Visual variance: 5/10.
- Motion intensity: 6/10.
- Information density: 7/10.
- Asset dependence: 8/10.
- Brand fidelity: 9/10.

### Design decisions

- Palette: retain `--bg`, `--surface`, `--text`, `--muted`, `--accent`, and `--accent-strong`. New 3D materials derive from these tokens and their light-theme equivalents.
- Material: translucent indigo instrument glass, ivory/clay symbol faces, and low-chroma metallic edges.
- Typography: retain Inter/Noto Sans TC and JetBrains Mono to match the existing site.
- Spacing: use the existing 8px-derived rhythm.
- Radius: reuse the current 7px control and 16px surface radii.
- Elevation: one restrained scene frame shadow and one selected-node glow; no stacked neon bloom.
- Background: the existing deep navy with a sparse measurement grid and subtle depth haze. Avoid generic stars, galaxies, digital rain, and purple-pink gradient orbs.

Dark and light themes use the same spatial hierarchy. The light theme receives opaque lines and darker label surfaces rather than simply inverting the canvas.

## 9. Interaction Design

### Pointer

- Drag rotates the camera.
- Wheel/pinch zoom works only while the pointer is over the full Atlas scene.
- Hover highlights one node and its verified relationships.
- Click selects a node and opens or updates the detail drawer.
- A separate `Open record` control follows the canonical link; selecting a node never navigates immediately.

### Keyboard

- Filters and search are normal HTML controls.
- A synchronized DOM record list follows the same filtered data.
- Arrow keys move between visible records when focus is in the Atlas record controller.
- Enter selects a record; the detail drawer receives a visible heading and action link.
- Escape clears the current selection before it closes any surrounding dialog.

### Motion

- Idle rotation completes in approximately 36 seconds.
- Any pointer, keyboard, drawer, or page-visibility interaction pauses it.
- Selected nodes use a restrained 2.4-second material pulse.
- Camera transitions use `cubic-bezier(.22, 1, .36, 1)` and finish within 600ms.
- `prefers-reduced-motion: reduce` disables idle rotation, pulses, animated line flow, and camera interpolation.
- The site-level motion preference remains authoritative.

No scroll-driven camera movement or page-scroll hijacking is used.

## 10. Controls and States

Controls include:

- Search.
- Type filters for All, Publications, Projects, Results, Code, and Evidence.
- Year filter using values present in canonical records.
- `Reset view`.
- `Pause motion` / `Resume motion`.
- Legend and help disclosure.
- Shareable query state using `type`, `year`, `q`, and optional selected `node`.

Required states are loading, ready, selected, empty filter result, WebGL unavailable, data load failure, reduced motion, and no JavaScript. Failure states always expose the accessible record list and canonical links.

## 11. Technical Architecture

### Runtime

- Vendor a pinned Three.js ES module and its MIT license locally.
- Use a focused `assets/js/research-atlas.js` module instead of a general 3D framework.
- Use one renderer, one scene, one camera, one light rig, instanced geometry where practical, and raycasting for selection.
- Render only while motion, camera interaction, resizing, or selection changes require a frame; stop the animation loop while idle and paused.
- Use `ResizeObserver` for scene dimensions and cap device pixel ratio to protect mobile GPUs.

The implementation does not use `3d-force-graph`: its force simulation and broad feature bundle are unnecessary for the deterministic, source-auditable layout.

### Build integration

- Extend the existing Python build to generate `atlas.html`, `atlas.json`, the static record list, metadata, and sitemap entry.
- Reuse canonical URL and escaping helpers.
- Extend the import map and asset revision hashing to include the Atlas modules.
- Extend the audit to validate node coverage, link endpoints, icon provenance, fallback markup, destination fragments, and stale generated data.

### Files expected

- `assets/js/research-atlas.js`
- `assets/js/atlas-state.mjs`
- `assets/css/atlas.css`
- `assets/data/atlas.json`
- `assets/vendor/three/three.module.min.js`
- `assets/vendor/three/LICENSE`
- `assets/img/atlas/` for selected CC0 auxiliary icons and the local poster fallback
- `atlas.html`
- Generator, unit-test, audit, and browser-acceptance updates under `scripts/`

The final implementation plan may split the renderer, data/state logic, and symbol factory if a file approaches the project's maintainability threshold.

## 12. Performance Budget

- No Three.js download during the default homepage figure experience.
- Homepage Atlas poster and controls add no more than 150KB transferred before activation.
- The activated homepage preview uses a reduced record set and simplified geometry.
- The dedicated Atlas target is under 900KB transferred for runtime, symbols, and interface assets before optional record thumbnails.
- Desktop target: approximately 50–60fps during direct manipulation.
- Mid-range mobile target: at least 30fps with lower pixel ratio and reduced labels.
- Hidden tabs and offscreen homepage previews stop rendering.
- Auxiliary images have 1x/2x WebP variants and explicit dimensions.

If the budget cannot be met, the first fallback is fewer simultaneous labels and lower pixel ratio, followed by the static poster plus accessible list. Canonical content is never removed to meet the budget.

## 13. Accessibility and Progressive Enhancement

- The canvas is an enhancement and is not the sole content source.
- The scene has a concise accessible description; detailed navigation lives in synchronized semantic HTML.
- Color never carries record type or status alone; symbols, text labels, and legend entries are present.
- Controls meet the existing 44px touch-target rule.
- Focus order stays in DOM order and never enters invisible WebGL objects.
- Detail updates use a polite status announcement without repeatedly reading the entire drawer.
- Static HTML exposes all primary records and verified links before JavaScript initializes.
- No JavaScript and WebGL-failure views remain complete and linkable.

## 14. Privacy, Licensing, and Evidence Integrity

- No raw application documents, private email headers, API keys, Drive links, or unredacted identifiers enter the served tree.
- The Atlas reuses the existing redacted evidence records and existing public links.
- External code/resource links come only from the curated resource registry.
- CC0 and MIT notices are stored with the local files even where attribution is optional.
- The interface distinguishes spatial grouping from verified semantic relationships.
- The Atlas never calculates publication impact, personal h-index, paper importance, or contribution magnitude from visual size.

## 15. Verification Strategy

### Unit and build tests

- Deterministic coordinates for identical input.
- Complete primary-record coverage: 18 publications, 12 projects, and 20 related materials.
- Verified result and code satellites are included without duplicate URLs.
- All relationship endpoints exist and all destinations are safe local or approved HTTPS links.
- Query state round-trips and Back/Forward restoration work.
- Generated Atlas data date matches the canonical portfolio update date.

### Accessibility and fallback tests

- Complete record access with JavaScript disabled.
- WebGL failure exposes the poster, explanation, and record list.
- Keyboard selection, filtering, drawer updates, Escape behavior, and focus restoration.
- Reduced motion produces no idle rotation or pulsing.

### Browser checks

- Desktop and 390px mobile layouts in dark and light themes.
- Homepage Figures mode remains the default and its chart controls still work.
- Atlas activation is lazy and does not introduce initial console errors or missing assets.
- Existing search, project dialogs, source viewers, assistant, pet, click effects, deep links, and publication pages remain functional.
- Performance measurements confirm the transfer and frame-rate budgets or document the exact fallback used.

## 16. Highest-Risk Areas and Fallbacks

The highest-risk change is adding a WebGL runtime to a content-heavy static site. The containment strategy is a separate module, interaction-triggered homepage loading, a dedicated route, a deterministic data generator, a strict asset budget, and a complete DOM fallback.

If the full 3D implementation underperforms on a device, the experience degrades in this order:

1. Lower pixel ratio and label density.
2. Pause idle animation and line effects.
3. Render a static Atlas poster with interactive DOM filters and details.
4. Preserve the complete grouped record list and canonical links.

Removing the Atlas module and its homepage switch restores the prior site without changing canonical research data or existing routes.

## 17. Delivery Sequence

After this specification is approved, a separate implementation plan will divide the work into data generation and tests, 3D symbol factory, dedicated page, homepage preview, accessibility/fallback, asset/provenance handling, audit integration, and final browser verification. Implementation remains local until the user reviews the result and explicitly requests repository publication.
