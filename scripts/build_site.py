"""Generate the local portfolio preview from one curated content source."""
from pathlib import Path
from html import escape as esc
import json, re, sys, hashlib
from paper_sharing import paper_path, paper_schema, share_image
from portfolio_extensions import paper_details, resource_bundle, education_cards, education_cv_records, home_reader, decorate_home, search_dialog, search_page, build_search_index, atlas_page, write_atlas_data

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'assets/data/portfolio.json'
VARIANTS_PATH = ROOT/'assets/data/image-variants.json'
IMAGE_VARIANTS = json.loads(VARIANTS_PATH.read_text(encoding='utf-8')) if VARIANTS_PATH.exists() else {}
JOURNAL_METRICS = json.loads((ROOT/'assets/data/journal-metrics.json').read_text(encoding='utf-8'))
# Bust stale preview modules/styles whenever the shared browser assets change.
ASSET_REVISION = hashlib.sha256(b''.join(p.read_bytes() for p in sorted([
    *ROOT.glob('assets/js/*.js'), *ROOT.glob('assets/js/*.mjs'),
    *ROOT.glob('assets/css/*.css')
]))).hexdigest()[:12]
STATUS = {'published':'Published','accepted':'Accepted','conference':'Conference contribution','review':'Under review'}
ARROW = '<span aria-hidden="true">↗</span>'

def clean(text):
    for a,b in {'$':'','\\mid':' · ','\\rightarrow':' → ','\\times':'×','\\pm':'±','\\&':'&','\\%':'%','--':'–','~':' '}.items(): text=text.replace(a,b)
    text=re.sub(r'\\(?:begin|end)\{[^}]*\}', '', text)
    text=re.sub(r'\\(?:divider|par|noindent)', ' ', text)
    text=re.sub(r'\\(?:vspace|needspace)\{[^}]*\}', '', text)
    text=re.sub(r'\\[a-zA-Z]+', '', text)
    return re.sub(r'\s+', ' ',text.replace('{','').replace('}','')).strip()

def arg(text, start):
    assert text[start]=='{'
    depth=1; i=start+1
    while depth:
        if text[i]=='{': depth+=1
        elif text[i]=='}': depth-=1
        i+=1
    return text[start+1:i-1],i

def entries(text):
    positions=[m.start() for m in re.finditer(r'\\entrytitle\{',text)]
    out=[]
    for n,pos in enumerate(positions):
        title,i=arg(text,pos+len('\\entrytitle'))
        date,i=arg(text,i)
        body=text[i:positions[n+1] if n+1<len(positions) else len(text)]
        subtitle=re.search(r'\\subtitle\{([^}]+)\}',body)
        bullets=[clean(x) for x in re.findall(r'\\item\s+(.+?)(?=\\item|\\end\{itemize\})',body,re.S)]
        description=clean(body) if not bullets and not subtitle else ''
        out.append({'title':clean(title),'date':clean(date),'subtitle':clean(subtitle.group(1)) if subtitle else '', 'bullets':bullets,'description':description,'body':body})
    return out

def import_resume():
    tex=(ROOT.parent/'resume.tex').read_text(encoding='utf-8')
    marks=list(re.finditer(r'\\(?:sectionline|fullsection)\{([^{}]*)\}\{([^{}]*)\}',tex))
    sections={clean(m.group(1)):tex[m.end():marks[i+1].start() if i+1<len(marks) else len(tex)] for i,m in enumerate(marks) if m.start()>tex.index('\\begin{document}')}
    pubs=[]
    for section in ['PUBLICATIONS & MANUSCRIPTS','ACTIVE MANUSCRIPTS / SUBMISSIONS']:
        for item in entries(sections[section]):
            raw=item['title']
            match=re.search(r"``(.+?)''|〈(.+?)〉",raw)
            title=(match.group(1) or match.group(2)).rstrip('.') if match else raw
            authors=raw[:match.start()].strip(' ，,') if match else ''
            venue=raw[match.end():].strip(' 。.') if match else ''
            venue=re.sub(r',?\s*(?:Manuscript|Paper) ID:.*','',venue)
            doi=re.search(r'10\.\d{4,9}/[\w.\-/]+',venue)
            doi=doi.group().rstrip('.') if doi else ''
            # Preserve audited publisher metadata from the canonical content source.
            if 'Journal of Information and Computing' in venue and 'Ocular Disease Classification' in title:
                audited=next((p for p in CURATED['publications'] if p['title']==title), {})
                doi=audited.get('doi', doi)
                venue=audited.get('venue', 'Journal of Information and Computing, 3(2), 14–22')
            record_url='https://www.itip-submit.com/index.php/JIC/article/view/161' if 'Journal of Information and Computing' in venue and 'Ocular Disease Classification' in title else ''
            meta=clean(item['body'])
            record_type='journal' if len(pubs)<4 or ('CMC' in venue or venue.startswith('Big Data')) else 'conference'
            status='review' if section.startswith('ACTIVE') else ('accepted' if 'Accepted for publication' in meta else ('published' if doi else ('conference' if record_type=='conference' else 'published')))
            topic=meta.split('Skills: ')[-1].strip() if 'Skills:' in meta else 'Traffic forecasting, temporal graphs'
            pubs.append({'id':f'pub-{len(pubs)+1}','title':title,'authors':authors,'venue':venue,'year':int(item['date']), 'status':status,'type':record_type,'doi':doi,'url':record_url,'topics':topic})
    def tidy(section):
        result=[{k:v for k,v in x.items() if k!='body'} for x in entries(sections[section])]
        if section=='EDUCATION':
            for item in result:
                item['title']=item['title'].replace('Institute of Intelligent Systems and Applications','Institute of Intelligent Systems')
                item['bullets']=[b for b in item['bullets'] if not b.lower().startswith('selected courses:')]
        return result
    skills=[{'name':clean(a).rstrip(': '),'items':clean(b)} for a,b in re.findall(r'\\skill\{([^}]+)\}\{([^}]+)\}',sections['TECHNICAL SKILLS'])]
    return {'updated':'2026-10-02','publications':pubs,'experience':tidy('PROFESSIONAL EXPERIENCE'),'education':tidy('EDUCATION'),'projects_full':tidy('PROJECT EXPERIENCE'),'awards':tidy('AWARDS & SCHOLARSHIPS'),'development':tidy('EXTRACURRICULAR EXPERIENCE / PROFESSIONAL DEVELOPMENT'),'skills':skills,'projects':PROJECTS, 'related_materials':EVIDENCE}

# Curated text and evidence live in one canonical source shared with the guide.
CURATED = json.loads(DATA.read_text(encoding='utf-8'))
PROFILE = CURATED['profile']
PROJECTS = CURATED['projects']
EVIDENCE = CURATED['related_materials']


def preview_image(source, alt, cls='', loading='lazy', full_on_open=False):
    variants = IMAGE_VARIANTS.get(source)
    original = 'assets/img/'+source
    attrs = f' class="{cls}"' if cls else ''
    attrs += f' alt="{esc(alt)}" loading="{loading}" decoding="async"'
    if full_on_open:
        attrs += f' data-full-src="{esc(original)}"'
    if variants:
        sizes = '(max-width: 700px) calc(100vw - 44px), (max-width: 1100px) 45vw, 580px'
        srcset = ', '.join(f'assets/img/{v["path"]} {v["width"]}w' for v in variants['variants'])
        chosen = variants['variants'][-1]
        return f'<img src="assets/img/{chosen["path"]}" srcset="{srcset}" sizes="{sizes}" width="{chosen["width"]}" height="{chosen["height"]}"{attrs}>'
    return f'<img src="{esc(original)}"{attrs}>'

