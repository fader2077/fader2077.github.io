"""Export citation text and BibTeX using only curated, DOI-verified records."""
from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parents[1]

def build_citations(records):
    result={};folder=ROOT/'assets/citations';folder.mkdir(exist_ok=True)
    def escape(value):
        return value.replace('\\',r'\textbackslash{}').replace('&',r'\&').replace('%',r'\%')
    for p in records:
        if not p.get('doi'): continue
        if p.get('citation_authors'):
            author=' and '.join(x['family']+', '+x['given'] for x in p['citation_authors'])
        else:
            authors=re.findall(r'([A-Za-z][A-Za-z-]*),\s*([A-Z][A-Za-z.\-]*\.)(?=,|$)',p['authors'])
            if not authors: raise ValueError('Structured authors required for '+p['id'])
            author=' and '.join(f'{surname}, {initials}' for surname,initials in authors)
        kind='article' if p['type']=='journal' else 'inproceedings'
        venue_key='journal' if kind=='article' else 'booktitle'
        venue=p['venue'].split(',')[0].rstrip('.')
        fields={'title':p['title'],'author':author,'year':str(p['year']),venue_key:venue,'doi':p['doi'],'url':p.get('url') or 'https://doi.org/'+p['doi']}
        fields.update({key:value for key,value in p.get('citation_fields',{}).items() if key in ('volume','number','pages','note')})
        bib='@'+kind+'{Li'+str(p['year'])+p['id'].replace('-','')+',\n'+',\n'.join('  '+key+' = {'+escape(value)+'}' for key,value in fields.items())+'\n}\n'
        download='assets/citations/'+p['id']+'.bib';(ROOT/download).write_text(bib,encoding='utf-8')
        result[p['id']]={'text':f'{p["authors"]} ({p["year"]}). {p["title"]}. {p["venue"]} https://doi.org/{p["doi"]}','bibtex':bib,'download':download}
    (ROOT/'assets/data/citations.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return result

if __name__=='__main__':
    build_citations(json.loads((ROOT/'assets/data/portfolio.json').read_text(encoding='utf-8'))['publications'])
