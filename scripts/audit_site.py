"""Read-only local integrity checks, with explicitly optional public HTTP checks."""
from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
from html.parser import HTMLParser
import ipaddress
import json
import math
from pathlib import Path
import re
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urljoin, urlsplit, urlunsplit
from urllib.request import Request, HTTPRedirectHandler, build_opener
from PIL import Image

from build_share_cards import expected_cover
from paper_sharing import SITE, paper_path
import portfolio_extensions

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.ids = Counter()
        self.references = []
        self.missing_alt = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        relations = set(values.get('rel', '').lower().split())
        connection_hint = tag == 'link' and bool(relations) and relations.issubset({'preconnect', 'dns-prefetch'})
        if 'id' in values:
            self.ids[values['id']] += 1
        if tag == 'img' and 'alt' not in values:
            self.missing_alt.append(self.getpos()[0])
        for attr in ('href', 'src', 'poster', 'data-full-src'):
            if attr == 'href' and connection_hint:
                continue
            if values.get(attr):
                self.references.append((values[attr], attr, self.getpos()[0]))
        if tag == 'object' and values.get('data'):
            self.references.append((values['data'], 'data', self.getpos()[0]))
        # Generated responsive image sets contain ordinary URLs and w/x widths.
        # Embedded data images have no local file to verify.
        srcset = values.get('srcset', '')
        if srcset and not srcset.lstrip().startswith('data:'):
            for candidate in srcset.split(','):
                parts = candidate.strip().split()
                if parts:
                    self.references.append((parts[0], 'srcset', self.getpos()[0]))


def result(kind, status, url, basis, **details):
    return {'kind': kind, 'status': status, 'url': str(url), 'basis': basis, **details}


def expected_citation(record):
    """Derive the complete citation contract from the curated canonical record."""
    structured = record.get('citation_authors')
    if structured:
        author = ' and '.join(item['family']+', '+item['given'] for item in structured)
    else:
        names = re.findall(r'([A-Za-z][A-Za-z-]*),\s*([A-Z][A-Za-z.\-]*\.)(?=,|$)', record['authors'])
        if not names:
            raise ValueError('Structured citation authors are missing')
        author = ' and '.join(f'{family}, {given}' for family, given in names)
    kind = 'article' if record['type'] == 'journal' else 'inproceedings'
    venue_key = 'journal' if kind == 'article' else 'booktitle'
    fields = {
        'title': record['title'], 'author': author, 'year': str(record['year']),
        venue_key: record['venue'].split(',')[0].rstrip('.'), 'doi': record['doi'],
        'url': record.get('url') or 'https://doi.org/'+record['doi'],
    }
    fields.update({key: value for key, value in record.get('citation_fields', {}).items() if key in ('volume', 'number', 'pages', 'note')})
    def escape(value):
        return value.replace('\\', r'\textbackslash{}').replace('&', r'\&').replace('%', r'\%')
    bibtex = '@'+kind+'{Li'+str(record['year'])+record['id'].replace('-', '')+',\n'+',\n'.join('  '+key+' = {'+escape(value)+'}' for key, value in fields.items())+'\n}\n'
    return {
        'text': f'{record["authors"]} ({record["year"]}). {record["title"]}. {record["venue"]} https://doi.org/{record["doi"]}',
        'bibtex': bibtex, 'download': 'assets/citations/'+record['id']+'.bib',
    }


