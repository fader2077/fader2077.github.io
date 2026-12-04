"""Static extensions for source notes, connected resources and site navigation."""
from pathlib import Path
from html import escape as esc
import hashlib, json, math, re
from paper_sharing import paper_path

ROOT=Path(__file__).resolve().parents[1]

def load(name, fallback):
    path=ROOT/'assets/data'/name
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else fallback

ATLAS_KINDS=('publication','project','result','code','evidence')
ATLAS_RESOURCE_KINDS=('paper','poster','data')

def _atlas_code_url(url):
    return url.strip().rstrip('/')

def _atlas_code_id(url):
    return 'code:'+hashlib.sha256(url.encode('utf-8')).hexdigest()[:12]

def _atlas_fraction(value):
    return int(hashlib.sha256(value.encode('utf-8')).hexdigest()[:8],16)/0xffffffff

def _atlas_year_key(value):
    years=[int(year) for year in re.findall(r'\d{4}',str(value))]
    return max(years) if years else 0

def _atlas_safe_url(value):
    url=str(value or '').strip()
    return bool(url) and (url.startswith(('https://','http://','assets/')) or re.match(r'^[A-Za-z0-9][A-Za-z0-9._/-]*(?:#[^\s]*)?$',url))

def build_atlas_data(data):
    """Build the source-auditable Atlas from the three canonical registries."""
    canonical_records=data['publications']+data['projects']+data['related_materials']
    canonical_ids=[item.get('id') for item in canonical_records]
    if any(not identity for identity in canonical_ids) or len(canonical_ids)!=len(set(canonical_ids)):
        raise ValueError('Duplicate canonical record id')
    nodes=[]
    origin={'x':0.0,'y':0.0,'z':0.0}
    for item in data['publications']:
        nodes.append({'id':item['id'],'kind':'publication','title':item['title'],
            'year':str(item['year']),'summary':item['overview'],'url':paper_path(item),
            'parentIds':[],'position':dict(origin)})
    for item in data['projects']:
        nodes.append({'id':item['id'],'kind':'project','title':item['title'],
            'year':str(item['year']),'summary':item['subtitle'],
            'url':'projects.html#dialog-'+item['id'],'parentIds':[],
            'position':dict(origin)})
    for item in data['related_materials']:
        nodes.append({'id':item['id'],'kind':'evidence','title':item['title'],
            'year':str(item['year']),'summary':item['description'],
            'url':'evidence.html#'+item['id'],'parentIds':[],
            'position':dict(origin)})

    publications={item['id']:item for item in data['publications']}
    results=load('explorable-results.json',{'datasets':[]})
    for item in results.get('datasets',[]):
        if item.get('id') not in publications:raise ValueError(f'Unknown Atlas result parent {item.get("id")}')
        parent=publications[item['id']]
        nodes.append({'id':'result:'+item['id'],'kind':'result',
            'title':item['title']+' results','year':str(parent['year']),
            'summary':item['scope'],'url':paper_path(parent),
            'parentIds':[item['id']],'position':dict(origin)})

    graph=load('resource-links.json',{'publications':{},'projects':{}})
    code={}
    def remember_code(url,label,parent_id,year):
        canonical=_atlas_code_url(url)
        if not _atlas_safe_url(canonical):raise ValueError(f'Unsafe Atlas resource URL {canonical}')
        record=code.setdefault(canonical,{'title':label,'parents':[],'years':[]})
        if parent_id not in record['parents']:record['parents'].append(parent_id)
        record['years'].append(str(year))
    records={item['id']:item for item in data['publications']+data['projects']}
    node_by_id={node['id']:node for node in nodes}
    for section in ('publications','projects'):
        for parent_id,bundle in graph.get(section,{}).items():
            if parent_id not in records:raise ValueError(f'Unknown resource parent {parent_id}')
            parent=records[parent_id]
            for link in bundle.get('links',[]):
                if not _atlas_safe_url(link.get('url')):raise ValueError(f'Unsafe Atlas resource URL {link.get("url","")}')
                if link.get('kind')=='code':
                    remember_code(link['url'],link['label'],parent_id,parent['year'])
                elif link.get('kind') in ATLAS_RESOURCE_KINDS:
                    resource={'kind':link['kind'],'label':link['label'],'url':link['url']}
                    resources=node_by_id[parent_id].setdefault('resources',[])
                    if resource not in resources:resources.append(resource)
                else:raise ValueError(f'Unsupported Atlas resource kind {link.get("kind")}')
    for item in data['projects']:
        if item.get('repo'):
            remember_code('https://github.com/fader2077/'+item['repo'],'Source repository',item['id'],item['year'])
        for repo,label in item.get('extra_repos',[]):
            remember_code('https://github.com/fader2077/'+repo,label,item['id'],item['year'])
    for url,record in sorted(code.items()):
        nodes.append({'id':_atlas_code_id(url),'kind':'code','title':record['title'],
            'year':max(record['years']),'summary':'Public source repository connected to this research record.',
            'url':url,'parentIds':sorted(record['parents']),'position':dict(origin)})

    atlas_node_ids=[node['id'] for node in nodes]
    if len(atlas_node_ids)!=len(set(atlas_node_ids)):
        raise ValueError('Duplicate Atlas node id')

    links=[];seen_links=set()
    def add_link(source,target,kind,label):
        key=(source,target,kind)
        if key in seen_links:return
        seen_links.add(key)
        links.append({'id':kind+':'+source+':'+target,'source':source,
            'target':target,'kind':kind,'label':label})
    for item in results.get('datasets',[]):
        add_link(item['id'],'result:'+item['id'],'record-result','Explorable results')
    for url,record in code.items():
        node_id=_atlas_code_id(url)
        for parent_id in record['parents']:
            add_link(parent_id,node_id,'record-code','Source repository')
    for section in ('publications','projects'):
        for source,bundle in graph.get(section,{}).items():
            for target in bundle.get('publications',[]):
                pub,project=(source,target) if section=='publications' else (target,source)
                add_link(pub,project,'publication-project','Related publication and project')
            for target in bundle.get('projects',[]):
                pub,project=(source,target) if section=='publications' else (target,source)
                add_link(pub,project,'publication-project','Related publication and project')
            for target in bundle.get('materials',[]):
                add_link(source,target,'record-evidence','Related material')

    node_ids={node['id'] for node in nodes}
    for section in ('publications','projects'):
        for source,bundle in graph.get(section,{}).items():
            for key in ('publications','projects','materials'):
                for target in bundle.get(key,[]):
                    if target not in node_ids:raise ValueError(f'Unknown resource target {target} for {source}')

    primary_radii={'publication':7.0,'project':11.0,'evidence':15.0}
    for kind,radius in primary_radii.items():
        group=sorted((node for node in nodes if node['kind']==kind),
            key=lambda node:(-_atlas_year_key(node['year']),node['id']))
        phase={'publication':-0.45,'project':0.15,'evidence':0.72}[kind]
        for index,node in enumerate(group):
            angle=phase+(math.tau*index/max(1,len(group)))
            node['position']={'x':round(radius*math.cos(angle),6),
                'y':round(radius*math.sin(angle),6),
                'z':round((_atlas_fraction(node['id'])-.5)*2.4,6)}
    by_id={node['id']:node for node in nodes}
    for node in (item for item in nodes if item['kind'] in ('result','code')):
        parent=by_id[sorted(node['parentIds'])[0]]
        angle=math.tau*_atlas_fraction(node['id'])
        node['position']={'x':round(parent['position']['x']+1.35*math.cos(angle),6),
            'y':round(parent['position']['y']+1.35*math.sin(angle),6),
            'z':round(parent['position']['z']+(_atlas_fraction(node['id']+':z')-.5)*.8,6)}

    order={kind:index for index,kind in enumerate(ATLAS_KINDS)}
    nodes.sort(key=lambda node:(order[node['kind']],node['id']))
    links.sort(key=lambda link:link['id'])
    return {'schemaVersion':1,'updated':data['updated'],
        'counts':{kind:sum(node['kind']==kind for node in nodes) for kind in ATLAS_KINDS},
        'nodes':nodes,'links':links}

