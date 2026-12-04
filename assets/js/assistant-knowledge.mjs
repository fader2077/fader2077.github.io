// Answers are excerpts from the site's curated research records, not generated claims.
const stopWords = new Set('a an the tell me about what is are of for to in and explain please my your research paper papers project projects publication publications'.split(' '));
const aliases = [
  [/水耕|hydroponic/gi, 'hydroponic'], [/營養|nutrition/gi, 'nutrition'], [/回收|recycling/gi, 'recycling'],
  [/交通|traffic/gi, 'traffic mhtr dgwn'], [/眼疾|ocular/gi, 'ocular'], [/浮水印|watermark/gi, 'watermark'],
  [/知識圖譜|graph[ -]?rag/gi, 'graphrag knowledge graph'], [/動物|獸醫|animal/gi, 'animal medicine goat'],
  [/遙測|zelpha/gi, 'zelpha'], [/微電網|microgrid/gi, 'microgrid'], [/學歷|指導教授|advisor/gi, 'education advisor'],
  [/獎項|獎狀/gi, 'awards'], [/論文|發表/gi, 'publication paper'], [/專案|作品/gi, 'project'],
];
const normalize = value => String(value || '').toLowerCase().normalize('NFKC');
export function publicationAnswer(p) {
  return { kind: 'publication', title: p.title, text: [p.overview, p.approach, p.takeaway].filter(Boolean).join(' '),
    href: 'publications.html#publication-' + p.id, status: p.status, source: p.source_note,
    external: p.url || (p.doi ? 'https://doi.org/' + p.doi : '') };
}
export function projectAnswer(p) {
  return { kind: 'project', title: p.title, text: [p.subtitle, ...(p.bullets || [])].filter(Boolean).join(' '),
    href: 'projects.html#dialog-' + p.id, source: 'Curated project description and the linked project evidence.' };
}
export function findResearchAnswer(data, question) {
  let q = normalize(question).slice(0, 180);
  for (const [pattern, replacement] of aliases) q = q.replace(pattern, ' ' + replacement + ' ');
  if (/^(hello|hi|hey|meet|about|介紹|你好|介紹自己)[!.? ]*$/.test(q)) return {
    kind: 'profile', title: 'Meet ' + (data.profile?.name || 'Jie-Xin Li'), href: 'index.html#home', source: 'Profile and education records.',
    text: data.profile?.hero_intro || 'Jie-Xin Li is a graduate researcher at the Institute of Intelligent Systems, National Yang Ming Chiao Tung University.' };
  if (/education|advisor|university|graduate|學校|研究所/.test(q)) return {
    kind: 'profile', title: 'Education and advisors', href: 'cv.html', source: 'Education entries in the curated CV.',
    text: data.education.map(e => e.display ? [e.display.institution, e.display.degree + ', ' + e.display.institute, e.display.advisor_label + ': ' + e.display.advisor].join('. ') + '.' : e.title + '. ' + e.subtitle + '.').join(' ') };
  if (/award|certificate|證明|相關資料/.test(q)) return {
    kind: 'materials', title: 'Awards and related materials', href: 'evidence.html', source: 'Award records and redacted evidence gallery.',
    text: data.awards.slice(0, 3).map(a => a.title + ' (' + a.date + ').').join(' ') + ' The Related Materials gallery has enlarged, inspectable records.' };
  const tokens = [...new Set(q.split(/[^a-z0-9一-鿿]+/).filter(t => t.length > 1 && !stopWords.has(t)))];
  const candidates = [
    ...data.publications.map(p => ({ record: p, kind: 'publication', title: p.title, body: [p.topics,p.overview,p.approach].join(' ') })),
    ...data.projects.map(p => ({ record: p, kind: 'project', title: p.title, body: [p.subtitle,...(p.bullets || [])].join(' ') })),
  ];
  const preferProject = /project/.test(q);
  const ranked = candidates.map(c => {
    const title = normalize(c.title); const body = normalize(c.body);
    const matches = tokens.filter(t => title.includes(t) || body.includes(t));
    const score = matches.reduce((n,t) => n + (title.includes(t) ? 5 : 1), 0)
      + (matches.length && c.kind === (preferProject ? 'project' : 'publication') ? 0.5 : 0);
    return { ...c, score };
  }).sort((a,b) => b.score - a.score);
  if (ranked[0]?.score > 0.5) return ranked[0].kind === 'publication' ? publicationAnswer(ranked[0].record) : projectAnswer(ranked[0].record);
  if (/publication|paper/.test(q)) return { kind: 'index', title: 'Publications and manuscripts', href: 'publications.html', source: 'Current publication records.',
    text: 'There are ' + data.publications.length + ' research records. Published work, accepted articles, conference contributions, and manuscripts under review have separate status labels. Ask about ZELPHA, ocular disease, hydroponics, or traffic forecasting to see a specific research note.' };
  if (preferProject) return { kind: 'index', title: 'Research and engineering projects', href: 'projects.html', source: 'Current illustrated project catalog.',
    text: 'Explore ' + data.projects.length + ' projects, including verifier-guided GraphRAG, Animal Medicine RAG, Scientific Storytelling & AIMOOC, hydroponics, microgrid analysis, and edge recycling. Ask for a project by name to see its implementation and evidence.' };
  return { kind: 'fallback', title: 'Explore a documented topic', href: 'projects.html', source: '',
    text: 'I could not match that question to a documented topic. Try ZELPHA, Animal RAG, MHTR-DGWN, hydroponics, nutrition, education, or awards. My answers come from the research records on this site.' };
}