def audit_local(root=ROOT):
    """Inspect files without calling generators or changing artifacts."""
    root = Path(root).resolve()
    checks = []
    pages = {}
    def load_json(relative, shape=dict):
        try:
            value = json.loads((root/relative).read_text(encoding='utf-8'))
            if not isinstance(value, shape):
                raise ValueError('Expected a JSON '+shape.__name__+' at the top level')
            return value
        except (OSError, ValueError) as error:
            checks.append(result('json', 'error', relative, 'Required JSON is missing or invalid: '+str(error)))
            return shape()
    def parse_page(path):
        if path not in pages:
            pages[path] = Page(path.read_text(encoding='utf-8'))
        return pages[path]
    def reference(value, origin, attribute='href', line=None):
        url = urlsplit(value)
        site = urlsplit(SITE)
        if url.scheme in ('http', 'https') or url.netloc:
            if url.netloc.lower() != site.netloc.lower():
                return
            target = root/unquote(url.path.lstrip('/'))
        elif url.scheme:
            return
        elif not url.path:
            target = origin
        else:
            target = root/unquote(url.path.lstrip('/')) if url.path.startswith('/') else origin.parent/unquote(url.path)
        target = target.resolve()
        try:
            target.relative_to(root)
        except ValueError:
            checks.append(result('local_reference', 'error', value, 'Reference escapes the site directory.', page=origin.name, attribute=attribute, line=line))
            return
        if target.is_dir():
            target = target/'index.html'
        if not target.is_file():
            checks.append(result('local_reference', 'error', value, 'Referenced local file does not exist.', page=origin.name, attribute=attribute, line=line))
            return
        if url.fragment and target.suffix.lower() in ('.html', '.htm', '.svg'):
            fragment = unquote(url.fragment).split(':~:text=', 1)[0]
            if fragment and fragment not in parse_page(target).ids:
                checks.append(result('fragment', 'error', value, 'Referenced fragment ID is absent.', page=origin.name, line=line))

    files = sorted(root.glob('*.html'))
    reference_count = 0
    for path in files:
        try:
            page = parse_page(path)
        except (OSError, ValueError) as error:
            checks.append(result('html', 'error', path.name, 'Cannot parse HTML: '+str(error)))
            continue
        for identity, count in page.ids.items():
            if count > 1:
                checks.append(result('duplicate_id', 'error', path.name+'#'+str(identity), f'ID occurs {count} times in this page.'))
        for line in page.missing_alt:
            checks.append(result('image_alt', 'error', path.name, 'Image has no alt attribute; decorative images need alt="".', line=line))
        for value, attribute, line in page.references:
            reference_count += 1
            reference(value, path, attribute, line)
    checks.append(result('markup_scan', 'pass', '.', f'Inspected {len(files)} root HTML pages and {reference_count} references; errors are listed separately.'))
    if not files:
        checks.append(result('html', 'error', '.', 'No root HTML pages were found.'))

    canonical = load_json('assets/data/portfolio.json')
    publications = canonical.get('publications', [])
    doi_records = {record['id']: record for record in publications if record.get('doi')}
    citations = load_json('assets/data/citations.json')
    if set(citations) != set(doi_records):
        checks.append(result('citation_metadata', 'error', 'assets/data/citations.json', 'Citation IDs do not match the canonical DOI-bearing publications.', expected=sorted(doi_records), actual=sorted(citations)))
    for identity, record in doi_records.items():
        try:
            expected = expected_citation(record)
        except (KeyError, TypeError, ValueError) as error:
            checks.append(result('citation_metadata', 'error', identity, 'Canonical citation fields are invalid: '+str(error)))
            continue
        current = citations.get(identity, {})
        if current != expected:
            checks.append(result('citation_metadata', 'error', identity, 'Citation JSON differs from canonical title/authors/year/venue/DOI or BibTeX fields.'))
        try:
            actual_bib = (root/expected['download']).read_text(encoding='utf-8')
            if actual_bib != expected['bibtex']:
                raise ValueError('downloaded BibTeX differs from canonical fields')
            checks.append(result('citation_download', 'pass', expected['download'], 'Citation text, metadata and downloaded BibTeX checked.', sha256=hashlib.sha256(actual_bib.encode()).hexdigest()))
        except (OSError, ValueError) as error:
            checks.append(result('citation_download', 'error', expected['download'], str(error)))

    sources = load_json('assets/data/research-sources.json').get('records', [])
    source_map = {record.get('id'): record for record in sources}
    publication_map = {record['id']: record for record in publications}
    if len(source_map) != len(sources) or not set(doi_records).issubset(source_map) or not set(source_map).issubset(publication_map):
        checks.append(result('source_metadata', 'error', 'assets/data/research-sources.json', 'Source IDs must be unique, cover every canonical DOI record and refer to known publications.'))
    for identity, source in source_map.items():
        record = publication_map.get(identity)
        if not record:
            continue
        wanted = (record['title'], record.get('doi') or None, record['year'])
        actual = (source.get('title'), source.get('doi') or None, source.get('publication_year'))
        if actual != wanted:
            checks.append(result('source_metadata', 'error', identity, 'Source title, DOI or publication year differs from the canonical record.'))

    index = load_json('assets/data/search-index.json')
    expected_records = {}
    for field, kind in (('publications', 'publication'), ('projects', 'project'), ('related_materials', 'material')):
        for number, record in enumerate(canonical.get(field, []), 1):
            identity = record.get('id') or (f'material-{number}' if kind == 'material' else '')
            expected_records[(kind, identity)] = record
    records = index.get('records', [])
    actual_records = {(record.get('kind'), record.get('id')): record for record in records}
    if len(actual_records) != len(records) or set(actual_records) != set(expected_records):
        checks.append(result('search_index', 'error', 'assets/data/search-index.json', 'Search record counts, identities or kinds differ from canonical data.', expected=len(expected_records), actual=len(records)))
    if index.get('updated') != canonical.get('updated'):
        checks.append(result('search_index', 'error', 'assets/data/search-index.json', 'Search updated date differs from canonical data.'))
    for key, record in expected_records.items():
        current = actual_records.get(key, {})
        if current.get('title') != record['title']:
            checks.append(result('search_index', 'error', ':'.join(key), 'Search title is missing or stale.'))
        if current.get('url'):
            reference(current['url'], root/'search.html', 'search-index')
        else:
            checks.append(result('search_index', 'error', ':'.join(key), 'Search destination is missing.'))

    atlas = load_json('assets/data/atlas.json')
    atlas_nodes = atlas.get('nodes', []) if isinstance(atlas.get('nodes', []), list) else []
    atlas_links = atlas.get('links', []) if isinstance(atlas.get('links', []), list) else []
    original_extensions_root = portfolio_extensions.ROOT
    try:
        portfolio_extensions.ROOT = root
        expected_atlas = portfolio_extensions.build_atlas_data(canonical)
    except (KeyError, TypeError, ValueError, OSError, json.JSONDecodeError) as error:
        expected_atlas = None
        checks.append(result('atlas_freshness', 'error', 'assets/data/atlas.json', 'Canonical Atlas data could not be regenerated: '+str(error)))
    finally:
        portfolio_extensions.ROOT = original_extensions_root
    if expected_atlas is not None:
        comparable_fields = ('id','kind','title','year','summary','url','parentIds','resources')
        def comparable_node(node):
            return {field: node[field] for field in comparable_fields if field in node}
        actual_nodes = [comparable_node(node) for node in atlas_nodes if isinstance(node, dict)]
        expected_nodes = [comparable_node(node) for node in expected_atlas['nodes']]
        if actual_nodes != expected_nodes or atlas_links != expected_atlas['links'] or atlas.get('counts') != expected_atlas['counts']:
            checks.append(result('atlas_freshness', 'error', 'assets/data/atlas.json', 'Atlas records or relationships differ from a fresh canonical build.'))
    node_ids = [node.get('id') for node in atlas_nodes if isinstance(node, dict)]
    node_set = set(node_ids)
    approved_kinds = {'publication', 'project', 'result', 'code', 'evidence'}
    expected_primary = {
        'publication': {item.get('id') for item in canonical.get('publications', [])},
        'project': {item.get('id') for item in canonical.get('projects', [])},
        'evidence': {item.get('id') for item in canonical.get('related_materials', [])},
    }
    if atlas.get('updated') != canonical.get('updated'):
        checks.append(result('atlas_data', 'error', 'assets/data/atlas.json', 'Atlas updated date differs from canonical portfolio data.'))
    if len(node_ids) != len(node_set) or None in node_set:
        checks.append(result('atlas_data', 'error', 'assets/data/atlas.json', 'Atlas node IDs must be present and unique.'))
    for kind, expected in expected_primary.items():
        actual = {node.get('id') for node in atlas_nodes if isinstance(node, dict) and node.get('kind') == kind}
        if actual != expected:
            checks.append(result('atlas_data', 'error', 'assets/data/atlas.json', f'Atlas {kind} nodes do not match canonical primary records.', expected=sorted(expected), actual=sorted(actual)))
    actual_counts = Counter(node.get('kind') for node in atlas_nodes if isinstance(node, dict))
    if set(actual_counts) - approved_kinds or any(atlas.get('counts', {}).get(kind) != actual_counts.get(kind, 0) for kind in approved_kinds):
        checks.append(result('atlas_data', 'error', 'assets/data/atlas.json', 'Atlas kinds or declared node counts are invalid.'))
    for node in atlas_nodes:
        if not isinstance(node, dict):
            checks.append(result('atlas_data', 'error', 'assets/data/atlas.json', 'Atlas nodes must be JSON objects.'))
            continue
        position = node.get('position', {})
        if set(position) != {'x', 'y', 'z'} or not all(isinstance(position.get(axis), (int, float)) and math.isfinite(position[axis]) for axis in ('x', 'y', 'z')):
            checks.append(result('atlas_data', 'error', node.get('id', ''), 'Atlas node coordinates must be finite x/y/z values.'))
        parents = node.get('parentIds', [])
        if not isinstance(parents, list) or any(parent not in node_set for parent in parents):
            checks.append(result('atlas_data', 'error', node.get('id', ''), 'Atlas parentIds contain a missing node.'))
        destination = node.get('url', '')
        parsed = urlsplit(destination)
        if not destination or parsed.scheme not in ('', 'http', 'https') or parsed.username or parsed.password:
            checks.append(result('atlas_destination', 'error', destination, 'Atlas destination uses an unsafe or unsupported URL.'))
        elif not parsed.scheme:
            reference(destination, root/'atlas.html', 'atlas-data')
    link_ids = [link.get('id') for link in atlas_links if isinstance(link, dict)]
    if len(link_ids) != len(set(link_ids)) or None in set(link_ids):
        checks.append(result('atlas_data', 'error', 'assets/data/atlas.json', 'Atlas relationship IDs must be present and unique.'))
    approved_links = {'publication-project', 'record-evidence', 'record-result', 'record-code'}
    for link in atlas_links:
        if not isinstance(link, dict) or link.get('source') not in node_set or link.get('target') not in node_set or link.get('kind') not in approved_links:
            checks.append(result('atlas_data', 'error', link.get('id', '') if isinstance(link, dict) else '', 'Atlas relationship has a dangling endpoint or unsupported kind.'))

    atlas_page_path = root/'atlas.html'
    if atlas_page_path.is_file():
        atlas_text = atlas_page_path.read_text(encoding='utf-8')
        record_ids = re.findall(r'data-atlas-record=["\']([^"\']+)', atlas_text)
        if len(record_ids) != len(set(record_ids)) or set(record_ids) != node_set:
            checks.append(result('atlas_markup', 'error', 'atlas.html', 'Semantic Atlas record IDs must exactly cover the generated nodes.'))
        for required in ('data-atlas-root', 'data-atlas-scene', 'atlas-poster.webp', '<noscript>'):
            if required not in atlas_text:
                checks.append(result('atlas_markup', 'error', 'atlas.html', f'Atlas fallback markup is missing {required}.'))
    else:
        checks.append(result('atlas_markup', 'error', 'atlas.html', 'Dedicated Atlas page is missing.'))

    license_path = root/'assets/vendor/three/LICENSE'
    if not license_path.is_file() or 'MIT License' not in license_path.read_text(encoding='utf-8', errors='replace'):
        checks.append(result('atlas_runtime', 'error', 'assets/vendor/three/LICENSE', 'Local Three.js MIT license is missing or invalid.'))
    for relative in ('assets/vendor/three/three.module.mjs', 'assets/vendor/three/three.core.js'):
        if not (root/relative).is_file():
            checks.append(result('atlas_runtime', 'error', relative, 'Pinned local Three.js runtime file is missing.'))
    runtime_files = [root/'atlas.html', root/'assets/js/main.js', root/'assets/js/atlas-loader.js', root/'assets/js/research-atlas.js']
    runtime_text = '\n'.join(path.read_text(encoding='utf-8', errors='replace') for path in runtime_files if path.is_file())
    if re.search(r'https?://[^\s"\']*(?:three|jsdelivr|unpkg)', runtime_text, re.I):
        checks.append(result('atlas_runtime', 'error', 'atlas.html', 'Atlas runtime contains a remote Three.js or CDN dependency.'))
    home_text = (root/'index.html').read_text(encoding='utf-8', errors='replace') if (root/'index.html').is_file() else ''
    main_text = (root/'assets/js/main.js').read_text(encoding='utf-8', errors='replace') if (root/'assets/js/main.js').is_file() else ''
    if re.search(r'(?:import\s+[^;]*from\s*|src=)["\'][^"\']*three', home_text+'\n'+main_text, re.I):
        checks.append(result('atlas_runtime', 'error', 'index.html', 'Homepage statically imports Three.js instead of using the Atlas lazy boundary.'))

    asset_sources = load_json('docs/ASSET_SOURCES.json')
    for kind in ('publication', 'project', 'result', 'code', 'evidence'):
        relative = f'assets/img/atlas/aux-{kind}.webp'
        path = root/relative
        record = asset_sources.get(relative, {})
        digest = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ''
        if not path.is_file() or record.get('license') != 'CC0-1.0' or record.get('sha256') != digest or not record.get('source'):
            checks.append(result('atlas_provenance', 'error', relative, 'Atlas auxiliary icon is missing, stale, or lacks CC0 source provenance.'))
    if not any(check['status'] == 'error' and check['kind'].startswith('atlas_') for check in checks):
        checks.append(result('atlas_integrity', 'pass', 'assets/data/atlas.json', f'Validated {len(atlas_nodes)} Atlas nodes, {len(atlas_links)} verified links, local runtime, fallback markup, and CC0 icon provenance.'))

    prepared_list = load_json('.preview/share-cards/index.json', list)
    prepared_map = {item.get('id'): item for item in prepared_list}
    rendered = load_json('assets/img/shares/manifest.json')
    publication_ids = {record['id'] for record in publications}
    if len(prepared_map) != len(prepared_list) or set(prepared_map) != publication_ids or set(rendered) != publication_ids:
        checks.append(result('share_freshness', 'error', 'assets/img/shares/manifest.json', 'Prepared/rendered cover IDs do not match canonical publications.'))
    for record in publications:
        identity = record['id']
        try:
            html, spec = expected_cover(record, root)
        except (OSError, KeyError, ValueError) as error:
            checks.append(result('share_source', 'error', identity, 'Cover source image or canonical metadata is missing/invalid: '+str(error)))
            continue
        stale = prepared_map.get(identity) != spec or rendered.get(identity) != spec['sha256']
        try:
            stale = stale or (root/spec['source']).read_text(encoding='utf-8') != html
        except (OSError, ValueError):
            stale = True
        checks.append(result('share_freshness', 'error' if stale else 'pass', spec['output'], 'Canonical HTML + current source-image bytes compared with prepared and rendered input hashes.', expected_sha256=spec['sha256']))
        try:
            with Image.open(root/spec['output']) as image:
                image.verify()
            with Image.open(root/spec['output']) as image:
                if image.format != 'PNG' or image.size != (1200, 630):
                    raise ValueError(f'Expected PNG 1200x630; found {image.format} {image.size}')
        except (OSError, ValueError) as error:
            checks.append(result('share_image', 'error', spec['output'], 'Share PNG is missing, corrupt or has wrong dimensions: '+str(error)))
    return checks