def tags(items): return ''.join(f'<span class="tag">{esc(x)}</span>' for x in items)
def external(url,label,cls='text-link'): return f'<a class="{cls}" href="{esc(url)}" target="_blank" rel="noopener noreferrer">{label} {ARROW}</a>'
def repo_link(repo,label='View source'): return external('https://github.com/fader2077/'+repo,label)

def navbar(page):
    names=[('index','About'),('atlas','Atlas'),('projects','Projects'),('publications','Publications'),('evidence','Related Materials'),('cv','CV')]
    links=''.join(f'<a href="{name}.html" class="nav-link {"active" if name==page else ""}"'+(' aria-current="page"' if name==page else '')+f'>{label}</a>' for name,label in names)
    return f'<a class="skip-link" href="#main">Skip to content</a><header class="site-header"><nav class="nav-shell" aria-label="Main navigation"><a href="index.html" class="wordmark" aria-label="{esc(PROFILE["name"])} home">JX<span>.</span><span class="wordmark-name">{esc(PROFILE["name"].upper())}</span></a><div id="nav-links" class="nav-links">{links}</div><button class="theme-toggle" type="button" data-theme-toggle aria-label="Switch to light mode" title="Switch to light mode"><span aria-hidden="true">☼</span><span data-theme-label>Light</span></button><button class="theme-toggle lang-toggle" type="button" data-lang-toggle aria-label="切換為中文" title="切換為中文">EN / 中</button><button type="button" class="site-search-open" data-site-search-open aria-label="Search the whole site" aria-haspopup="dialog" aria-controls="site-search-dialog" title="Search (Ctrl or Command + K)"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/></svg><span>Search</span></button><a class="nav-contact" href="mailto:{esc(PROFILE["email"])}">Let’s talk {ARROW}</a><button class="nav-toggle" aria-expanded="false" aria-controls="nav-links" aria-label="Open navigation menu"><span></span><span></span></button></nav></header>'

def ui_icon(name):
    paths={
        'openreview':'<path d="M12 5v16"/><path d="M20.001 19A2 2 0 0 0 22 17V5a2 2 0 0 0-1.999-2L16 3.002A5 5 0 0 0 12 5a5 5 0 0 0-4-2H4a2 2 0 0 0-2 2v12a2 2 0 0 0 1.999 2H8a5 5 0 0 1 4 2 5 5 0 0 1 4-2z"/>',
        'email':'<path d="m22 7-8.991 5.727a2 2 0 0 1-2.009 0L2 7"/><rect x="2" y="4" width="20" height="16" rx="2"/>'}
    if name=='github':
        return '<svg class="ui-icon" aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/></svg>'
    return f'<svg class="ui-icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{paths[name]}</svg>'

def project_icon(category):
    paths={
        'agents':'<circle cx="6" cy="5" r="2"/><circle cx="18" cy="6" r="2"/><circle cx="12" cy="19" r="2"/><path d="m7.8 6.2 8.4-.4M7 6.8l4 10.4m6-9.4-4 9.4"/>',
        'systems':'<rect x="5" y="5" width="14" height="14" rx="2"/><path d="M9 9h6v6H9zM9 1v4m6-4v4M9 19v4m6-4v4M1 9h4m-4 6h4m14-6h4m-4 6h4"/>',
        'learning':'<path d="M3 9V5a2 2 0 0 1 2-2h4m6 0h4a2 2 0 0 1 2 2v4M3 15v4a2 2 0 0 0 2 2h4m6 0h4a2 2 0 0 0 2-2v-4"/><circle cx="12" cy="12" r="3"/>',
        'edge':'<path d="M12 22V12m0 4c-5 0-8-2-8-7V4c5 0 8 3 8 8m0 4c5 0 8-2 8-7V4c-5 0-8 3-8 8"/>',
        'vision':'<path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6-10-6-10-6Z"/><circle cx="12" cy="12" r="3"/>'}
    return f'<svg class="project-icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{paths.get(category,paths["learning"])}</svg>'

def profile_link(url,label,icon):
    rel='me noopener noreferrer' if 'openreview.net' in url else 'noopener noreferrer'
    target=' target="_blank"' if url.startswith('https:') else ''
    return f'<a class="profile-link" href="{esc(url)}"{target} rel="{rel}">{ui_icon(icon)}<span>{esc(label)}</span></a>'

def profile_links():
    return '<nav class="profile-links" aria-label="Profile links">'+profile_link(PROFILE['github'],'GitHub','github')+profile_link(PROFILE['openreview'],'OpenReview','openreview')+profile_link('mailto:'+PROFILE['email'],'Email','email')+'</nav>'

def footer():
    return f'<footer class="site-footer container"><div><a href="index.html" class="wordmark">JX<span>.</span></a><p>{esc(PROFILE["name"])}<br>{esc(PROFILE["role"])} · {esc(PROFILE["location"])}</p></div><div class="footer-right">'+profile_links()+f'<span class="footer-date">© {CURATED["updated"][:4]} · Content updated {esc(CURATED["updated"].replace("-","."))}</span></div></footer><button class="back-top" aria-label="Back to top" hidden>↑</button>'


def assistant_widget():
    return '''<aside class="assistant-widget" aria-label="Portfolio assistant">
<button class="assistant-launcher" type="button" data-assistant-launcher aria-expanded="false" aria-controls="assistant-panel"><img src="assets/img/evidence/assistant-avatar-v5-hatless.webp" alt=""><span>Assistant</span><span class="assistant-launcher-dot" aria-hidden="true"></span></button>
<section class="assistant-panel" id="assistant-panel" hidden aria-labelledby="assistant-title">
<div class="assistant-panel-head"><img src="assets/img/evidence/assistant-avatar-v5-hatless.webp" alt=""><div><strong id="assistant-title">JX Research Guide</strong><span>Papers, projects, and a little company</span></div><button type="button" data-assistant-close aria-label="Close assistant">×</button></div>
<p class="assistant-greeting">Ask about the research, or let me introduce a paper.</p>
<div class="guide-prompts"><button type="button" data-guide-prompt="hello">Meet Jie-Xin</button><button type="button" data-guide-prompt="paper">A paper</button><button type="button" data-guide-prompt="project">A project</button></div>
<form class="guide-form" data-guide-form><label class="sr-only" for="guide-question">Ask about a paper or project</label><input id="guide-question" data-guide-input type="search" maxlength="180" placeholder="Try ZELPHA, Animal RAG, hydroponics…" autocomplete="off"><button type="submit" aria-label="Ask the research guide">Ask ↗</button></form>
<div class="guide-answer" aria-live="polite" aria-atomic="true"><strong data-guide-title>Your research companion</strong><p data-guide-text>I can introduce the documented methods, projects, and publication notes on this site. Turn Voice on if you would like me to read the answer aloud.</p><a data-guide-link hidden></a><small data-guide-source></small></div>
<div class="guide-audio"><button type="button" data-guide-voice aria-pressed="false">Voice: off</button><button type="button" data-guide-stop disabled>Stop voice</button><button type="button" data-guide-tips aria-pressed="true">Auto tips: on</button></div><p class="guide-status" role="status" data-guide-state></p>
<details class="guide-site-links"><summary>Browse the site</summary><nav class="assistant-shortcuts" aria-label="Assistant quick links"><a href="index.html#research">Research & projects <span>↗</span></a><a href="projects.html">Technical work <span>↗</span></a><a href="publications.html">Publications <span>↗</span></a><a href="evidence.html">Related Materials <span>↗</span></a><a href="cv.html">Curriculum vitae <span>↗</span></a></nav></details>
<div class="assistant-companion"><span class="assistant-companion-label">SPRITE COMPANION</span><button id="assistant-toggle" type="button" aria-pressed="false">Enable Pixel Weaver Q</button><span id="assistant-state" role="status" aria-live="polite"></span></div>
<div class="companion-actions" role="group" aria-label="Companion motions"><button type="button" data-companion-action="wave">Wave</button><button type="button" data-companion-action="jump">Jump</button><button type="button" data-companion-action="think">Think</button><button type="button" data-companion-action="work">Work</button><button type="button" data-companion-action="react">React</button></div>
<p class="assistant-note" data-companion-note>Pixel Weaver Q: hover to look around, click to wave, or try the motion buttons.</p>
</section></aside>'''

