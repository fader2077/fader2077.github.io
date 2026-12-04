# Click effects

The shared page script creates a brief six-particle burst of stars, hearts, or a small expression at a mouse click or touch tap. The existing Indigo accent is reused in both themes. Each burst expires after one second; at most eight bursts can coexist. No external package, image request, or continuous animation loop is required.

Display settings → Click effects is enabled by default and saved locally as jx-click-effects. Reduce motion and the operating system motion preference suppress bursts immediately. Form fields, editable text, text selections, and keyboard activation do not create effects. Decorative layers are hidden from assistive technology and do not intercept pointer input. Dialog effects live inside the modal top layer.

Implementation: assets/js/click-effects.js, shared main.js initialization, style.css, and scripts/build_site.py settings markup.

Verified 2026-10-15 in headless Chrome with actual mouse and touch input: visible particles, automatic cleanup, rapid-click cap, native settings operation, preference persistence, both motion settings, dialog visibility, 390px viewport without horizontal overflow, and no JavaScript exceptions. The eight existing content checks and JavaScript syntax checks pass.