def is_public_link(url):
    try:
        parsed = urlsplit(url)
        host = (parsed.hostname or '').lower()
        if parsed.scheme not in ('http', 'https') or not host or parsed.username or parsed.password:
            return False
        if host in ('localhost', 'mail.google.com', 'gmail.com', 'drive.google.com', 'docs.google.com', 'accounts.google.com') or host.endswith(('.localhost', '.local', '.internal')):
            return False
        if host.startswith('api.') or re.search(r'(^|/)api(/|$)', parsed.path, re.I):
            return False
        try:
            if not ipaddress.ip_address(host).is_global:
                return False
        except ValueError:
            pass
        return True
    except ValueError:
        return False


class PublicRedirects(HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, newurl):
        if not is_public_link(newurl):
            raise URLError('Redirect points to an excluded private or API endpoint')
        return super().redirect_request(request, response, code, message, headers, newurl)


def urlopen(request, timeout):
    return build_opener(PublicRedirects()).open(request, timeout=timeout)


def verify_external(url, timeout=15):
    """404/410 are broken; access limits and uncertain network failures are unverified."""
    if not is_public_link(url):
        return result('external', 'unverified', url, 'Excluded private, local or API endpoint; no request sent.')
    for method in ('HEAD', 'GET'):
        try:
            request = Request(url, method=method, headers={'User-Agent': 'PortfolioIntegrityAudit/1.0', 'Accept': '*/*'})
            with urlopen(request, timeout=timeout) as response:
                code = response.status
                final = response.geturl()
                if not is_public_link(final):
                    return result('external', 'unverified', url, 'Redirected to an excluded endpoint.', http_status=code)
                if 200 <= code < 400:
                    return result('external', 'verified', url, f'HTTP {code} via {method}; reachability only.', http_status=code, final_url=final)
                return result('external', 'unverified', url, f'Unexpected HTTP {code}; reachability is inconclusive.', http_status=code)
        except HTTPError as error:
            if method == 'HEAD':
                continue
            status = 'error' if error.code in (404, 410) else 'unverified'
            reason = 'Confirmed missing destination' if status == 'error' else 'Access restriction, server response or robots policy is inconclusive'
            return result('external', status, url, f'{reason}: HTTP {error.code} after GET fallback.', http_status=error.code)
        except (URLError, OSError, ValueError) as error:
            return result('external', 'unverified', url, 'Network/redirect check is inconclusive: '+str(error))
    return result('external', 'unverified', url, 'No conclusive response.')