def page_html(page,title,description,body,paper=None):
    canonical='https://fader2077.github.io/'+('' if page=='index' else page+'.html')
    html_lang='en'
    schema=json.dumps({'@context':'https://schema.org','@type':'Person','name':PROFILE['name'],'alternateName':PROFILE['native_name'],'url':'https://fader2077.github.io','sameAs':[PROFILE['github'],PROFILE['openreview']],'jobTitle':'Graduate Researcher'},ensure_ascii=False)
    og_image='https://fader2077.github.io/'+(share_image(paper) if paper else 'assets/img/og-preview.png')
    og_type='article' if paper else 'website'
    if paper: schema=json.dumps(paper_schema(paper),ensure_ascii=False).replace('<',chr(92)+'u003c')
    image_alt=('Research cover for '+paper['title']) if paper else 'Jie-Xin Li research and engineering portfolio'
    social=f'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:type" content="image/png"><meta property="og:image:alt" content="{esc(image_alt)}"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(description)}"><meta name="twitter:image" content="{og_image}"><meta name="twitter:image:alt" content="{esc(image_alt)}">'
    module_map=json.dumps({'imports':{'./assets/js/'+p.name:'./assets/js/'+p.name+'?v='+ASSET_REVISION for p in sorted(ROOT.glob('assets/js/*')) if p.suffix in ('.js','.mjs')}},separators=(',',':'))
    return f'''<!doctype html>
<html lang="{html_lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark light"><script>try{{if(localStorage.getItem('jx-theme')==='light')document.documentElement.dataset.theme='light'}}catch{{}}</script><title>{esc(title)} | {esc(PROFILE["name"])}</title><meta name="description" content="{esc(description)}"><link rel="canonical" href="{canonical}"><meta property="og:type" content="{og_type}"><meta property="og:locale" content="en_US"><meta property="og:title" content="{esc(title)} · {esc(PROFILE["name"])}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{og_image}"><meta name="twitter:card" content="summary_large_image">{social}<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Noto+Sans+TC:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet"><link rel="stylesheet" href="assets/css/style.css?v={ASSET_REVISION}"><link rel="stylesheet" href="assets/css/usability.css?v={ASSET_REVISION}"><link rel="stylesheet" href="assets/css/sharing.css?v={ASSET_REVISION}"><link rel="stylesheet" href="assets/css/search.css?v={ASSET_REVISION}"><link rel="stylesheet" href="assets/css/enhancements.css?v={ASSET_REVISION}"><link rel="stylesheet" href="assets/css/research-explorer.css?v={ASSET_REVISION}"><link rel="stylesheet" href="assets/css/atlas.css?v={ASSET_REVISION}"><script type="application/ld+json">{schema}</script><script type="importmap">{module_map}</script><script type="module" src="assets/js/main.js?v={ASSET_REVISION}"></script><script defer src="assets/js/i18n.js?v={ASSET_REVISION}"></script></head><body data-page="{page}">{navbar(page)}<main id="main">{body}</main>{footer()}{search_dialog()}{assistant_widget()}<details class="preview-tweaks"><summary>Display settings <span aria-hidden="true">⚙</span></summary><div><p>Page preferences</p><label><input type="checkbox" id="motion-toggle"> Reduce motion</label><label><input type="checkbox" id="compact-toggle"> Compact layout</label><label><input type="checkbox" id="click-effects-toggle" checked> Click effects</label></div></details></body></html>'''

def section_head(number,label,title,href='',link='View all'):
    return f'<div class="section-heading"><div><span class="eyebrow">{number} / {label}</span><h2>{title}</h2></div>'+ (f'<a class="text-link" href="{href}">{link} {ARROW}</a>' if href else '')+'</div>'

def project_card(p,index):
    reveal=f'<span class="project-hover-reveal"><strong>{esc(p["title"])}</strong><span>{esc(p["subtitle"])}</span><span class="project-hover-hint">Technical details and implementation notes <b aria-hidden="true">↗</b></span></span>'
    alt_media=(preview_image(p['alt_image'],'','project-media-alt') if p.get('alt_image') else '')
    media_class='project-media has-alternate' if alt_media else 'project-media'
    meta=f'<span class="project-category">{project_icon(p["category"])}<span>{esc(p["category_label"])}</span></span>'
    return f'''<article class="project-card" data-year="{esc(p['year'])}" data-category="{p['category']}" data-search="{esc(p['title']+' '+p['subtitle']+' '+' '.join(p['tags']))}"><button class="project-open" data-open="dialog-{p['id']}" aria-label="View details for {esc(p['title'])}"><div class="{media_class}">{preview_image(p['image'],p['alt'],'project-media-base')}{alt_media}<span class="project-index">{index+1:02}</span><span class="project-arrow" aria-hidden="true">↗</span>{reveal}</div><div class="project-info"><div class="project-meta">{meta}<span>{esc(p['year'])}</span></div><h3>{esc(p['title'])}</h3><p>{esc(p['subtitle'])}</p><div class="tags">{tags(p['tags'])}</div></div></button></article>'''


def project_case_study(p):
    labels = [('problem','The problem'),('contribution','My contribution'),('method','Technical approach'),('evidence','Evidence & results'),('limitations','Limitations & scope')]
    return '<div class="project-case-study">'+''.join(f'<section><h3>{label}</h3><p>{esc(p["case_study"][key])}</p></section>' for key,label in labels)+'</div>'

def project_dialog(p):
    links=repo_link(p['repo']) if p.get('repo') else '<a class="text-link" href="publications.html">Related research ↗</a>'
    for repo,label in p.get('extra_repos',[]): links+=' '+repo_link(repo,label)
    for url,label in p.get('extra_urls',[]): links+=' '+external(url,label)
    if p.get('detail_image') and p['detail_image'].endswith('-poster.webp'):
        links+=' '+external('assets/img/'+p['detail_image'],'View full research poster')
    extra=f'<figure><img src="assets/img/{p["detail_image"]}" alt="{esc(p.get("detail_alt",p["alt"]))}" width="1480" height="967" loading="lazy"><figcaption>{p.get("detail_note","Project evidence")}</figcaption></figure>' if p.get('detail_image') else ''
    for image,note in p.get('more_images',[]):
        extra+=f'<figure><img src="assets/img/{image}" alt="{esc(note)}" loading="lazy"><figcaption>{esc(note)}</figcaption></figure>'
    return f'<dialog class="project-dialog" id="dialog-{p["id"]}" aria-labelledby="title-{p["id"]}"><div class="dialog-top"><span class="eyebrow">{p["category_label"]} / {p["year"]}</span><button class="dialog-close" type="button" aria-label="Close details">×</button></div><h2 id="title-{p["id"]}">{p["title"]}</h2><p class="dialog-role">{p["role"]}</p><figure>{preview_image(p["image"],p["alt"],full_on_open=True)}<figcaption>{p["image_note"]}</figcaption></figure><p>{esc(p["subtitle"])}</p>{project_case_study(p)}<details class="project-technical-notes"><summary>Technical notes & source details</summary><ul>'+''.join(f'<li>{esc(x)}</li>' for x in p['bullets'])+f'</ul></details>{extra}{resource_bundle(p["id"],"projects",CURATED)}<div class="dialog-links">{links}</div></dialog>'

