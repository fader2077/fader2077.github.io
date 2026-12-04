"""Output contracts for homepage outcomes, shareable papers and reel originals."""
from pathlib import Path
from html.parser import HTMLParser
from PIL import Image
import json,re,unittest
ROOT=Path(__file__).resolve().parents[1]
class Tags(HTMLParser):
 def __init__(self,text):
  super().__init__();self.tags=[];self.feed(text)
 def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))
class SharingChecks(unittest.TestCase):
 def setUp(self):self.data=json.loads((ROOT/'assets/data/portfolio.json').read_text(encoding='utf-8'))
 def test_home_shows_three_sourced_outcomes(self):
  home=(ROOT/'index.html').read_text(encoding='utf-8')
  self.assertEqual(home.count('data-home-outcome='),3)
  self.assertIn('paper-zelpha.html',home)
  self.assertIn('data-open="dialog-graphrag"',home)
  self.assertIn('data-open="dialog-storytelling"',home)
  self.assertLess(home.index('id="selected-outcomes"'),home.index('id="media-reel-title"'))
 def test_every_paper_has_independent_content_and_metadata(self):
  sitemap=(ROOT/'sitemap.xml').read_text(encoding='utf-8')
  slugs=[];covers=[]
  for p in self.data['publications']:
   slug=p['slug'];slugs.append(slug);name='paper-'+slug+'.html'
   page=(ROOT/name).read_text(encoding='utf-8');tags=Tags(page).tags
   meta={a.get('property',a.get('name')):a.get('content') for t,a in tags if t=='meta'}
   self.assertEqual(meta['og:type'],'article')
   self.assertIn(p['title'],meta['og:title'])
   self.assertEqual(meta['og:description'],p['overview'])
   self.assertEqual(meta['og:url'],'https://fader2077.github.io/'+name)
   self.assertIn(meta['og:url'],sitemap)
   cover=meta['og:image'];covers.append(cover)
   self.assertTrue(cover.startswith('https://fader2077.github.io/assets/img/shares/'))
   with Image.open(ROOT/cover.removeprefix('https://fader2077.github.io/')) as image:self.assertEqual(image.size,(1200,630))
   self.assertEqual(sum(t=='h1' for t,a in tags),1)
   schema=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',page,re.S).group(1))
   self.assertEqual(schema['@type'],'ScholarlyArticle')
   if p['id']=='pub-1':self.assertEqual(len(schema['author']),4)
   if p['id']=='pub-18':
    self.assertEqual(len(schema['author']),3)
    self.assertEqual(schema['author'][0]['name'],'J.-X. Li')
   if p['status']=='review':self.assertNotIn('datePublished',schema)
   self.assertIn(p['source_note'],page)
   if p['status']=='review':self.assertIn('Under review',page)
  self.assertEqual(len(slugs),len(set(slugs)))
  self.assertEqual(len(covers),len(set(covers)))
 def test_reel_has_preview_and_original_paths(self):
  home=(ROOT/'index.html').read_text(encoding='utf-8')
  reel=re.search(r'<div class="reel-viewport">(.+?)</section>',home,re.S).group(1)
  tags=Tags(reel).tags
  openers=[a for t,a in tags if 'data-reel-open' in a]
  self.assertEqual(len(openers),9)
  self.assertTrue(all((ROOT/a['href']).is_file() for a in openers))
  self.assertIn('data-reel-image', (ROOT/'index.html').read_text(encoding='utf-8'))
  for slide in self.data['media_reel']:
   if slide['image'].endswith('.svg'):continue
   found=[a for t,a in tags if t=='img' and a.get('alt')==slide['alt']]
   self.assertTrue(found,slide['image'])
   self.assertTrue(all('/thumbs/' in a['src'] and 'srcset' in a for a in found))
if __name__=='__main__':unittest.main(verbosity=2)