def external_links(root):
    links = set()
    site_host = urlsplit(SITE).netloc
    for path in sorted(Path(root).glob('*.html')):
        for value, _, _ in Page(path.read_text(encoding='utf-8')).references:
            parsed = urlsplit(value)
            if parsed.scheme in ('http', 'https') and parsed.netloc != site_host and is_public_link(value):
                links.add(urlunsplit((parsed.scheme, parsed.netloc, parsed.path, parsed.query, '')))
    return sorted(links)


def main(argv=None):
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT, help='Site directory (default: this repository).')
    parser.add_argument('--external', action='store_true', help='Opt in to public HTTP reachability checks.')
    parser.add_argument('--max-links', type=int, default=30, help='Maximum public HTTP destinations (default: 30).')
    parser.add_argument('--report', type=Path, help='Write a JSON report to this local path.')
    args = parser.parse_args(argv)
    if args.max_links < 0:
        parser.error('--max-links must be zero or greater')
    checks = audit_local(args.root)
    candidates = external_links(args.root) if args.external else []
    selected = candidates[:args.max_links]
    if selected:
        with ThreadPoolExecutor(max_workers=min(6, len(selected))) as pool:
            checks.extend(pool.map(verify_external, selected))
    counts = Counter(check['status'] for check in checks)
    report = {
        'checked': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'mode': 'local+external' if args.external else 'local',
        'summary': {'errors': counts['error'], 'passed': counts['pass'], 'verified': counts['verified'], 'unverified': counts['unverified'], 'external_checked': len(selected), 'external_candidates': len(candidates)},
        'checks': checks,
    }
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(f'Site audit ({report["mode"]}): {counts["error"]} errors; {counts["pass"]} local checks passed; {counts["verified"]} external verified; {counts["unverified"]} unverified.')
    for check in (item for item in checks if item['status'] == 'error'):
        print(f'  {check["kind"]}: {check["url"]} — {check["basis"]}')
    if args.report:
        print('JSON report: '+str(args.report))
    return 1 if counts['error'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