def evidence_card(item,index):
    preview=(preview_image(item['image'],item['alt']) if item.get('image') else f'<span class="evidence-metric">{esc(item.get("metric","Verified record"))}</span>')
    searchable=' '.join([item['title'],item['description'],item['category_label'],item['year']])
    copy=f'<div class="evidence-copy"><div class="project-meta"><span>{esc(item["category_label"])}</span><span>{esc(item["year"])}</span></div><h3>{esc(item["title"])}</h3><p>{esc(item["description"])}</p><span class="evidence-open">'
    if item.get('image'):
        return f'<a class="evidence-card" id="{item["id"]}" data-category="{item["category"]}" data-search="{esc(searchable)}" data-evidence-open data-image-title="{esc(item["title"])}" data-image-description="{esc(item["description"])}" data-image-alt="{esc(item["alt"])}" data-image-meta="{esc(item["category_label"])} / {esc(item["year"])}" href="assets/img/{item["image"]}" aria-haspopup="dialog" aria-label="Enlarge {esc(item["title"])}"><div class="evidence-preview">{preview}<span class="evidence-magnify" aria-hidden="true">+</span></div>{copy}Enlarge and inspect image &nearr;</span></div></a>'
    return f'<article class="evidence-card" id="{item["id"]}" data-category="{item["category"]}" data-search="{esc(searchable)}"><div class="evidence-preview">{preview}</div>{copy}Verified record</span></div></article>'

def evidence_dialog():
    return '''<dialog class="material-lightbox" id="material-lightbox" data-evidence-dialog aria-labelledby="material-dialog-title">
<div class="material-dialog-head"><div><span class="eyebrow" data-evidence-meta></span><h2 id="material-dialog-title" data-evidence-title></h2></div><button class="material-dialog-close" type="button" data-evidence-close aria-label="Close image viewer">×</button></div>
<div class="material-viewer"><img data-evidence-image alt=""></div>
<div class="material-dialog-bottom"><p data-evidence-description></p><div class="material-viewer-controls"><button type="button" data-evidence-prev aria-label="Previous image">←</button><span data-evidence-count aria-live="polite"></span><button type="button" data-evidence-next aria-label="Next image">→</button><button type="button" data-evidence-zoom aria-pressed="false">Zoom in</button><a data-evidence-original target="_blank" rel="noopener noreferrer">Open original ↗</a><a data-evidence-download download>Download image ↓</a></div></div>
</dialog>'''


def year_sort_key(value):
    text = str(value)
    years = [int(y) for y in re.findall(r'\b(?:19|20)\d{2}\b', text)]
    ongoing = bool(re.search(r'present|ongoing|current', text, re.I))
    return (ongoing, max(years, default=0))

def order_portfolio(d):
    # Stable ties preserve the existing order within the same latest year.
    for key, field in (('publications', 'year'), ('projects', 'year'), ('projects_full', 'date')):
        d[key] = sorted(d[key], key=lambda item: year_sort_key(item[field]), reverse=True)
    return d

def publication_metrics(p, detailed=False):
    journal = JOURNAL_METRICS['journals'].get(p.get('journal_key'))
    if not journal:
        return ''
    impact = journal['impact_factor']
    h = journal['h_index']
    scope = 'Submission venue metrics' if p['status'] == 'review' else 'Journal metrics'
    label = impact['label']
    if impact.get('release_year'):
        label = f'{impact["release_year"]} JCR release'
    result = f'<div class="pub-metrics" aria-label="{scope}"><a class="pub-metric" data-metric-kind="journal-impact-factor" href="{esc(impact.get("verification_url", impact["source_url"]))}" target="_blank" rel="noopener noreferrer" title="{esc(impact["note"])}"><span>Journal Impact Factor</span><strong>{impact["value"]:g}</strong><span>{esc(label)} ↗</span></a><a class="pub-metric" data-metric-kind="journal-h-index" href="{esc(h["source_url"])}" target="_blank" rel="noopener noreferrer" title="Cumulative journal h-index reported by OpenAlex; not a personal h-index."><span>Journal h-index</span><strong>{h["value"]}</strong><span>OpenAlex ↗</span></a><span class="pub-metric-date">Checked {JOURNAL_METRICS["checked_on"]}</span></div>'
    if detailed:
        note = f'{scope}. {impact["note"]} OpenAlex journal h-index: {h["value"]}, retrieved {h["as_of"]}; values depend on database coverage.'
        if p['status'] == 'review':
            note += ' This manuscript remains under review.'
        result += f'<details class="metric-source-details"><summary>Metric sources & scope</summary><p class="pub-metric-note">{esc(note)}</p></details>'
    return result


def citation_controls(p):
    if not p.get('doi'):
        return ''
    return f'<div class="citation-tools" aria-label="Citation tools"><button type="button" data-copy-citation="{p["id"]}" data-citation-format="text">Copy citation</button><button type="button" data-copy-citation="{p["id"]}" data-citation-format="bibtex">Copy BibTeX</button><a href="assets/citations/{p["id"]}.bib" download>Download .bib ↓</a><span role="status" data-citation-status></span></div>'

def publication_year_nav(records):
    years=sorted({p['year'] for p in records},reverse=True)
    return '<nav class="publication-year-nav" aria-label="Jump to publication year">'+''.join(f'<a href="#year-{year}" data-year-jump="{year}">{year}</a>' for year in years)+'</nav>'

def publication_groups(records):
    years=sorted({p['year'] for p in records},reverse=True)
    result=[]
    for year in years:
        items=[p for p in records if p['year']==year]
        result.append(f'<section class="publication-year-group" data-year-group="{year}" id="year-{year}" aria-labelledby="year-title-{year}"><h2 id="year-title-{year}">{year}<span data-year-count>{len(items)} records</span></h2>'+''.join(publication(p,interactive=True) for p in items)+'</section>')
    return ''.join(result)

def publication(p, compact=False, interactive=False):
    badge=f'<span class="status status-{p["status"]}">{STATUS[p["status"]]}</span>'
    authors=esc(p['authors']).replace('Li, J.-X.','<strong>Li, J.-X.</strong>').replace('李捷新','<strong>李捷新</strong>')
    record_link=external(p['url'],'Publisher record') if p.get('url') else (external('https://doi.org/'+p['doi'],'DOI') if p.get('doi') else '')
    title=esc(p['title'])
    if interactive:
        title=f'<button class="publication-title-button" type="button" data-open="publication-{p["id"]}" aria-haspopup="dialog" aria-controls="publication-{p["id"]}" aria-label="Read research notes for {title}">{title}<span aria-hidden="true">↗</span></button>'
    teaser=f'<p class="pub-teaser">{esc(p["overview"])}</p>' if p.get('overview') else ''
    action=f'<span class="pub-action">Click the title to read the research note <span aria-hidden="true">↗</span></span>' if interactive else ''
    searchable=' '.join([p['title'],p['authors'],p['venue'],p['topics'],p.get('overview',''),p.get('approach','')])
    return f'<article class="publication" data-category="{p["type"]}" data-year="{p["year"]}" data-status="{p["status"]}" data-search="{esc(searchable)}"><div class="pub-side"><span class="pub-year">{p["year"]}</span><span class="pub-type">{p["type"].upper()}</span></div><div class="pub-main"><div class="pub-status">{badge}</div><h3>{title}</h3>{teaser}<p class="pub-authors">{authors}</p><p class="pub-venue">{esc(p["venue"])}</p>{publication_metrics(p)}<div class="pub-bottom"><span>{esc(p["topics"])}</span>{record_link}</div><div class="paper-link-row"><a class="text-link" href="{paper_path(p)}">Open paper page {ARROW}</a></div>{citation_controls(p)}{action}</div></article>'

