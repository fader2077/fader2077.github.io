// EN / 中 toggle: swaps exact-match text nodes and attributes using assets/data/i18n-zh.json.
(() => {
  const KEY = 'jx-lang';
  const ATTRS = ['placeholder', 'aria-label', 'title'];
  const PATTERNS = [
    [/^(\d+) projects?$/, '$1 個專案'],
    [/^(\d+) records?$/, '$1 筆紀錄'],
    [/^(\d+) items?$/, '$1 項'],
    [/^(\d+) nodes?$/, '$1 個節點'],
    [/^(\d+) visible records$/, '顯示 $1 筆紀錄'],
    [/^(\d+) RECORDS$/, '$1 筆紀錄'],
  ];
  const originalText = new WeakMap();
  let dict = null;
  let zh = false;
  let observer = null;
  const button = document.querySelector('[data-lang-toggle]');

  const translate = (text) => {
    const key = text.trim();
    if (!key) return null;
    let out = dict[key];
    if (out === undefined) {
      for (const [re, rep] of PATTERNS) if (re.test(key)) { out = key.replace(re, rep); break; }
    }
    return out === undefined ? null : text.replace(key, out);
  };

  const apply = (root) => {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: (n) => (n.parentElement?.closest('script,style,code,pre') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT),
    });
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      const prev = originalText.get(n);
      const base = prev && prev.out === n.nodeValue ? prev.base : n.nodeValue;
      const out = translate(base);
      if (out !== null && n.nodeValue !== out) { originalText.set(n, { base, out }); n.nodeValue = out; }
    }
    const els = root.querySelectorAll ? root.querySelectorAll(ATTRS.map((a) => `[${a}]`).join(',')) : [];
    for (const el of [root, ...els]) {
      if (!el.getAttribute) continue;
      for (const a of ATTRS) {
        if (!el.hasAttribute(a)) continue;
        const store = 'data-en-' + a;
        const stored = el.getAttribute(store);
        const cur = el.getAttribute(a);
        const base = stored !== null && translate(stored) === cur ? stored : cur;
        const out = translate(base);
        if (out !== null && out !== cur) { el.setAttribute(store, base); el.setAttribute(a, out); }
      }
    }
  };

  const restore = () => {
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      const prev = originalText.get(n); if (prev) { if (prev.out === n.nodeValue) n.nodeValue = prev.base; originalText.delete(n); }
    }
    for (const a of ATTRS) {
      for (const el of document.querySelectorAll(`[data-en-${a}]`)) {
        const stored = el.getAttribute('data-en-' + a);
        if (dict && translate(stored) === el.getAttribute(a)) el.setAttribute(a, stored);
        el.removeAttribute('data-en-' + a);
      }
    }
  };

  const setButton = () => {
    if (!button) return;
    const label = zh ? 'Switch to English' : '切換為中文';
    button.setAttribute('aria-label', label);
    button.setAttribute('title', label);
    button.setAttribute('data-en-aria-label', label);
    button.setAttribute('data-en-title', label);
    button.textContent = zh ? '中 / EN' : 'EN / 中';
  };

  const setLang = async (next, persist = true) => {
    if (next && !dict) {
      try { dict = await fetch('assets/data/i18n-zh.json').then((r) => r.json()); } catch { return; }
    }
    zh = next;
    if (persist) { try { localStorage.setItem(KEY, zh ? 'zh' : 'en'); } catch {} }
    document.documentElement.lang = zh ? 'zh-Hant' : 'en';
    observer?.disconnect();
    if (zh) {
      apply(document.body);
      const t = translate(document.title);
      if (t !== null) { document.documentElement.dataset.enTitle ??= document.title; document.title = t; }
      observer = new MutationObserver((records) => {
        observer.disconnect();
        for (const r of records) {
          if (r.type !== 'childList') apply(r.type === 'attributes' ? r.target : (r.target.parentElement || document.body));
          for (const node of r.addedNodes) apply(node.nodeType === 3 ? node.parentElement : node);
        }
        observer.observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTRS });
      });
      observer.observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTRS });
    } else {
      restore();
      if (document.documentElement.dataset.enTitle) document.title = document.documentElement.dataset.enTitle;
    }
    setButton();
  };

  button?.addEventListener('click', () => setLang(!zh));
  let saved = null;
  try { saved = localStorage.getItem(KEY); } catch {}
  setButton();
  if (saved === 'zh') setLang(true, false);
})();
