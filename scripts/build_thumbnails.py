"""Build responsive previews; full evidence files and animated assets stay unchanged."""
from pathlib import Path
import hashlib, json
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
IMAGE_ROOT = ROOT/'assets/img'
MANIFEST = ROOT/'assets/data/image-variants.json'

def main():
    data = json.loads((ROOT/'assets/data/portfolio.json').read_text(encoding='utf-8'))
    sources = {p[k] for p in data['projects'] for k in ('image','alt_image') if p.get(k)}
    sources |= {r['image'] for r in data['related_materials'] if r.get('image')}
    sources |= {r['image'] for r in data.get('media_reel', [])}
    sources |= {p['image'] for p in data['publications'] if p.get('image')}
    details=ROOT/'assets/data/paper-details.json'
    if details.exists():
        sources |= {f['image'] for p in json.loads(details.read_text(encoding='utf-8'))['papers'].values() for f in p.get('figures',[])}
    # These original figures also appear in the homepage reel and hero.
    sources |= {'zelpha-robust-accuracy.png','storytelling-real-ui.png','aimooc-real-ui.png'}
    previous = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    manifest = {}
    output = IMAGE_ROOT/'thumbs'; output.mkdir(exist_ok=True)
    for source in sorted(sources):
        original = IMAGE_ROOT/source
        if original.suffix.lower() not in {'.png','.jpg','.jpeg','.webp'}:
            continue
        digest = hashlib.sha256(original.read_bytes()).hexdigest()
        cached = previous.get(source)
        if cached and len({v['width'] for v in cached['variants']}) == len(cached['variants']) and cached['sha256'] == digest and all((IMAGE_ROOT/v['path']).is_file() for v in cached['variants']):
            manifest[source] = cached; continue
        with Image.open(original) as image:
            if getattr(image,'is_animated',False):
                continue
            image = ImageOps.exif_transpose(image)
            image = image.convert('RGBA' if 'A' in image.getbands() else 'RGB')
            variants = []
            for maximum in (480,960):
                preview = image.copy(); preview.thumbnail((maximum,maximum*4),Image.Resampling.LANCZOS)
                if any(v['width'] == preview.width for v in variants):
                    continue
                relative = f'thumbs/{original.stem}-{digest[:10]}-{maximum}.webp'
                preview.save(IMAGE_ROOT/relative,'WEBP',quality=82,method=6)
                variants.append({'path':relative,'width':preview.width,'height':preview.height,'bytes':(IMAGE_ROOT/relative).stat().st_size})
            manifest[source] = {'sha256':digest,'width':image.width,'height':image.height,'original_bytes':original.stat().st_size,'variants':variants}
    MANIFEST.write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(f'Built responsive previews for {len(manifest)} images; originals untouched.')

if __name__=='__main__': main()