def publication_results(p):
    r=p.get('results')
    if not r: return ''
    heading='results-'+p['id']
    columns=''.join('<th scope="col">'+esc(x)+'</th>' for x in r['columns'])
    rows=''.join('<tr><th scope="row">'+esc(row[0])+'</th>'+''.join('<td>'+esc(str(cell))+'</td>' for cell in row[1:])+'</tr>' for row in r['rows'])
    sources=''.join(external(source['url'],source['label']) for source in r['sources'])
    return f'<section class="publication-results" aria-labelledby="{heading}"><span class="eyebrow">04 / REPORTED RESULTS</span><h3 id="{heading}">{esc(r["basis"])}</h3><p>{esc(r["summary"])}</p><p class="result-protocol"><strong>Evaluation</strong> {esc(r["protocol"])}</p><div class="results-table-scroll" role="region" aria-label="Results table; scroll horizontally if needed" tabindex="0"><table><caption class="sr-only">{esc(r["basis"])}</caption><thead><tr>{columns}</tr></thead><tbody>{rows}</tbody></table></div><p class="result-caveat"><strong>Interpretation</strong> {esc(r["caveat"])}</p><div class="result-sources">{sources}</div><p class="result-checked">Sources checked {esc(r["checked"])}</p></section>'

def explorer_mount(p):
    if p['id'] not in ('pub-1','pub-3','pub-4','pub-9'): return ''
    return f'<section class="research-explorer-mount" data-research-explorer="{p["id"]}"><noscript><p>Interactive controls require JavaScript. The sourced results table and original figure remain available below.</p></noscript></section>'

def publication_content(p, standalone=False):
    figure=''
    if p.get('image'):
        figure=f'<figure class="publication-figure">{preview_image(p["image"],p["image_alt"])}<figcaption>{esc(p["image_caption"])}</figcaption><a class="text-link" href="assets/img/{esc(p["image"])}" target="_blank" rel="noopener">View original figure {ARROW}</a></figure>'
    links=[]
    if not standalone: links.append(f'<a class="text-link" href="{paper_path(p)}">Open standalone paper page {ARROW}</a>')
    if p.get('doi'): links.append(external('https://doi.org/'+p['doi'],'View DOI record'))
    if p.get('url'): links.append(external(p['url'],'View publisher record'))
    if p.get('source_url') and p['source_url']!=p.get('url'): links.append(external(p['source_url'],'View source material'))
    link_html='<div class="dialog-links">'+''.join(links)+'</div>' if links else ''
    return f'{publication_metrics(p, detailed=True)}<div class="publication-note-grid"><section><span class="eyebrow">01 / RESEARCH QUESTION</span><p>{esc(p["overview"])}</p></section><section><span class="eyebrow">02 / APPROACH</span><p>{esc(p["approach"])}</p></section><section><span class="eyebrow">03 / WHAT THE RECORD SHOWS</span><p>{esc(p["takeaway"])}</p></section></div>{paper_details(p,preview_image)}{explorer_mount(p)}{publication_results(p)}{figure}{resource_bundle(p["id"],"publications",CURATED)}<p class="publication-source"><strong>Source basis</strong> {esc(p["source_note"])}</p>{link_html}{citation_controls(p)}'

def publication_dialog(p):
    return f'<dialog class="project-dialog publication-dialog" id="publication-{p["id"]}" aria-labelledby="publication-title-{p["id"]}"><div class="dialog-top"><span class="eyebrow">RESEARCH NOTE / {p["year"]}</span><button class="dialog-close" type="button" aria-label="Close research note">×</button></div><div class="publication-dialog-meta"><span class="status status-{p["status"]}">{STATUS[p["status"]]}</span><span>{esc(p["type"].upper())}</span></div><h2 id="publication-title-{p["id"]}">{esc(p["title"])}</h2><p class="publication-dialog-authors">{esc(p["authors"])}</p><p class="publication-dialog-venue">{esc(p["venue"])}</p>{publication_content(p)}</dialog>'

def paper_page(p):
    return f'<article class="paper-article container" aria-labelledby="paper-title"><a class="breadcrumb" href="publications.html">PUBLICATIONS / RESEARCH NOTE</a><header class="paper-header"><div class="publication-dialog-meta"><span class="status status-{p["status"]}">{STATUS[p["status"]]}</span><span>{esc(p["type"].upper())} / {p["year"]}</span></div><h1 id="paper-title">{esc(p["title"])}</h1><p class="publication-dialog-authors">{esc(p["authors"])}</p><p class="publication-dialog-venue">{esc(p["venue"])}</p></header>{publication_content(p,standalone=True)}<a class="text-link paper-back" href="publications.html">← All publications</a></article>'

def home_outcomes(d):
    projects={p['id']:p for p in d['projects']};pubs={p['id']:p for p in d['publications']}
    cards=[]
    for selected in d['home_highlights']:
        p=projects[selected['project_id']];c=p['case_study'];pub=pubs.get(selected.get('publication_id'))
        outcome=pub['takeaway'] if pub else c['evidence']
        question=pub['overview'] if pub else c['problem']
        paper_link=f'<a class="text-link" href="{paper_path(pub)}">Read the paper {ARROW}</a>' if pub else ''
        cards.append(f'<article class="outcome-card" data-home-outcome="{p["id"]}"><button type="button" class="outcome-image" data-open="dialog-{p["id"]}" aria-label="View {esc(p["title"])} details">{preview_image(p["image"],p["alt"])}</button><div class="outcome-copy"><span class="eyebrow">{esc(selected["label"])}</span><h3>{esc(p["title"])}</h3><p class="outcome-summary">{esc(selected["summary"])}</p><details class="outcome-details" data-outcome-details><summary>Question, contribution & evidence</summary><dl><div><dt>Research question</dt><dd>{esc(question)}</dd></div><div><dt>My contribution</dt><dd>{esc(c["contribution"])}</dd></div><div><dt>Outcome & evidence</dt><dd>{esc(outcome)}</dd></div><div><dt>Limitations & scope</dt><dd>{esc(c["limitations"])}</dd></div></dl></details><div class="outcome-links"><button type="button" class="text-link" data-open="dialog-{p["id"]}">Explore the work {ARROW}</button>{paper_link}</div></div></article>')
    return '<section class="section container selected-outcomes" id="selected-outcomes">'+section_head('01','THREE RESEARCH OUTCOMES','Questions, contributions, evidence')+'<div class="outcome-grid">'+''.join(cards)+'</div></section>'

def media_reel(d):
    slides=[]
    for i,r in enumerate(d['media_reel']):
        original='assets/img/'+r['image']
        image=preview_image(r['image'],r['alt'])
        slides.append(f'<figure class="reel-slide {"is-active" if i==0 else ""}" data-reel-slide'+('' if i==0 else ' hidden')+f'><a class="reel-image-link" href="{esc(original)}" data-reel-open data-image-title="{esc(r["title"])}" data-image-caption="{esc(r["caption"])}" aria-haspopup="dialog" aria-controls="reel-image-dialog">{image}<span class="reel-enlarge">View original {ARROW}</span></a><figcaption><strong>{esc(r["title"])}</strong><span>{esc(r["caption"])}</span></figcaption></figure>')
    viewer='<dialog class="reel-original-dialog" id="reel-image-dialog" data-reel-dialog aria-labelledby="reel-original-title"><div class="dialog-top"><h2 id="reel-original-title" data-reel-title>Original image</h2><button class="dialog-close" type="button" data-reel-close aria-label="Close original image">×</button></div><div class="reel-original-viewer"><img data-reel-image alt=""></div><p data-reel-caption></p><div class="reel-original-controls"><button type="button" data-reel-zoom aria-pressed="false">Zoom in</button><a data-reel-original target="_blank" rel="noopener">Open original ↗</a><a data-reel-download download>Download ↗</a></div></dialog>'
    return '<section class="section container media-reel" id="media-reel" aria-labelledby="media-reel-title"><div class="section-heading"><div><span class="eyebrow">FIELD NOTES</span><h2 id="media-reel-title">Research, systems, and life outside the lab</h2></div><div class="reel-controls"><button type="button" data-reel-prev aria-label="Previous image">←</button><span data-reel-status>01 / '+str(len(slides)).zfill(2)+'</span><button type="button" data-reel-next aria-label="Next image">→</button></div></div><div class="reel-viewport">'+''.join(slides)+'</div></section>'+viewer

