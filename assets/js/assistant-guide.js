import { findResearchAnswer, publicationAnswer, projectAnswer } from './assistant-knowledge.mjs';
export function initResearchGuide() {
  const panel = document.getElementById('assistant-panel');
  if (!panel) return;
  const reply = panel.querySelector('[data-guide-text]');
  const title = panel.querySelector('[data-guide-title]');
  const link = panel.querySelector('[data-guide-link]');
  const source = panel.querySelector('[data-guide-source]');
  const form = panel.querySelector('[data-guide-form]');
  const input = panel.querySelector('[data-guide-input]');
  const state = panel.querySelector('[data-guide-state]');
  const voiceButton = panel.querySelector('[data-guide-voice]');
  const stopButton = panel.querySelector('[data-guide-stop]');
  const tipsButton = panel.querySelector('[data-guide-tips]');
  const bubble = document.createElement('aside');
  bubble.id = 'companion-speech';
  bubble.className = 'companion-speech';
  bubble.hidden = true;
  bubble.setAttribute('aria-label', 'Companion message');
  bubble.innerHTML = '<button class="companion-speech-close" type="button" aria-label="Dismiss companion message">×</button><span class="companion-speech-label">RESEARCH FIELD NOTE</span><p></p><a></a>';
  document.body.appendChild(bubble);
  let active = null;
  let voice = false;
  let speechRequest = 0;
  let tips = true;
  let dataPromise;
  let lastAnswer;
  let bubbleTimer;
  let paperIndex = 0;
  let projectIndex = 0;
  let request = 0;
  let lifecycle = 0;
  const canSpeak = 'speechSynthesis' in window && 'SpeechSynthesisUtterance' in window;
  const send = detail => window.dispatchEvent(new CustomEvent('portfolio-companion-action', { detail }));
  const getData = () => {
    if (!dataPromise) dataPromise = fetch(new URL('../data/portfolio.json', import.meta.url)).then(response => {
      if (!response.ok) throw new Error('Research records could not load');
      return response.json();
    }).catch(error => { dataPromise = undefined; throw error; });
    return dataPromise;
  };
  function stopVoice() {
    speechRequest += 1;
    if (canSpeak) window.speechSynthesis.cancel();
    stopButton.disabled = true;
    send({ speaking: false });
  }
  function speak(answer) {
    if (!canSpeak || !voice) return;
    stopVoice();
    state.dataset.voiceError = '';
    const currentSpeech = speechRequest;
    const utterance = new SpeechSynthesisUtterance(answer.title + '. ' + answer.text);
    utterance.lang = 'en-US';
    utterance.rate = 0.96;
    const voices = speechSynthesis.getVoices();
    const english = voices.find(v => v.localService && /^en[-_]US/i.test(v.lang)) || voices.find(v => v.localService && /^en/i.test(v.lang)) || voices.find(v => /^en[-_]US/i.test(v.lang)) || voices.find(v => /^en/i.test(v.lang));
    if (english) utterance.voice = english;
    utterance.onstart = () => { if (currentSpeech !== speechRequest) return; stopButton.disabled = false; send({ speaking: true }); };
    utterance.onend = () => { if (currentSpeech !== speechRequest) return; stopButton.disabled = true; send({ speaking: false }); };
    utterance.onerror = event => {
      if (currentSpeech !== speechRequest) return;
      state.dataset.voiceError = event.error;
      stopButton.disabled = true; send({ speaking: false });
      if (!['canceled', 'interrupted'].includes(event.error)) state.textContent = 'Voice playback is unavailable here. The written answer is shown above.';
    };
    try { speechSynthesis.speak(utterance); }
    catch { state.textContent = 'This browser could not play speech. The written answer remains available.'; }
  }
  function positionBubble() {
    if (!active || !panel.hidden || document.getElementById('companion-dock')?.dataset.collapsed === 'true') { bubble.hidden = true; return; }
    bubble.style.width = Math.min(285, innerWidth - 24) + 'px';
    bubble.style.left = 'auto'; bubble.style.right = '16px'; bubble.style.bottom = '82px';
  }
  function present(answer, withVoice = true) {
    lastAnswer = answer;
    title.textContent = answer.title;
    reply.textContent = answer.text;
    source.textContent = answer.source ? 'Source: ' + answer.source : '';
    link.href = answer.href;
    link.textContent = answer.kind === 'publication' ? 'Open the research note ↗' : answer.kind === 'project' ? 'Open project details ↗' : 'Explore this topic ↗';
    link.hidden = !answer.href;
    if (active) {
      bubble.querySelector('p').textContent = answer.title;
      const anchor = bubble.querySelector('a');
      anchor.href = answer.href;
      anchor.textContent = 'Read note ↗';
      anchor.hidden = !answer.href;
      bubble.hidden = false;
      positionBubble();
      clearTimeout(bubbleTimer);
      bubbleTimer = setTimeout(() => { bubble.hidden = true; }, 16000);
    }
    state.textContent = '';
    if (withVoice) speak(answer);
  }
  async function ask(question, mode = '') {
    const current = ++request;
    const generation = lifecycle;
    state.textContent = 'Looking up the research record…';
    send({ action: 'think', passive: true });
    try {
      const data = await getData();
      if (current !== request || generation !== lifecycle) return;
      const answer = mode === 'paper' ? publicationAnswer(data.publications[paperIndex++ % data.publications.length])
        : mode === 'project' ? projectAnswer(data.projects[projectIndex++ % data.projects.length])
        : findResearchAnswer(data, question);
      present(answer);
    } catch (error) { if (current === request && generation === lifecycle) state.textContent = 'The research notes could not load. Use the site links below to continue.'; }
  }
  form.addEventListener('submit', event => { event.preventDefault(); const question = input.value.trim(); if (question) void ask(question); });
  for (const button of panel.querySelectorAll('[data-guide-prompt]')) button.addEventListener('click', () => {
    const mode = button.dataset.guidePrompt;
    void ask(mode === 'hello' ? 'hello' : '', mode === 'hello' ? '' : mode);
  });
  for (const button of panel.querySelectorAll('[data-companion-action]')) button.addEventListener('click', () => {
    send({ action: button.dataset.companionAction });
    state.textContent = 'Requested ' + button.textContent.toLowerCase() + '.';
  });
  voiceButton.disabled = !canSpeak;
  voiceButton.addEventListener('click', () => {
    voice = !voice;
    voiceButton.setAttribute('aria-pressed', String(voice));
    voiceButton.textContent = voice ? 'Voice: on' : 'Voice: off';
    if (!voice) stopVoice();
    else if (lastAnswer) speak(lastAnswer);
  });
  stopButton.addEventListener('click', stopVoice);
  tipsButton.addEventListener('click', () => {
    tips = !tips;
    tipsButton.setAttribute('aria-pressed', String(tips));
    tipsButton.textContent = tips ? 'Auto tips: on' : 'Auto tips: off';
  });
  bubble.querySelector('button').addEventListener('click', () => { bubble.hidden = true; clearTimeout(bubbleTimer); stopVoice(); });
  window.addEventListener('companion-status', async event => {
    const generation = ++lifecycle;
    request += 1;
    active = event.detail?.kind || null;
    if (!active) { clearTimeout(bubbleTimer); bubble.hidden = true; stopVoice(); return; }
    try { const data = await getData(); if (active && generation === lifecycle) present(findResearchAnswer(data, 'hello'), false); } catch {}
  });
  window.addEventListener('companion-interaction', async () => {
    const generation = lifecycle;
    const kind = active;
    if (!kind) return;
    try {
      const data = await getData();
      if (generation === lifecycle && active === kind) present(publicationAnswer(data.publications[paperIndex++ % data.publications.length]));
    } catch {}
  });
  window.addEventListener('resize', positionBubble, { passive: true });
  window.addEventListener('scroll', () => { bubble.hidden = true; clearTimeout(bubbleTimer); }, { passive: true });
  window.addEventListener('research-guide-panel', event => {
    bubble.hidden = true;
    if (!event.detail.open) { lifecycle += 1; request += 1; stopVoice(); }
  });
  window.addEventListener('companion-dock-change', event => { if (event.detail.collapsed) bubble.hidden = true; });
  document.addEventListener('visibilitychange', () => { if (document.hidden) stopVoice(); });
  window.addEventListener('pagehide', stopVoice);
  const ambientTimer = setInterval(async () => {
    if (!tips || !active || document.hidden || !panel.hidden || (canSpeak && speechSynthesis.speaking)) return;
    try { const data = await getData(); if (active) present(publicationAnswer(data.publications[paperIndex++ % data.publications.length]), false); } catch {}
  }, 45000);
  window.addEventListener('pagehide', () => { clearInterval(ambientTimer); clearTimeout(bubbleTimer); }, { once: true });
}
