import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { findResearchAnswer, publicationAnswer } from '../assets/js/assistant-knowledge.mjs';
const data = JSON.parse(await readFile(new URL('../assets/data/portfolio.json', import.meta.url), 'utf8'));
for (const [question, expected] of [['Tell me about ZELPHA','ZELPHA'],['Animal RAG project','Animal Medicine'],['水耕專案','Hydroponics'],['traffic paper','MHTR-DGWN'],['watermark','Watermark'],['EEG','EEG'],['education','Education']]) {
  assert.ok(findResearchAnswer(data, question).title.includes(expected), question);
}
const reviewed = findResearchAnswer(data, 'traffic paper');
assert.equal(reviewed.status, 'review');
assert.ok(reviewed.text.includes('manuscript results'));
assert.ok(findResearchAnswer(data, 'education').text.includes('Institute of Intelligent Systems'));
assert.equal(findResearchAnswer(data, 'unlisted quantum gardening').kind, 'fallback');
assert.equal(publicationAnswer(data.publications[0]).external, 'https://doi.org/' + data.publications[0].doi);
console.log('Assistant knowledge: topic matching, source links, review status, education, and fallback passed.');