def experience_card(item): return f'<article class="timeline-item"><span class="timeline-date">{esc(item["date"])}</span><div><h3>{esc(item["title"])}</h3><p class="timeline-role">{esc(item["subtitle"])}</p><p>{esc(item["bullets"][0]) if item["bullets"] else ""}</p></div></article>'

def home(d):
    counts={status:sum(item['status']==status for item in d['publications']) for status in STATUS}
    hero=f'''<section class="hero container" id="home"><div class="hero-copy"><div class="hero-identity"><img class="profile-portrait" src="assets/img/jie-xin-portrait.webp" alt="Portrait of Jie-Xin Li." width="148" height="148" fetchpriority="high"><div><div class="hero-kicker"><span class="live-dot"></span> {esc(PROFILE["role"].upper())}</div><h1>{esc(PROFILE["name"])}<span class="name-dot">.</span></h1></div></div><p class="hero-statement">{"<br>".join(esc(line) for line in PROFILE["hero_statement"])}</p><p class="hero-description">{esc(PROFILE["hero_intro"])}</p><div class="hero-actions"><a class="btn btn-primary" href="#research">Explore my work {ARROW}</a><a class="btn btn-outline" href="cv.html">View CV {ARROW}</a></div>{profile_links()}<div class="hero-location"><span>{esc(PROFILE["location"].upper())} / {esc(PROFILE["lab"].upper())}</span><span>EXPECTED GRADUATION {esc(PROFILE["expected_graduation"])}</span></div></div><figure class="hero-visual chart-rotator" data-chart-rotator data-interval="6000" aria-label="Research charts that change every six seconds"><div class="visual-topline"><span>RESEARCH SIGNALS / FIGURE ROTATION</span><span data-chart-count>01 / 03</span></div><div class="chart-stage" data-chart-stage aria-live="off"><div class="chart-slide is-active" data-chart-slide data-title="ZELPHA: Robust accuracy" data-note="Five-backbone results from the public research repository">{preview_image('zelpha-robust-accuracy.png','Grouped bar chart comparing vanilla and ZELPHA robust accuracy across five backbones.',loading='eager')}</div><div class="chart-slide" data-chart-slide hidden data-title="Traffic forecasting: Baselines" data-note="MHTR-DGWN repository baseline comparison"><img src="assets/img/traffic-baseline-results.svg" alt="Traffic forecasting baseline comparison from the MHTR-DGWN experiment." width="960" height="560" loading="lazy"></div><div class="chart-slide" data-chart-slide hidden data-title="Microgrid: Data trace" data-note="Smart microgrid prototype data flow"><img src="assets/img/microgrid-data-trace.svg" alt="Data trace from the smart microgrid prototype." width="960" height="560" loading="lazy"></div></div><div class="chart-caption"><div><strong data-chart-title>ZELPHA: Robust accuracy</strong><span data-chart-note>Five-backbone results from the public research repository</span></div><div class="chart-controls"><button type="button" data-chart-prev aria-label="Previous chart"><span aria-hidden="true">&larr;</span></button><button type="button" data-chart-toggle aria-pressed="false" aria-label="Pause chart rotation">Pause</button><button type="button" data-chart-next aria-label="Next chart"><span aria-hidden="true">&rarr;</span></button></div></div><div class="chart-progress" aria-hidden="true"><span data-chart-progress></span></div><figcaption><span>Repository and prototype figures</span><span>Changes every 6 seconds</span></figcaption></figure></section>'''
    hero_switch='<div class="hero-visual-switch" role="group" aria-label="Homepage research visual"><button type="button" data-hero-mode="figures" aria-pressed="true">Figures</button><button type="button" data-hero-mode="atlas" aria-pressed="false">Atlas</button></div>'
    hero=hero.replace('<figure class="hero-visual chart-rotator"',f'<div class="hero-visual-stack">{hero_switch}<div data-hero-panel="figures"><figure class="hero-visual chart-rotator"',1)
    atlas_preview='<section class="hero-atlas-preview" data-hero-panel="atlas" data-atlas-home-preview hidden><div data-atlas-root data-atlas-module-ready="true" data-atlas-data="assets/data/atlas.json"><div class="hero-atlas-scene" data-atlas-scene><img src="assets/img/atlas/atlas-poster.webp" width="1400" height="900" alt="Preview of the Research Evidence Atlas." loading="lazy"></div><div class="hero-atlas-copy"><span class="eyebrow">63 NODES / 32 VERIFIED LINKS</span><h2>Follow the evidence behind the work.</h2><p>Publications, systems, results, code, and supporting records share one explorable map.</p><a class="btn btn-primary" href="atlas.html">Open the full Atlas '+ARROW+'</a><p role="status" data-atlas-status>The complete semantic Atlas is ready to explore.</p></div></div></section>'
    hero=hero.replace('</figure></section>','</figure></div>'+atlas_preview+'</div></section>',1)
    summary='<div class="research-strip container"><div class="research-strip-label"><span class="eyebrow">CURRENT FOCUS</span><p>'+esc(PROFILE['current_focus'])+'</p></div><div class="research-counts">'+''.join(f'<div><strong>{counts[status]:02}</strong><span>{STATUS[status]}</span></div>' for status in STATUS)+'</div></div>'
    reel=media_reel(d)
    works='<section class="section container" id="research">'+section_head('02','SELECTED WORK','Research and engineering projects','projects.html','All projects')+'<div class="project-grid">'+''.join(project_card(item,index) for index,item in enumerate(d['projects'][:8]))+'</div></section>'
    focus='''<section class="section focus-section container" id="about">'''+section_head('03','RESEARCH APPROACH','From evidence to usable AI')+'''<div class="focus-layout"><p class="focus-intro">'''+esc(PROFILE['research_intro'])+'''</p><div class="focus-list"><article><span>01</span><div><h3>Evidence-grounded reasoning</h3><p>Combine hybrid retrieval, knowledge graphs, and evidence selection so multi-hop answers remain traceable.</p></div></article><article><span>02</span><div><h3>Verification and failure analysis</h3><p>Use answer checks, ablations, and failure audits to locate retrieval, grounding, and generation bottlenecks.</p></div></article><article><span>03</span><div><h3>Reproducible systems</h3><p>Connect research ideas to observable software, documented data flows, and repeatable experiments.</p></div></article></div></div></section>'''
    education=education_cards(d)
    exp='<section class="section container" id="experience">'+section_head('05','EXPERIENCE','Research and industry experience','cv.html','Full experience')+'<div class="timeline">'+''.join(experience_card(item) for item in [d['experience'][0],d['experience'][1],d['experience'][3]])+'</div></section>'
    pubs='<section class="section container" id="publications">'+section_head('06','PUBLICATIONS','Recent research contributions','publications.html','All publications')+'<div class="publications-list">'+''.join(publication(p,True) for p in [item for item in d['publications'] if item['status'] != 'review'][:3])+'</div></section>'
    awards='''<section class="section container" id="awards">'''+section_head('07','RECOGNITION','Awards and research recognition','evidence.html','Related Materials')+'''<div class="awards-grid"><article class="award-card"><img src="assets/img/nycu-award.webp" alt="NYCU Outstanding Student Award certificate excerpt." width="560" height="320" loading="lazy"><div><span class="eyebrow">2026 / NYCU</span><h3>Outstanding Student Award</h3><p>Official award record - personal identifiers redacted</p></div></article><article class="award-card"><img src="assets/img/itaoi-award.webp" alt="ITAOI 2025 Honorable Mention Paper Award certificate excerpt." width="560" height="320" loading="lazy"><div><span class="eyebrow">2025 / ITAOI</span><h3>Honorable Mention Paper Award</h3><p>Ocular disease image classification</p></div></article><article class="award-card"><img src="assets/img/evidence/app-competition-2024.jpg" alt="Nursing and health app competition award certificate excerpt." width="560" height="320" loading="lazy"><div><span class="eyebrow">2024 / NTTU</span><h3>Health App Design Competition</h3><p>Excellence / Best Programming / Best UI</p></div></article></div><p class="awards-other">Additional records include three NTTU Book Awards, conference contributions and a Kaggle top-86 finish. Browse the redacted documents in Related Materials.</p></section>'''
    contact=f'<section class="contact-section container" id="contact"><span class="eyebrow">LET&#39;S CONNECT</span><div class="contact-layout"><h2>Let&#39;s discuss the next<br>research or engineering problem.</h2><div><p>For research conversations, AI and ML systems, or collaboration, feel free to get in touch.</p><a class="contact-email" href="mailto:{esc(PROFILE["email"])}">{esc(PROFILE["email"])} {ARROW}</a>'+external(PROFILE['github'],'Find me on GitHub')+'</div></div></section>'

    return decorate_home(hero+summary+home_reader()+home_outcomes(d)+reel+works+focus+education+exp+pubs+awards+contact)+''.join(project_dialog(item) for item in d['projects'])

