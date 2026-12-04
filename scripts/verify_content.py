"""Content and local-asset checks for the static portfolio."""
from pathlib import Path
from html.parser import HTMLParser
import json
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []
        self.ids = []
        self.imgs = []
    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag in ('img', 'script', 'link', 'a'):
            ref = attrs.get('src') or attrs.get('href')
            if ref:
                self.refs.append(ref)
        if tag == 'img':
            self.imgs.append(attrs)

class ContentChecks(unittest.TestCase):
    def test_publication_statuses_are_separated(self):
        path = ROOT / 'assets/data/portfolio.json'
        self.assertTrue(path.exists(), 'A canonical portfolio content source is required')
        records = json.loads(path.read_text(encoding='utf-8'))['publications']
        self.assertEqual(len(records), 18)
        self.assertEqual(sum(p['status'] == 'published' for p in records), 6)
        self.assertEqual(sum(p['status'] == 'accepted' for p in records), 1)
        self.assertEqual(sum(p['status'] == 'conference' for p in records), 8)
        self.assertEqual(sum(p['status'] == 'review' for p in records), 3)
        jic = next(p for p in records if 'Information and Computing' in p['venue'])
        self.assertEqual(jic['doi'], '10.30211/JIC.202503.007')
        self.assertTrue(jic['url'].startswith('https://www.itip-submit.com/'))
        zelpha = next(p for p in records if 'ZELPHA' in p['title'])
        self.assertEqual(zelpha['year'], 2026)

    def test_publication_notes_open_from_titles(self):
        records = json.loads((ROOT / 'assets/data/portfolio.json').read_text(encoding='utf-8'))['publications']
        page = (ROOT / 'publications.html').read_text(encoding='utf-8')
        self.assertEqual(page.count('class="publication-title-button"'), len(records))
        self.assertEqual(page.count('class="project-dialog publication-dialog"'), len(records))
        for record in records:
            with self.subTest(publication=record['id']):
                for key in ('overview', 'approach', 'takeaway', 'source_note'):
                    self.assertGreater(len(record[key]), 25 if key == "source_note" else 40, key)
                self.assertIn(f'data-open="publication-{record["id"]}"', page)
                self.assertIn(f'id="publication-{record["id"]}"', page)
                if record.get('image'):
                    self.assertTrue((ROOT / 'assets/img' / record['image']).is_file())
        self.assertIn('manuscript results, not peer-reviewed publication claims', page)

    def test_research_guide_and_sprite_pet_without_live2d(self):
        for name in ('index', 'projects', 'publications', 'evidence', 'cv', '404'):
            page = (ROOT / (name + '.html')).read_text(encoding='utf-8')
            self.assertIn('data-guide-form', page)
            self.assertIn('data-guide-voice', page)
            self.assertIn('data-companion-action="think"', page)
            self.assertIn('Enable Pixel Weaver Q', page)
            self.assertNotRegex(page.lower(), r'live2d|hiyori|haru|cubism|data-companion-choice')
        for entry in ('assistant-hiyori.html', 'assistant.html', 'models/hiyori', 'models/haru',
                      'js/live2d-hiyori.js', 'js/live2d-config.js', 'js/assistant-widget.js',
                      'js/assistant-hiyori.js', 'js/vendor/live2dcubismcore.min.js'):
            self.assertFalse((ROOT / 'assets' / entry).exists(), entry)
        self.assertTrue((ROOT / 'assets/img/pixel-weaver/spritesheet.webp').is_file())

    def test_routes_and_assets(self):
        for filename in ('index.html', 'projects.html', 'publications.html', 'evidence.html', 'cv.html', '404.html'):
            with self.subTest(page=filename):
                text = (ROOT / filename).read_text(encoding='utf-8')
                parser = Page()
                parser.feed(text)
                self.assertIn('<html lang="en">', text)
                self.assertEqual(len(parser.ids), len(set(parser.ids)), 'Duplicate page IDs')
                for image in parser.imgs:
                    self.assertIn('alt', image, 'Every image needs an alt attribute; decorative images may use alt=""')
                for ref in parser.refs:
                    if ref.startswith(('http:', 'https:', 'mailto:', 'tel:', 'data:')):
                        continue
                    local, _, anchor = ref.partition('#')
                    self.assertNotEqual(ref, '#', 'Placeholder links are not usable')
                    if local:
                        self.assertTrue((ROOT / local.split('?')[0]).is_file(), ref)
                    elif anchor:
                        self.assertIn(anchor, parser.ids, ref)
                for unwanted in ('Selected Courses:', 'application packet', 'application DOCX', 'college admissions'):
                    self.assertNotIn(unwanted.casefold(), text.casefold())

    def test_requested_content_and_chart_controls(self):
        home = (ROOT / 'index.html').read_text(encoding='utf-8')
        materials = (ROOT / 'evidence.html').read_text(encoding='utf-8')
        self.assertIn('data-interval="6000"', home)
        self.assertIn('data-chart-toggle', home)
        self.assertIn('Prof. Ren-Hung Hwang', home)
        self.assertIn('Prof. Hsin-Te Wu', home)
        self.assertIn('Related Materials', materials)
        self.assertNotIn('LLM Provenance', home + materials)

    def test_related_materials_use_viewer_before_download(self):
        materials = (ROOT / 'evidence.html').read_text(encoding='utf-8')
        cards = re.findall(r'<a class="evidence-card"[^>]+>', materials)
        self.assertEqual(len(cards), 16)
        self.assertTrue(all('data-evidence-open' in card for card in cards))
        self.assertTrue(all(' download' not in card for card in cards))
        self.assertIn('data-evidence-dialog', materials)
        self.assertIn('data-evidence-zoom', materials)
        self.assertIn('data-evidence-download download', materials)

    def test_star_rail_live2d_references_are_removed(self):
        banned = (
            'hsr.hoyoverse.com', 'bilibili.com/video/BV1Fr421h7Rr',
            'booth.pm/ja/items/5546825', 'booth.pm/ja/items/5175544',
            'live2d-sample-model-terms_en.html', 'data-sparkle-showcase',
            'Honkai: Star Rail Live2D references', 'player.bilibili.com',
        )
        for filename in ('index.html', 'projects.html', 'publications.html', 'evidence.html', 'cv.html', '404.html'):
            text = (ROOT / filename).read_text(encoding='utf-8')
            for source in banned:
                with self.subTest(page=filename, source=source):
                    self.assertNotIn(source.casefold(), text.casefold())
        self.assertIn('id="assistant-toggle"', (ROOT / 'index.html').read_text(encoding='utf-8'))

    def test_profile_portrait_openreview_and_icons(self):
        home = (ROOT / 'index.html').read_text(encoding='utf-8')
        openreview = 'https://openreview.net/profile?id=%7EJie-Xin_Li1'
        self.assertIn('class="profile-portrait"', home)
        self.assertIn('assets/img/jie-xin-portrait.webp', home)
        self.assertIn('alt="Portrait of Jie-Xin Li."', home)
        self.assertIn(openreview, home)
        self.assertIn('assets/img/evidence/assistant-avatar-v5-hatless.webp', home)
        self.assertGreaterEqual(home.count('class="ui-icon'), 3)
        self.assertGreaterEqual(home.count('class="project-icon'), 8)
        self.assertIn('Institute of Intelligent Systems', home + (ROOT / 'cv.html').read_text(encoding='utf-8'))
        self.assertNotIn('Institute of Intelligent Systems and Applications', home + (ROOT / 'cv.html').read_text(encoding='utf-8'))
        self.assertTrue((ROOT / 'assets/img/evidence/assistant-avatar-v5-hatless.webp').is_file())
        self.assertIn('border-radius:50%', (ROOT / 'assets/css/style.css').read_text(encoding='utf-8'))
        self.assertNotIn('data-sparkle-showcase', (ROOT / 'assets/js/main.js').read_text(encoding='utf-8'))
        self.assertNotIn('assistant-references', (ROOT / 'assets/css/style.css').read_text(encoding='utf-8'))
        for filename in ('index.html', 'projects.html', 'publications.html', 'evidence.html', 'cv.html', '404.html'):
            self.assertIn(openreview, (ROOT / filename).read_text(encoding='utf-8'))


    def test_chronological_lists(self):
        def latest(value):
            if re.search(r'present|ongoing|current', str(value), re.I):
                return 9999
            return max(map(int, re.findall(r'\b(?:19|20)\d{2}\b', str(value))), default=0)
        for name in ('index', 'publications', 'cv'):
            page = (ROOT / (name + '.html')).read_text(encoding='utf-8')
            years = [int(x) for x in re.findall(r'<article class="publication"[^>]*data-year="(\d+)"', page)]
            self.assertTrue(years, name)
            self.assertEqual(years, sorted(years, reverse=True), name)
        for name in ('index', 'projects'):
            page = (ROOT / (name + '.html')).read_text(encoding='utf-8')
            years = [latest(x) for x in re.findall(r'<article class="project-card"[^>]*data-year="([^"]+)"', page)]
            self.assertTrue(years, name)
            self.assertEqual(years, sorted(years, reverse=True), name)
        page = (ROOT / 'projects.html').read_text(encoding='utf-8')
        archive = re.findall(r'<details data-project-year="([^"]+)"', page)
        self.assertEqual(len(archive), 17)
        self.assertEqual(list(map(latest, archive)), sorted(map(latest, archive), reverse=True))

    def test_journal_metrics_have_sources_and_scope(self):
        metrics = json.loads((ROOT / 'assets/data/journal-metrics.json').read_text(encoding='utf-8'))
        self.assertEqual(len(metrics['journals']), 5)
        self.assertIsNone(metrics['author_h_index'])
        records = json.loads((ROOT / 'assets/data/portfolio.json').read_text(encoding='utf-8'))['publications']
        for record in records:
            if record.get('journal_key'):
                journal = metrics['journals'][record['journal_key']]
                self.assertEqual(record['type'], 'journal')
                self.assertIn(record['id'], journal['publication_ids'])
                self.assertTrue(journal['issns'])
                self.assertTrue(journal['impact_factor']['source_url'].startswith('https://'))
                self.assertTrue(journal['impact_factor']['label'])
                self.assertEqual(journal['h_index']['provider'], 'OpenAlex')
                self.assertGreater(journal['h_index']['value'], 0)
                self.assertEqual(journal['h_index']['as_of'], metrics['checked_on'])
        page = (ROOT / 'publications.html').read_text(encoding='utf-8')
        self.assertIn('Journal h-index', page)
        self.assertIn('2026 JCR release', page)
        self.assertIn('Publisher figure', page)
        self.assertIn('Submission venue metrics', page)
        self.assertNotIn('Personal h-index', page)
        self.assertEqual(page.count('data-metric-kind="journal-impact-factor"'), 10)

if __name__ == '__main__':
    unittest.main(verbosity=2)
