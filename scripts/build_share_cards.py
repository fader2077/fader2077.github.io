"""Prepare deterministic HTML covers; render them with render_share_cards.mjs."""
from pathlib import Path
from html import escape as esc
import hashlib,json
from paper_sharing import STATUS,paper_path,share_image
ROOT=Path(__file__).resolve().parents[1]
STYLE='''*{box-sizing:border-box}html,body{margin:0;width:1200px;height:630px;overflow:hidden}body{background:#020617;color:#f1f5f9;font-family:Arial,"Microsoft JhengHei",sans-serif;padding:44px 52px;display:flex;flex-direction:column}.brand{display:flex;align-items:center;gap:20px;font-size:35px;font-weight:800;letter-spacing:-2px;height:46px}.brand span{color:#818cf8}.brand small{font-size:13px;letter-spacing:3px;color:#9caac2;font-weight:400}.cover-main{display:grid;grid-template-columns:minmax(0,1.7fr) minmax(0,1fr);gap:42px;flex:1;min-height:0;padding-top:25px}.cover-copy{display:flex;flex-direction:column;justify-content:center;min-width:0}.status{color:#a5b4fc;font-size:14px;font-weight:700;letter-spacing:1.4px;text-transform:uppercase}h1{font-size:40px;line-height:1.14;letter-spacing:-1px;margin:16px 0 18px;overflow-wrap:anywhere}h1.long{font-size:36px}.abstract{font-size:19px;line-height:1.5;color:#b8c3d6;margin:0}.cover-image{display:flex;flex-direction:column;justify-content:center;min-width:0}.cover-image img{width:100%;height:322px;object-fit:contain;border:1px solid #33405a;border-radius:14px;background:#f4f5f7}.cover-image.profile{align-items:center}.cover-image.profile img{object-fit:contain;background:#10182d;width:174px;height:174px;border-radius:50%}.cover-image.profile .image-note{text-align:center}.image-note{font-size:13px;line-height:1.5;color:#9caac2;margin:12px 0 0}.cover-footer{display:flex;align-items:center;justify-content:space-between;border-top:1px solid #263249;padding-top:17px;margin-top:22px;color:#9caac2;font-size:13px;letter-spacing:1px;height:40px}.cover-footer span:first-child{max-width:830px;overflow-wrap:anywhere}'''
def expected_cover(p, root=ROOT):
    """Return exact cover HTML and cache spec without writing any artifacts."""
    source=p.get('image') or 'jie-xin-portrait.webp'
    profile=not p.get('image')
    note='Profile cover · no paper figure available.' if profile else 'Documented figure · '+p.get('image_caption',p['title'])
    label=STATUS[p['status']]+' · '+str(p['year'])+' · '+p['type']
    footer=p.get('doi') or p['venue']
    html=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{esc(p['title'])}</title><style>{STYLE}</style></head><body><div class="brand">JX<span>.</span><small>JIE-XIN LI / RESEARCH</small></div><div class="cover-main"><div class="cover-copy"><div class="status">{esc(label)}</div><h1 class="{'long' if len(p['title'])>140 else ''}">{esc(p['title'])}</h1><p class="abstract">{esc(p['overview'])}</p></div><div class="cover-image {'profile' if profile else ''}"><img src="/assets/img/{esc(source)}" alt="{esc(p.get('image_alt','Portrait of Jie-Xin Li.'))}"><p class="image-note">{esc(note)}</p></div></div><div class="cover-footer"><span>{esc(footer)}</span><span>fader2077.github.io</span></div></body></html>'''
    digest=hashlib.sha256(html.encode()+(Path(root)/'assets/img'/source).read_bytes()).hexdigest()
    spec={'id':p['id'],'source':'.preview/share-cards/'+p['id']+'.html','output':share_image(p),'sha256':digest,'paper':paper_path(p)}
    return html,spec

def main():
    data=json.loads((ROOT/'assets/data/portfolio.json').read_text(encoding='utf-8'))
    folder=ROOT/'.preview/share-cards';folder.mkdir(parents=True,exist_ok=True)
    manifest=[]
    for p in data['publications']:
        html,spec=expected_cover(p)
        (ROOT/spec['source']).write_text(html,encoding='utf-8')
        manifest.append(spec)
    (folder/'index.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(f'Prepared {len(manifest)} paper share covers.')
if __name__=='__main__':main()
