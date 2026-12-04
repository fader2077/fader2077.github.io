"""Checks sourced numeric results and newly verified proceedings metadata."""
import json
from pathlib import Path
from html.parser import HTMLParser
import unittest
ROOT=Path(__file__).resolve().parents[1]
class ResultsChecks(unittest.TestCase):
 def setUp(self):
  self.records={p['id']:p for p in json.loads((ROOT/'assets/data/portfolio.json').read_text(encoding='utf-8'))['publications']}
 def test_zelpha_keeps_failure_cases_and_percentage_units(self):
  r=self.records['pub-1']['results']
  self.assertEqual(len(r['rows']),14)
  self.assertIn(['convnext_atto_ols.a2_in1k','82.95','87.76','+4.81'],r['rows'])
  self.assertIn(['repvgg_b2.rvgg_in1k','43.29','28.29','-15.00'],r['rows'])
  self.assertIn(['inception_next_atto.sail_in1k','4.76','4.76','+0.00'],r['rows'])
 def test_ocular_results_use_full_text_table_not_abstract_ranking(self):
  p=self.records['pub-3']
  self.assertEqual(p['doi'],'10.30211/JIC.202503.007')
  rows=p['results']['rows']
  self.assertIn(['EfficientNet-B7','87.16','86.03','650'],rows)
  self.assertIn(['EVA-02_large','79.83','78.23','720'],rows)
  self.assertIn('7:2:1',p['results']['protocol'])
  page=(ROOT/'publications.html').read_text(encoding='utf-8')
  self.assertIn('aria-labelledby="results-pub-3"',page)
  self.assertIn('https://www.itiptw.com/JIC/JIC-161-DOI-007.pdf',page)
 def test_vovnet_results_retain_the_lower_retina_result(self):
  p=self.records['pub-9']
  self.assertEqual(p['doi'],'10.1049/icp.2024.4192')
  self.assertIn(['RetinaMNIST','57.25','58.25'],p['results']['rows'])
  self.assertIn(['BloodMNIST','98.77','97.95'],p['results']['rows'])
  self.assertEqual(p['conference_year'],2024)
  self.assertEqual(p['year'],2025)
 def test_watermark_metadata_remains_a_conference_output(self):
  p=self.records['pub-6']
  self.assertEqual(p['doi'],'10.1049/icp.2026.1954')
  self.assertEqual(p['type'],'conference')
  self.assertEqual(p['year'],2026)
  self.assertEqual(p['conference_year'],2025)
  self.assertEqual(p['status'],'published')
 def test_numeric_sections_have_sources_scope_and_date(self):
  for pid in ('pub-1','pub-3','pub-4','pub-9'):
   r=self.records[pid]['results']
   self.assertTrue(r['protocol'] and r['caveat'] and r['sources'])
   self.assertEqual(r['checked'],'2026-10-21')
   self.assertTrue(all(s['url'].startswith('https://') for s in r['sources']))
if __name__=='__main__':unittest.main(verbosity=2)
