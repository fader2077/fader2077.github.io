export function initCitations() {
  const controls = document.querySelectorAll('[data-copy-citation]');
  if (!controls.length) return;
  let records;
  const getRecords = () => records ||= fetch(new URL('../data/citations.json', import.meta.url)).then(r => {
    if (!r.ok) throw new Error('Citation records unavailable');
    return r.json();
  }).catch(error => { records = undefined; throw error; });
  const fallback = document.createElement('dialog');
  fallback.className = 'project-dialog citation-dialog';
  fallback.setAttribute('aria-labelledby', 'manual-citation-title');
  fallback.innerHTML = '<div class="dialog-top"><h2 id="manual-citation-title">Copy citation</h2><button class="dialog-close" type="button" aria-label="Close citation">×</button></div><p>Copy the selected text with Ctrl+C, ⌘C, or your device’s copy menu.</p><label for="manual-citation-text">Citation text</label><textarea id="manual-citation-text" readonly spellcheck="false"></textarea>';
  document.body.append(fallback);
  let returnFocus;
  let previousOverflow;
  fallback.querySelector('button').addEventListener('click', () => fallback.close());
  fallback.addEventListener('close', () => { document.body.style.overflow = previousOverflow; returnFocus?.focus(); });
  for (const button of controls) button.addEventListener('click', async () => {
    const status = button.closest('.citation-tools').querySelector('[data-citation-status]');
    button.disabled = true;
    status.textContent = '';
    try {
      const data = await getRecords();
      const citation = data[button.dataset.copyCitation];
      const text = citation?.[button.dataset.citationFormat];
      if (!text) throw new Error('Verified citation not found');
      try {
        if (!navigator.clipboard?.writeText) throw new Error('Clipboard unavailable');
        await navigator.clipboard.writeText(text);
        status.textContent = 'Copied.';
      } catch {
        returnFocus = button;
        const input = fallback.querySelector('textarea');
        input.value = text;
        previousOverflow = document.body.style.overflow;
        document.body.style.overflow = 'hidden';
        fallback.showModal();
        input.focus(); input.select(); input.scrollTop = 0; input.scrollLeft = 0;
        status.textContent = 'Select and copy the text in the dialog.';
      }
    } catch { status.textContent = 'Citation could not load. Try the .bib download.'; }
    finally { button.disabled = false; }
  });
}
