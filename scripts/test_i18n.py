import json, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class I18nChecks(unittest.TestCase):
    def test_toggle_and_dictionary_cover_main_pages(self):
        zh = json.loads((ROOT / 'assets/data/i18n-zh.json').read_text(encoding='utf-8'))
        for page in ('index.html', 'cv.html', 'projects.html', 'publications.html'):
            text = (ROOT / page).read_text(encoding='utf-8')
            self.assertIn('data-lang-toggle', text, page)
            self.assertIn('assets/js/i18n.js', text, page)
        cv = (ROOT / 'cv.html').read_text(encoding='utf-8')
        for key in ('Technical Skills', 'LLM &amp; Agentic AI', 'NYCU × Telecom Technology Center (TTC)'):
            self.assertIn(key, cv)
            self.assertIn(key.replace('&amp;', '&'), zh)


if __name__ == '__main__':
    unittest.main()
