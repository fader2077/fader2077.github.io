"""Behavioral contracts for the approved local usability improvements."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

class UsabilityChecks(unittest.TestCase):
    def test_one_project_source_and_complete_case_studies(self):
        data = json.loads((ROOT/'assets/data/portfolio.json').read_text(encoding='utf-8'))
        self.assertEqual(len(data['projects']), 10)
        self.assertEqual(len(data['related_materials']), 17)
        builder = (ROOT/'scripts/build_site.py').read_text(encoding='utf-8')
        self.assertTrue('PROJECT_COPY_EN=' not in builder, 'Project copy must have one canonical source')
        for record in data['projects']:
            self.assertEqual(set(record['case_study']), {'problem','contribution','method','evidence','limitations'})
            self.assertTrue(all(record['case_study'].values()))
        page = (ROOT/'projects.html').read_text(encoding='utf-8')
        self.assertEqual(page.count('class="project-case-study"'), 10)

    def test_thumbnails_keep_original_viewer_targets(self):
        variants = json.loads((ROOT/'assets/data/image-variants.json').read_text(encoding='utf-8'))
        for value in variants.values():
            self.assertEqual(len({v['width'] for v in value['variants']}), len(value['variants']), 'srcset widths must be unique')
        for record in json.loads((ROOT/'assets/data/portfolio.json').read_text(encoding='utf-8'))['related_materials']:
            if 'image' not in record:
                continue
            image = record['image']
            original = ROOT/'assets/img'/image
            preview = ROOT/'assets/img'/variants[image]['variants'][-1]['path']
            self.assertTrue(original.is_file())
            self.assertTrue(preview.is_file())
            self.assertLess(preview.stat().st_size, original.stat().st_size)
        html = (ROOT/'evidence.html').read_text(encoding='utf-8')
        self.assertTrue('srcset=' in html, 'Gallery should use responsive previews')
        self.assertIn('href="assets/img/evidence/nycu-honor-certificate.png"', html)
        self.assertIn('assets/img/thumbs/', html)

    def test_citations_use_verified_metadata(self):
        citations = json.loads((ROOT/'assets/data/citations.json').read_text(encoding='utf-8'))
        self.assertEqual(set(citations), {'pub-1','pub-3','pub-4','pub-6','pub-9','pub-10'})
        z = citations['pub-1']
        self.assertIn('10.1109/JSTARS.2026.3669661', z['bibtex'])
        self.assertIn('Cho, H.-H. and Li, S.-H. and Li, J.-X. and Wu, H.-T.', z['bibtex'])
        self.assertIn('year = {2026}', z['bibtex'])
        self.assertNotIn('h-index', z['bibtex'])
        self.assertNotIn('Impact Factor', z['bibtex'])
        for record in citations.values():
            self.assertTrue((ROOT/record['download']).is_file())
        page = (ROOT/'publications.html').read_text(encoding='utf-8')
        self.assertIn('id="year-2026"', page)
        self.assertIn('data-year-jump="2025"', page)
        self.assertEqual(page.count('data-copy-citation='), 24)

if __name__ == '__main__':
    unittest.main(verbosity=2)
