"""Stable static paper URLs and status-aware scholarly metadata."""
import re
SITE='https://fader2077.github.io/'
STATUS={'published':'Published','accepted':'Accepted','conference':'Conference contribution','review':'Under review'}
def paper_path(p):
    slug=p['slug']
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',slug):raise ValueError('Invalid paper slug: '+slug)
    return 'paper-'+slug+'.html'
def share_image(p):return 'assets/img/shares/'+p['id']+'.png'
def paper_schema(p):
    structured=p.get('citation_authors')
    if structured:names=[a['given']+' '+a['family'] for a in structured]
    else:
        initials=re.findall(r'([A-Za-z][A-Za-z-]*),\s*([A-Z][A-Za-z.\-]*\.)(?=,|$)',p['authors'].replace('*',''))
        names=[given+' '+family for family,given in initials] if initials else re.split(r'[,，、]\s*',p['authors'])
    result={'@context':'https://schema.org','@type':'ScholarlyArticle','headline':p['title'],'abstract':p['overview'],'url':SITE+paper_path(p),'image':SITE+share_image(p),'author':[{'@type':'Person','name':name} for name in names],'creativeWorkStatus':STATUS[p['status']],'inLanguage':'en'}
    if p['status']=='published':result['datePublished']=str(p['year'])
    if p.get('doi'):result['identifier']={'@type':'PropertyValue','propertyID':'DOI','value':p['doi']}
    return result
