"""Acceptance contracts for the six approved portfolio extensions."""
from pathlib import Path
from html.parser import HTMLParser
from html import escape
import json, re, unittest
from unittest.mock import patch
import copy, sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))

class ExpansionChecks(unittest.TestCase):
    def test_profile_edits_reach_all_surfaces(self):
        import build_site as site
        data=json.loads((ROOT/'assets/data/portfolio.json').read_text(encoding='utf-8'))
        data['profile']['name']='Profile Test Name'
        data['profile']['github']='https://github.com/profile-test'
        data['profile']['expected_graduation']='2030'
        data['education'][0]['display']['advisor']='Prof. Test Advisor'
        with patch.object(site,'PROFILE',data['profile']):
            cv=site.cv_page(data)
            self.assertTrue('Profile Test Name<span' in cv,'CV heading must use profile.name')
            self.assertTrue('href="https://github.com/profile-test"' in cv,'CV contact must use profile.github')
            self.assertTrue('Prof. Test Advisor' in cv,'CV advisor must use the same field as About')
            self.assertFalse('expected graduation 2027' in cv,'CV subtitle must derive graduation date')
            page=site.page_html('index','Test page','Test description',site.home(data))
            self.assertTrue('Test page · Profile Test Name' in page,'Social title must use profile.name')

    def test_transitive_modules_are_versioned_with_the_entry(self):
        text=(ROOT/'index.html').read_text(encoding='utf-8')
        found=re.search(r'<script type="importmap">(.*?)</script>',text,re.S)
        self.assertIsNotNone(found,'Version child modules, not only main.js')
        imports=json.loads(found.group(1))['imports']
        for module in (ROOT/'assets/js').iterdir():
            if module.suffix not in ('.js','.mjs'):continue
            key='./assets/js/'+module.name
            self.assertTrue(imports[key].startswith(key+'?v='))

    def test_authentic_manuscript_figure_has_preview_and_original(self):
        page=(ROOT/'paper-mhtr-dgwn-traffic-forecasting.html').read_text(encoding='utf-8')
        self.assertTrue('data-author-figure' in page,'Render the matched author poster architecture')
        self.assertTrue('paper-details/mhtr-author-architecture.png' in page)
        variants=json.loads((ROOT/'assets/data/image-variants.json').read_text(encoding='utf-8'))
        self.assertTrue('paper-details/mhtr-author-architecture.png' in variants)
        self.assertTrue('author-provided poster draft' in page)

    def test_profile_and_dates_are_shared(self):
        data=json.loads((ROOT/'assets/data/portfolio.json').read_text(encoding='utf-8'))
        self.assertIn('profile',data)
        for page in ('index.html','cv.html'):
            text=(ROOT/page).read_text(encoding='utf-8')
            self.assertIn(data['profile']['cv_summary'] if page=='cv.html' else data['profile']['hero_intro'],text)
            self.assertIn(data['updated'].replace('-','.'),text)
        cv=(ROOT/'cv.html').read_text(encoding='utf-8')
        self.assertIn('Updated '+data['updated'],cv)
        self.assertEqual([m['id'] for m in data['related_materials']],[f'material-{i}' for i in range(1,21) if i not in (17,18,19)])

    def test_home_has_compact_outcomes_and_section_navigation(self):
        text=(ROOT/'index.html').read_text(encoding='utf-8')
        self.assertIn('data-home-reading',text)
        self.assertIn('data-reading-progress',text)
        self.assertEqual(text.count('data-outcome-details'),3)
        for anchor in ('selected-outcomes','media-reel','research','education','publications','awards','contact'):
            self.assertIn('href="#'+anchor+'"',text)
            self.assertIn('id="'+anchor+'"',text)

    def test_full_search_covers_canonical_records_and_valid_routes(self):
        index=json.loads((ROOT/'assets/data/search-index.json').read_text(encoding='utf-8'))
        self.assertEqual(len(index['records']),45)
        self.assertEqual(len({r['kind']+':'+r['id'] for r in index['records']}),45)
        for record in index['records']:
            self.assertTrue((ROOT/record['url'].split('#')[0]).is_file(),record['url'])
        search=(ROOT/'search.html').read_text(encoding='utf-8')
        self.assertIn('data-site-search-page',search)
        self.assertIn('noscript',search)
        self.assertIn('paper-zelpha.html',search)

    def test_paper_enrichment_and_resource_graph_are_visible(self):
        papers=json.loads((ROOT/'assets/data/portfolio.json').read_text(encoding='utf-8'))['publications']
        for p in papers:
            text=(ROOT/('paper-'+p['slug']+'.html')).read_text(encoding='utf-8')
            self.assertIn('data-paper-details="'+p['id']+'"',text)
            self.assertRegex(text,r'Source abstract|Abstract summary')
            self.assertIn('Methods & implementation',text)
            self.assertIn('Findings & evaluation',text)
            self.assertIn('Limitations & scope',text)
            self.assertIn('data-resource-bundle',text)
        self.assertIn('data-research-explorer="pub-1"',(ROOT/'paper-zelpha.html').read_text(encoding='utf-8'))

    def test_original_abstracts_show_attribution_and_license_links(self):
        detail=json.loads((ROOT/'assets/data/paper-details.json').read_text(encoding='utf-8'))['papers']
        data=json.loads((ROOT/'assets/data/portfolio.json').read_text(encoding='utf-8'))
        for p in data['publications']:
            abstract=detail[p['id']]['abstract']
            if abstract['kind']!='source-abstract':continue
            text=(ROOT/('paper-'+p['slug']+'.html')).read_text(encoding='utf-8')
            self.assertTrue(escape(abstract['attribution']) in text,p['id']+' attribution')
            if abstract.get('license_url'):
                self.assertTrue('href="'+escape(abstract['license_url'])+'"' in text,p['id']+' license link')

if __name__=='__main__':unittest.main(verbosity=2)
