"""Validate source attribution, conservative resource links and result preservation."""
import hashlib
import json
from datetime import date
from pathlib import Path
import unittest
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT / 'assets/data' / name).read_text(encoding='utf-8'))


class PaperDetailsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.portfolio = read('portfolio.json')
        cls.details = read('paper-details.json')
        cls.resources = read('resource-links.json')
        cls.pubs = {p['id']: p for p in cls.portfolio['publications']}
        cls.projects = {p['id']: p for p in cls.portfolio['projects']}
        cls.materials = {p['id']: p for p in cls.portfolio['related_materials']}

    def test_complete_record_coverage(self):
        self.assertLessEqual(date.fromisoformat(self.details['updated']),date.fromisoformat(self.portfolio['updated']))
        self.assertEqual(set(self.details['papers']), set(self.pubs))
        self.assertEqual(set(self.resources['publications']), set(self.pubs))
        self.assertEqual(set(self.resources['projects']), set(self.projects))
        self.assertEqual(len(self.pubs), 18)
        self.assertEqual(len(self.projects), 12)
        self.assertEqual(len(self.materials), 20)

    def test_attribution_and_summary_labels(self):
        for pid, detail in self.details['papers'].items():
            with self.subTest(paper=pid):
                self.assertEqual(set(detail) & {'status', 'results', 'year'}, set())
                abstract = detail['abstract']
                self.assertIn(abstract['kind'], {'source-abstract', 'editorial-summary'})
                self.assertGreater(len(abstract['text']), 70)
                self.assertTrue(abstract['source_label'])
                self.assertLessEqual(date.fromisoformat(abstract['checked']),date.fromisoformat(self.details['updated']))
                self.assertTrue(abstract['source_url'] or abstract.get('local_source'))
                if abstract['kind'] == 'source-abstract':
                    self.assertTrue(abstract.get('license') or abstract.get('local_source'))
                for key in ['method', 'findings', 'limitations']:
                    self.assertGreater(len(detail[key]), 70)
                self.assertTrue(detail['sources'])
                for source in detail['sources']:
                    self.assertTrue(source['label'])
                    self.assertTrue(source['url'] or source.get('local_source'))

    def test_resource_ids_and_reciprocity(self):
        for pid, rel in self.resources['publications'].items():
            self.assertLessEqual(set(rel['projects']), set(self.projects))
            self.assertLessEqual(set(rel['materials']), set(self.materials))
            for project in rel['projects']:
                self.assertIn(pid, self.resources['projects'][project]['publications'])
        for project, rel in self.resources['projects'].items():
            self.assertLessEqual(set(rel['publications']), set(self.pubs))
            self.assertLessEqual(set(rel['materials']), set(self.materials))
            for pid in rel['publications']:
                self.assertIn(project, self.resources['publications'][pid]['projects'])

    def test_link_shapes_and_local_targets(self):
        for group in ['publications', 'projects']:
            for key, rel in self.resources[group].items():
                for link in rel['links']:
                    with self.subTest(record=key, url=link['url']):
                        self.assertIn(link['kind'], {'paper', 'code', 'demo', 'slides', 'poster', 'data'})
                        self.assertTrue(link['label'])
                        url = link['url']
                        self.assertNotIn('file:', url)
                        if urlparse(url).scheme:
                            self.assertEqual(urlparse(url).scheme, 'https')
                        else:
                            self.assertTrue((ROOT / url.split('#')[0]).is_file())

    def test_no_unverified_numeric_outcomes(self):
        # Metadata-only records must not acquire unsupported numerical results.
        for pid in ['pub-2', 'pub-5', 'pub-6', 'pub-7', 'pub-8', 'pub-10', 'pub-12', 'pub-16', 'pub-17']:
            findings = self.details['papers'][pid]['findings']
            self.assertNotRegex(findings, r'\d+(?:\.\d+)?\s*(?:%|percent|MAE|PSNR|SSIM|Dice|IoU)')

    def test_existing_results_are_unchanged(self):
        expected = {
            'pub-1': 'd550a0133bc5c99aeb85fd85a74632ef9806f6361cc24703f0f2d4261bf7eeb2',
            'pub-3': '6c5341656d77ba9f64056789076baa51ddab4934aedf8bca61dad5aee1c0d2b1',
            'pub-4': 'fbc5b61893b68b98731679f03dc2221991f4dfa43047a747c788faff60cfe366',
            'pub-9': 'b6a65c763b61939928cd25c7e6824760f12505a321eef81d19da46656c2ae6ed',
        }
        self.assertEqual({p['id'] for p in self.pubs.values() if 'results' in p}, set(expected))
        for pid, digest in expected.items():
            serialized = json.dumps(self.pubs[pid]['results'], sort_keys=True, ensure_ascii=True)
            self.assertEqual(hashlib.sha256(serialized.encode()).hexdigest(), digest)

    def test_conservative_identity_matches(self):
        # Generic attendance and a differently titled MLPR notice are not exact work matches.
        for rel in self.resources['publications'].values():
            self.assertNotIn('material-7', rel['materials'])
            self.assertNotIn('material-10', rel['materials'])
        self.assertEqual(self.resources['publications']['pub-6']['materials'], ['material-3'])
        self.assertEqual(self.resources['publications']['pub-13']['projects'], ['smart-nutrition'])
        self.assertEqual(self.resources['publications']['pub-14']['projects'], ['gps-recycling'])


if __name__ == '__main__':
    unittest.main()