def write_atlas_data(data):
    atlas=build_atlas_data(data)
    path=ROOT/'assets/data/atlas.json'
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(atlas,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return atlas

def atlas_page(data,atlas):
    """Render the complete semantic Atlas; WebGL enhances this markup later."""
    labels={'publication':'Publications','project':'Projects','result':'Results',
        'code':'Code','evidence':'Related materials'}
    node_by_id={node['id']:node for node in atlas['nodes']}
    related={node_id:[] for node_id in node_by_id}
    for link in atlas['links']:
        related[link['source']].append(link['target'])
        related[link['target']].append(link['source'])
    years=sorted({node['year'] for node in atlas['nodes']},
        key=lambda value:(-max([int(x) for x in re.findall(r'\d{4}',value)] or [0]),value))
    type_options='<option value="all">All record types</option>'+''.join(
        f'<option value="{kind}">{labels[kind]}</option>' for kind in ATLAS_KINDS)
    year_options='<option value="all">All years</option>'+''.join(
        f'<option value="{esc(year)}">{esc(year)}</option>' for year in years)
    groups=[]
    for kind in ATLAS_KINDS:
        records=[node for node in atlas['nodes'] if node['kind']==kind]
        cards=[]
        for node in records:
            external=node['url'].startswith(('http:','https:'))
            relation_titles=[node_by_id[item]['title'] for item in sorted(set(related[node['id']])) if item in node_by_id]
            connection=(f'<p class="atlas-card-links"><span>Connected to</span> {esc(" · ".join(relation_titles[:3]))}'
                +(f' +{len(relation_titles)-3} more' if len(relation_titles)>3 else '')+'</p>') if relation_titles else ''
            resources=''.join(f'<a href="{esc(item["url"])}"'+(' target="_blank" rel="noopener noreferrer"' if item['url'].startswith(('http:','https:')) else '')+f'>{esc(item["kind"].title())}: {esc(item["label"])}</a>' for item in node.get('resources',[]))
            resource_html=f'<div class="atlas-card-resources" aria-label="Public resources">{resources}</div>' if resources else ''
            cards.append(f'<article class="atlas-record" data-atlas-record="{esc(node["id"])}" data-kind="{kind}" data-year="{esc(node["year"])}"><button type="button" class="atlas-record-select" data-atlas-select="{esc(node["id"])}"><img src="assets/img/atlas/aux-{kind}.webp" width="54" height="54" loading="lazy" alt=""><span><small>{esc(labels[kind][:-1] if labels[kind].endswith("s") else labels[kind])} / {esc(node["year"])}</small><strong>{esc(node["title"])}</strong></span></button><p>{esc(node["summary"])}</p>{connection}{resource_html}<a class="text-link" href="{esc(node["url"])}"'+(' target="_blank" rel="noopener noreferrer"' if external else '')+'>Open record <span aria-hidden="true">↗</span></a></article>')
        groups.append(f'<section class="atlas-record-group" data-atlas-kind="{kind}" aria-labelledby="atlas-{kind}-heading"><div class="atlas-group-heading"><img src="assets/img/atlas/aux-{kind}.webp" width="48" height="48" loading="lazy" alt=""><div><span class="eyebrow">{len(records):02} RECORDS</span><h2 id="atlas-{kind}-heading">{labels[kind]}</h2></div></div><div class="atlas-record-grid">{"".join(cards)}</div></section>')
    legend=''.join(f'<li><img src="assets/img/atlas/aux-{kind}.webp" width="34" height="34" alt=""><span><strong>{labels[kind]}</strong><small>{atlas["counts"][kind]} nodes</small></span></li>' for kind in ATLAS_KINDS)
    return f'''<section class="atlas-intro container"><a class="breadcrumb" href="index.html">HOME / RESEARCH EVIDENCE ATLAS</a><div><span class="eyebrow">INTERACTIVE RESEARCH MAP / SOURCE-AUDITABLE</span><h1>Research Evidence<br>Atlas<span class="name-dot">.</span></h1><p>Explore {atlas['counts']['publication']} publications, {atlas['counts']['project']} projects, their measured results, public code, and {atlas['counts']['evidence']} supporting records as one connected body of work.</p></div></section>
<section class="atlas-shell container" data-atlas-root data-atlas-module-ready="true" data-atlas-data="assets/data/atlas.json">
  <form class="atlas-controls" data-atlas-controls>
    <label><span>Record type</span><select data-atlas-filter="type">{type_options}</select></label>
    <label><span>Year</span><select data-atlas-filter="year">{year_options}</select></label>
    <label class="atlas-search"><span>Search the Atlas</span><input type="search" maxlength="500" placeholder="Methods, systems, records…" data-atlas-search></label>
    <div class="atlas-control-actions"><button type="reset" data-atlas-reset>Reset view</button><button type="button" data-atlas-motion aria-pressed="false">Pause motion</button></div>
  </form>
  <div class="atlas-workspace">
    <section class="atlas-stage" aria-label="Research Evidence Atlas visualization">
      <div class="atlas-stage-head"><div><span class="eyebrow">EVIDENCE ORBITS / VERIFIED LINKS</span><strong data-atlas-count>{len(atlas['nodes'])} visible records</strong></div><a href="#atlas-records">Browse the accessible index <span aria-hidden="true">↓</span></a></div>
      <div class="atlas-scene" data-atlas-scene><img src="assets/img/atlas/atlas-poster.webp" width="1400" height="900" alt="Poster view of the Research Evidence Atlas with five record orbits and verified links." data-atlas-poster><div class="atlas-scene-message"><span class="eyebrow">SEMANTIC PREVIEW</span><p>The complete record map is available below. The interactive layer loads only when requested.</p><button type="button" class="atlas-enable" data-atlas-enable>Enable 3D Atlas</button></div></div>
      <p class="atlas-status" role="status" aria-live="polite" data-atlas-status>Showing the complete source-grounded Atlas.</p>
      <noscript><p class="atlas-noscript">JavaScript is off. The poster and complete linked record index remain available.</p></noscript>
    </section>
    <aside class="atlas-sidecar">
      <details class="atlas-legend" open><summary>Five visual kinds</summary><ul>{legend}</ul></details>
      <details class="atlas-help"><summary>How to read the Atlas</summary><p>Type and year control spatial grouping. Lines show only relationships present in the canonical research records. Node size does not represent impact, status, or importance.</p></details>
      <section class="atlas-detail" data-atlas-detail aria-live="polite"><span class="eyebrow">SELECTED RECORD</span><h2>Choose a node or record</h2><p>Select any item in the map or accessible index to inspect its summary and verified connections.</p></section>
    </aside>
  </div>
  <section class="atlas-index" id="atlas-records" data-atlas-list><div class="atlas-index-heading"><div><span class="eyebrow">ACCESSIBLE INDEX / ALL RECORDS</span><h2>Every node remains readable</h2></div><p>The HTML index is the primary navigation surface and remains complete without WebGL.</p></div>{''.join(groups)}<p class="empty-state" data-atlas-empty hidden>No records match these filters.</p></section>
</section>'''

def paper_details(p,preview=None):
    item=load('paper-details.json',{'papers':{}})['papers'].get(p['id'])
    if not item:return ''
    a=item['abstract'];label='Source abstract' if a['kind']=='source-abstract' else 'Abstract summary · website editorial'
    source=esc(a.get('source_label','Documented source'))
    if a.get('source_url'):source=f'<a href="{esc(a["source_url"])}" target="_blank" rel="noopener noreferrer">{source} ↗</a>'
    license_note=''
    if a.get('license'):
        license_label=esc(a['license'])
        if a.get('license_url'):
            license_label=f'<a href="{esc(a["license_url"])}" target="_blank" rel="license noopener noreferrer">{license_label}</a>'
        license_note=' · '+license_label
    attribution=f'<p class="detail-source">{esc(a["attribution"])}</p>' if a.get('attribution') else ''
    note='Source text reproduced with attribution; see the source and license.' if a['kind']=='source-abstract' else 'A website summary of the documented material; not a verbatim publisher abstract.'
    content=f'<section class="paper-details" data-paper-details="{p["id"]}" aria-label="Extended research note"><div class="paper-abstract"><span class="eyebrow">ABSTRACT & SOURCE</span><h3>{label}</h3><p>{esc(a["text"])}</p>{attribution}<p class="detail-source">{note} {source}{license_note} · Checked {esc(a["checked"])}</p></div>'
    for key,title in [('method','Methods & implementation'),('findings','Findings & evaluation'),('limitations','Limitations & scope')]:
        content+=f'<section><h3>{title}</h3><p>{esc(item[key])}</p></section>'
    for figure in item.get('figures',[]):
        image=preview(figure['image'],figure['alt']) if preview else f'<img src="assets/img/{esc(figure["image"])}" alt="{esc(figure["alt"])}" loading="lazy">'
        content+=f'<figure class="publication-figure" data-author-figure>{image}<figcaption>{esc(figure["caption"])} {esc(figure["source_label"])}</figcaption><a class="text-link" href="assets/img/{esc(figure["image"])}" target="_blank" rel="noopener">View original figure ↗</a></figure>'
    if item.get('sources'):
        links=''.join(f'<a href="{esc(s["url"])}" target="_blank" rel="noopener noreferrer">{esc(s["label"])} ↗</a>' for s in item['sources'] if s.get('url'))
        content+=f'<div class="detail-sources">{links}</div>'
    return content+'</section>'

def resource_bundle(record_id,kind,data):
    graph=load('resource-links.json',{'publications':{},'projects':{}})
    item=graph.get(kind,{}).get(record_id,{})
    pubs={p['id']:p for p in data['publications']};projects={p['id']:p for p in data['projects']};materials={p['id']:p for p in data['related_materials']}
    links=[];seen=set()
    def add(href,label,category):
        if not href or href in seen:return
        seen.add(href);external=href.startswith(('https:','http:'))
        links.append(f'<a href="{esc(href)}"'+(' target="_blank" rel="noopener noreferrer"' if external else '')+f'><span>{esc(category)}</span><strong>{esc(label)}</strong><span aria-hidden="true">↗</span></a>')
    record=(pubs if kind=='publications' else projects).get(record_id,{})
    if kind=='publications':
        if record.get('doi'):add('https://doi.org/'+record['doi'],'DOI record','Paper')
        if record.get('url'):add(record['url'],'Publisher record','Paper')
        if record.get('source_url'):add(record['source_url'],'Source material','Paper')
    else:
        if record.get('repo'):add('https://github.com/fader2077/'+record['repo'],'Source repository','Code')
        for repo,label in record.get('extra_repos',[]):add('https://github.com/fader2077/'+repo,label,'Code')
        if record.get('detail_image','').endswith('-poster.webp'):add('assets/img/'+record['detail_image'],'Research poster','Poster')
    for link in item.get('links',[]):add(link['url'],link['label'],link['kind'].title())
    for key,records,category in [('publications',pubs,'Paper'),('projects',projects,'Project'),('materials',materials,'Related material')]:
        for identifier in item.get(key,[]):
            if identifier not in records:raise ValueError(f'Unknown resource target {identifier} for {record_id}')
            target=records[identifier]
            href=paper_path(target) if key=='publications' else ('projects.html#dialog-'+identifier if key=='projects' else 'evidence.html#'+identifier)
            add(href,target['title'],category)
    if not links:
        return '<section class="resource-bundle" data-resource-bundle><h3>Research resources</h3><p>Additional public paper, code or presentation files are not linked for this record. The source basis above describes the available evidence.</p></section>'
    return '<section class="resource-bundle" data-resource-bundle><span class="eyebrow">CONNECTED MATERIALS</span><h3>Research resources</h3><div class="resource-grid">'+''.join(links)+'</div></section>'

def education_cards(data):
    cards=[]
    for item in data['education']:
        v=item['display']
        cards.append(f'<article class="advisor-card"><span class="eyebrow">{esc(v["label"].upper())} / {esc(item["date"].upper())}</span><h3>{esc(v["institution"])}</h3><p>{esc(v["degree"])} / {esc(v["institute"])}</p><div class="advisor-credit"><span>{esc(v["advisor_label"])}</span><strong>{esc(v["advisor"])}</strong></div></article>')
    return '<section class="section container education-section" id="education"><div class="section-heading"><div><span class="eyebrow">04 / EDUCATION & ADVISORS</span><h2>People and places that shaped my research</h2></div></div><div class="education-advisor-grid">'+''.join(cards)+'</div></section>'

def education_cv_records(data):
    """Derive CV copies from the same institution/advisor fields used on About."""
    records=[]
    for item in data['education']:
        value=item.get('display')
        if not value:
            records.append(item)
            continue
        record=dict(item)
        record['title']=f'{value["institution"]} · {value["degree"]}, {value["institute"]}'
        record['subtitle']='Advisor: '+value['advisor']
        if value['degree']=='M.S.':
            record['subtitle']+='; expected graduation '+data['profile']['expected_graduation']
        records.append(record)
    return records

SECTIONS=[('selected-outcomes','Highlights'),('media-reel','Field notes'),('research','Projects'),('about','Approach'),('education','Education'),('experience','Experience'),('publications','Publications'),('awards','Recognition'),('contact','Contact')]

def home_reader():
    links=''.join(f'<a href="#{target}" data-reading-link="{target}">{label}</a>' for target,label in SECTIONS)
    return '<aside class="home-reading" data-home-reading aria-label="Homepage sections"><div class="home-reading-inner container"><span class="reading-label" data-reading-current>Explore the research</span><nav aria-label="Jump to homepage section">'+links+'</nav></div><div class="reading-track" role="progressbar" aria-label="Homepage reading progress" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" data-reading-progress><span></span></div></aside>'

def decorate_home(html):
    for target,label in SECTIONS:
        html=html.replace(f'id="{target}"',f'id="{target}" data-home-section="{label}"',1)
    return html

def search_panel(standalone=False):
    prefix='page-search' if standalone else 'quick-search'
    return f'<form data-site-search-form action="search.html" method="get"><label for="{prefix}-q">Search the research<input id="{prefix}-q" data-site-search-input name="q" type="search" maxlength="500" placeholder="Papers, projects, awards, methods…" autocomplete="off"></label><label for="{prefix}-kind">Search in<select id="{prefix}-kind" data-site-search-kind name="kind"><option value="all">Everything</option><option value="publication">Publications</option><option value="project">Projects</option><option value="material">Related Materials</option></select></label><button type="submit">Search</button></form><div class="site-search-status-row"><p role="status" aria-live="polite" data-site-search-status>Search across papers, projects and related materials.</p><a href="search.html" data-site-search-share>Open shareable search ↗</a></div><div data-site-search-results></div>'

def search_dialog():
    return '<dialog class="site-search-dialog" id="site-search-dialog" data-site-search-dialog aria-labelledby="quick-search-heading"><div class="site-search-heading"><h2 id="quick-search-heading">Find a paper, project or record</h2><button type="button" data-site-search-close aria-label="Close site search">×</button></div>'+search_panel()+'</dialog>'

def search_page(data):
    fallback=[]
    for p in data['publications']:fallback.append(f'<li><a href="{paper_path(p)}">{esc(p["title"])}</a></li>')
    fallback.append('<li><a href="projects.html">All projects</a></li><li><a href="evidence.html">All related materials</a></li>')
    return '<section class="page-intro container"><a class="breadcrumb" href="index.html">HOME / SEARCH</a><span class="eyebrow">RESEARCH INDEX</span><h1>Search<span class="name-dot">.</span></h1><p>Find publications, projects and the materials behind them.</p></section><section class="site-search-page container section" data-site-search-page>'+search_panel(True)+'<noscript><p>Interactive search requires JavaScript. Browse the complete paper index and topic pages below.</p><ul>'+''.join(fallback)+'</ul></noscript></section>'

def build_search_index(data):
    records=[]
    details=load('paper-details.json',{'papers':{}})['papers']
    for p in data['publications']:
        extra=details.get(p['id'],{})
        records.append({'id':p['id'],'kind':'publication','title':p['title'],'summary':p['overview'],'text':' '.join([p['authors'],p['venue'],p['topics'],p['approach'],p['takeaway'],extra.get('abstract',{}).get('text',''),extra.get('method','')]),'url':paper_path(p),'year':p['year']})
    for p in data['projects']:
        records.append({'id':p['id'],'kind':'project','title':p['title'],'summary':p['subtitle'],'text':' '.join([p['category_label'],p['role'],*p['bullets'],*p['case_study'].values()]),'url':'projects.html#dialog-'+p['id'],'year':p['year']})
    for p in data['related_materials']:
        records.append({'id':p['id'],'kind':'material','title':p['title'],'summary':p['description'],'text':p['category_label'],'url':'evidence.html#'+p['id'],'year':p['year']})
    out={'updated':data['updated'],'records':records}
    (ROOT/'assets/data/search-index.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return out