def filters(kind):
    if kind=='projects':
        choices=[('all','All work'),('agents','Agentic AI'),('systems','AI Systems'),('learning','Machine Learning'),('vision','Computer Vision'),('edge','AIoT & Edge')]
        label='Project categories'
    elif kind=='evidence':
        choices=[('all','All'),('awards','Awards'),('research','Research'),('academic','Academic record'),('events','Training & events')]
        label='Related material categories'
    else:
        return '<div class="publication-controls"><label>Status<select data-filter-select="status"><option value="all">All statuses</option><option value="published">Published</option><option value="accepted">Accepted</option><option value="conference">Conference contribution</option><option value="review">Under review</option></select></label><label>Year<select data-filter-select="year"><option value="all">All years</option><option>2026</option><option>2025</option><option>2024</option></select></label><label>Type<select data-filter-select="category"><option value="all">All types</option><option value="journal">Journal</option><option value="conference">Conference / Poster</option></select></label></div>'
    buttons=''.join(f'<button class="filter-btn {"selected" if value=="all" else ""}" data-filter="{value}" aria-pressed="{"true" if value=="all" else "false"}">{text}</button>' for value,text in choices)
    return f'<div class="filter-bar" data-filter-group="category" role="group" aria-label="{label}">{buttons}</div>'

def projects_page(d):
    head='<section class="page-intro container"><a class="breadcrumb" href="index.html">HOME / PROJECTS</a><span class="eyebrow">RESEARCH & ENGINEERING</span><h1>Projects<span class="name-dot">.</span></h1><p>From multi-hop reasoning and scientific video generation to edge systems, I build reproducible work around concrete research and engineering problems.</p><p class="source-note">Newest first. Multi-year projects are ordered by their latest year; ongoing work appears first.</p></section>'
    main='<section class="container section page-work" data-filter-scope>'+filters('projects')+'<div class="search-row"><label class="search-field"><span>Search projects</span><input type="search" placeholder="Search projects, tools, topics..." aria-label="Search projects" data-filter-search></label><span class="result-count" role="status" aria-live="polite">'+str(len(d['projects']))+' projects</span></div><div class="project-grid">'+''.join(project_card(item,index) for index,item in enumerate(d['projects']))+'</div><p class="empty-state" hidden>No matching projects. Try another search term or category.</p></section>'
    repo_map=[('SpatialInsight','SpatialInsight-NeRF-LLM-'),('EcoGrid','EcoGrid-AuditPredict-'),('Fruit Recognition','Fruit-price-calculator-based-on-kv260')]
    archive=[]
    for item in d['projects_full']:
        title=item['title']
        repo=next((slug for key,slug in repo_map if key.lower() in title.lower()),None)
        links=repo_link(repo,'GitHub source') if repo else ''
        archive.append(f'<details data-project-year="{esc(item["date"])}"><summary><span>{esc(title)}</span><span>{esc(item["date"])} +</span></summary><ul>'+''.join(f'<li>{esc(bullet)}</li>' for bullet in item['bullets'])+'</ul>'+ (f'<p class="archive-description">{esc(item["description"])}</p>' if item.get('description') else '')+(f'<div class="archive-source">{links}</div>' if links else '')+'</details>')
    repo_rows=[('SpatialInsight - 3D spatial reasoning','COLMAP/Nerfstudio, 3D Gaussian Splatting/LERF, CLIP, and local LLaVA; requires a GPU, datasets, and model services.','SpatialInsight-NeRF-LLM-'),('EcoGrid Audit Predict','XGBoost, LightGBM, Prophet, and Transformer forecasting with MILP time-of-use optimization.','EcoGrid-AuditPredict-'),('Edge AI fruit recognition','YOLO vision, INT8 quantization, and deployment on Xilinx Vitis AI/KV260.','Fruit-price-calculator-based-on-kv260'),('Feature-map constraint learning','CNN/SE-ResNet models with cosine-similarity constraints; experiments cover CIFAR-10, Caltech-101, and Flowers-102.','DueHeadNet-FMCE'),('Adaptive edge-AI drone','Kria KV260, PetaLinux, DPU B4096, and VGG16 for aerial pollution-image classification.','An-intelligent-drone-system-design-with-edge-AI-and-adaptability')]
    repo_cards=''.join(f'<article class="repo-trail-card"><span class="eyebrow">PUBLIC GITHUB</span><h3>{esc(title)}</h3><p>{esc(note)}</p>{repo_link(repo,"Open repository")}</article>' for title,note,repo in repo_rows)
    more='<section class="section container">'+section_head('MORE','PROJECT ARCHIVE','Additional research and engineering')+'<div class="project-archive">'+''.join(archive)+'</div><p class="source-note">This page highlights public repositories relevant to research and engineering experience. Private repositories and material containing personal data are omitted. Some model and hardware dependencies were not started in this local preview.</p><div class="repo-trail-heading"><span class="eyebrow">CURATED PUBLIC REPOSITORIES</span><h2>Further engineering work on GitHub</h2><p>Summaries are based on public READMEs, repository figures, and source structure. Unless explicitly stated, a local preview does not imply that every service was started.</p></div><div class="repo-trail-grid">'+repo_cards+'</div></section>'
    return head+main+more+''.join(project_dialog(item) for item in d['projects'])

def publications_page(d):
    count={s:sum(p['status']==s for p in d['publications']) for s in STATUS}
    head='<section class="page-intro container"><a class="breadcrumb" href="index.html">HOME / PUBLICATIONS</a><span class="eyebrow">PUBLISHED WORK / CONFERENCE CONTRIBUTIONS / MANUSCRIPTS</span><h1>Publications<span class="name-dot">.</span></h1><p>Journal articles, conference contributions, and active manuscripts are separated by the status supported by the available record.</p><div class="publication-stats">'+''.join(f'<div><strong>{count[s]:02}</strong><span>{STATUS[s]}</span></div>' for s in STATUS)+'</div><details class="publication-source-policy"><summary>About publication status & metrics</summary><p class="source-note">Records with verified publisher pages or DOIs are marked Published. Conference entries without a verified DOI are listed as conference contributions; submitted manuscripts remain Under review.</p><p class="source-note">Newest first by publication year; conference editions remain in the venue text. Journal Impact Factors retain the source’s year or release label; “Publisher figure” means no metric year is stated. Journal h-index uses OpenAlex, checked 2026-10-16. These describe venues; submission status remains as shown.</p></details></section>'
    body='<section class="section container publication-section" data-filter-scope>'+publication_year_nav(d['publications'])+filters('publications')+'<div class="search-row"><label class="search-field"><span>Search publications</span><input type="search" placeholder="Search title, author, or venue" aria-label="Search publications" data-filter-search></label><span class="result-count" role="status" aria-live="polite">'+str(len(d['publications']))+' records</span></div><div class="publications-list">'+publication_groups(d['publications'])+'</div><p class="empty-state" hidden>No matching records. Adjust the year, status, or search term.</p></section>'
    return head+body+''.join(publication_dialog(p) for p in d['publications'])

def evidence_page():
    records = EVIDENCE
    head=f'<section class="page-intro container"><a class="breadcrumb" href="index.html">HOME / RELATED MATERIALS</a><span class="eyebrow">AWARDS / RESEARCH / ACADEMIC RECORD</span><h1>Related Materials<span class="name-dot">.</span></h1><p>A curated set of awards, conference records, academic results, and credentials. Personal identifiers, contact details, validation codes, and QR codes are redacted from the excerpts.</p><div class="evidence-summary"><strong>{len(records)}</strong><span>verified records and excerpts</span><a class="text-link" href="publications.html">Browse publications {ARROW}</a></div></section>'
    cards=''.join(evidence_card(item,index) for index,item in enumerate(records))
    body='<section class="container section page-work evidence-section" data-filter-scope data-count-label="items">'+filters('evidence')+'<div class="search-row"><label class="search-field"><span>Search materials</span><input type="search" placeholder="Awards, conferences, records" aria-label="Search related materials" data-filter-search></label><span class="result-count" role="status" aria-live="polite">'+str(len(records))+' items</span></div><div class="evidence-grid">'+cards+'</div><p class="empty-state" hidden>No matching records. Try another category or search term.</p></section><section class="container evidence-privacy"><span class="eyebrow">SOURCE & PRIVACY</span><p>Only cropped or redacted excerpts are shown. Full transcripts, identification documents, private email headers, and unredacted certificates are kept out of this gallery. Credential expiry dates are shown as stated on the source record.</p></section>'
    return head+body+evidence_dialog()

def cv_page(d):
    def blocks(items):
        return ''.join(f'<article class="cv-entry"><div class="cv-entry-heading"><h3>{esc(item["title"])}</h3><span>{esc(item["date"])}</span></div>'+ (f'<p class="cv-entry-subtitle">{esc(item["subtitle"])}</p>' if item['subtitle'] else '')+'<ul>'+''.join(f'<li>{esc(bullet)}</li>' for bullet in item['bullets'])+'</ul>'+ (f'<p class="cv-description">{esc(item["description"])}</p>' if item.get('description') else '')+'</article>' for item in items)
    header=f'<section class="page-intro container cv-intro"><a class="breadcrumb" href="index.html">HOME / CV</a><div class="cv-title-row"><div><span class="eyebrow">CURRICULUM VITAE</span><h1>{esc(PROFILE["name"])}<span class="name-dot">.</span></h1><p>{esc(PROFILE["role"])}</p></div><button class="btn btn-primary" data-print>Print / Save PDF &nearr;</button></div><div class="cv-contacts"><a href="mailto:{esc(PROFILE["email"])}">{esc(PROFILE["email"])}</a>'+external(PROFILE['github'],esc(PROFILE['github'].removeprefix('https://')))+'<span>'+esc(PROFILE['location'])+' / Expected graduation '+esc(PROFILE['expected_graduation'])+'</span></div></section>'
    sections='<section class="container cv-body"><div class="cv-summary"><h2>Profile</h2><p>'+esc(PROFILE['cv_summary'])+'</p></div><section><h2>Education</h2>'+blocks(education_cv_records(d))+'</section><section><h2>Experience</h2>'+blocks(d['experience'])+'</section><section><h2>Technical Skills</h2><dl class="cv-skills">'+''.join(f'<div><dt>{esc(skill["name"])}</dt><dd>{esc(skill["items"])}</dd></div>' for skill in d['skills'])+'</dl></section><section><h2>Projects</h2>'+''.join(f'<div class="cv-group"><h3 class="cv-group-title">{esc(c)}</h3>'+blocks([p for p in d['projects_full'] if p.get('category')==c])+'</div>' for c in ('LLM & Agentic AI','Deep Learning & Computer Vision','AIoT & Edge AI','Software & Data Systems'))+'</section><section><h2>Awards & Scholarships</h2>'+blocks(d['awards'])+'</section><section><h2>Publications & Manuscripts</h2>'+''.join(publication(item) for item in d['publications'])+'</section><p class="source-note">Updated '+esc(d['updated'])+'. Records and status labels reflect the available source material.</p></section>'
    development='<section class="container cv-body"><section><h2>Professional Development</h2>'+blocks(d.get('development',[]))+'</section></section>'
    return header+sections+development

def main():
    if not DATA.exists() or '--import-resume' in sys.argv:
        d=import_resume(); DATA.parent.mkdir(parents=True,exist_ok=True); DATA.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
    else:
        d=json.loads(DATA.read_text(encoding='utf-8'))

    d = order_portfolio(d)
    atlas = write_atlas_data(d)
    from build_citations import build_citations
    build_citations(d['publications'])
    build_search_index(d)
    for name,title,desc,body in [
        ('index','AI Researcher & Engineer','Trustworthy AI, Agentic GraphRAG, evidence-grounded reasoning, and inspectable research systems.',home(d)),
        ('atlas','Research Evidence Atlas','Explore publications, projects, results, code, and supporting records through one source-auditable map.',atlas_page(d,atlas)),
        ('search','Search','Search publications, projects and related materials.',search_page(d)),
        ('projects','Projects','GraphRAG, scientific storytelling, AIoT, animal-medicine RAG, and reproducible machine-learning systems.',projects_page(d)),
        ('publications','Publications','Published research, conference contributions, accepted work, and active manuscripts.',publications_page(d)),
        ('cv','Curriculum Vitae','Jie-Xin Li education, research and engineering experience, technical skills, and scholarly work.',cv_page(d)),
        ('evidence','Related Materials','Awards, conference presentations, academic records, and credentials.',evidence_page()),
        ('404','Page not found','This page could not be found.','<section class="page-intro container error-page"><span class="eyebrow">404 / PAGE NOT FOUND</span><h1>This page is<br>not available.</h1><p>The address may have changed. Continue exploring from the homepage.</p><a class="btn btn-primary" href="index.html">Back to home &nearr;</a></section>')]:
        (ROOT/(name+'.html')).write_text(page_html(name,title,desc,body),encoding='utf-8')
    paper_routes=[paper_path(p) for p in d['publications']]
    if len(paper_routes)!=len(set(paper_routes)):raise ValueError('Duplicate paper slugs')
    for p in d['publications']:
        (ROOT/paper_path(p)).write_text(page_html(paper_path(p)[:-5],p['title'],p['overview'],paper_page(p),paper=p),encoding='utf-8')
    from build_share_cards import main as prepare_share_cards
    prepare_share_cards()
    (ROOT/'components/navbar.html').write_text(navbar(''),encoding='utf-8')
    (ROOT/'components/footer.html').write_text(footer(),encoding='utf-8')
    sitemap=['https://fader2077.github.io/','https://fader2077.github.io/atlas.html','https://fader2077.github.io/projects.html','https://fader2077.github.io/publications.html','https://fader2077.github.io/evidence.html','https://fader2077.github.io/cv.html','https://fader2077.github.io/search.html']
    sitemap += ['https://fader2077.github.io/'+path for path in paper_routes]
    (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{u}</loc></url>' for u in sitemap)+'</urlset>\n',encoding='utf-8')
    print(f'Built 8 index pages + {len(paper_routes)} paper pages · {len(d["projects"])} projects · {len(d["publications"])} research records · {len(EVIDENCE)} evidence records · {len(atlas["nodes"])} Atlas nodes')

if __name__=='__main__': main()
