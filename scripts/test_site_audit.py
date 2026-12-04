"""Behavioral regression checks for a read-only, source-aware site audit."""
from contextlib import contextmanager, redirect_stdout
import copy
import hashlib
import importlib
import io
import json
from pathlib import Path
import socket
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from PIL import Image

import build_citations
import build_share_cards

try:
    audit = importlib.import_module('audit_site')
except ModuleNotFoundError as error:
    if error.name != 'audit_site':
        raise
    audit = None

ROOT = Path(__file__).resolve().parents[1]


class SiteAuditChecks(unittest.TestCase):
    def require_audit(self):
        self.assertIsNotNone(audit, 'The read-only site audit must be implemented.')

    @contextmanager
    def fixture(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for path in ('assets/data', 'assets/img/shares', 'assets/img/atlas', 'assets/citations', 'assets/vendor/three', 'assets/js', 'docs', '.preview/share-cards'):
                (root/path).mkdir(parents=True)
            record = copy.deepcopy(json.loads((ROOT/'assets/data/portfolio.json').read_text(encoding='utf-8'))['publications'][0])
            record.update(id='pub-1', slug='example', title='Example research', overview='A testable overview.', image='figure.png')
            data = {'updated': '2026-10-22', 'publications': [record], 'projects': [], 'related_materials': []}
            self.write_json(root/'assets/data/portfolio.json', data)
            self.write_json(root/'assets/data/resource-links.json', {'publications': {}, 'projects': {}})
            self.write_json(root/'assets/data/explorable-results.json', {'datasets': []})
            Image.new('RGB', (20, 20), 'white').save(root/'assets/img/figure.png')
            html, spec = build_share_cards.expected_cover(record, root)
            (root/spec['source']).write_text(html, encoding='utf-8')
            self.write_json(root/'.preview/share-cards/index.json', [spec])
            self.write_json(root/'assets/img/shares/manifest.json', {record['id']: spec['sha256']})
            Image.new('RGB', (1200, 630), 'white').save(root/spec['output'])
            with patch.object(build_citations, 'ROOT', root):
                build_citations.build_citations([record])
            self.write_json(root/'assets/data/research-sources.json', {'records': [{'id': record['id'], 'title': record['title'], 'doi': record['doi'], 'publication_year': record['year']}]})
            self.write_json(root/'assets/data/search-index.json', {'updated': data['updated'], 'records': [{'id': record['id'], 'kind': 'publication', 'title': record['title'], 'url': 'paper-example.html'}]})
            atlas = {'schemaVersion': 1, 'updated': data['updated'], 'counts': {'publication': 1, 'project': 0, 'result': 0, 'code': 0, 'evidence': 0}, 'nodes': [{'id': 'pub-1', 'kind': 'publication', 'title': record['title'], 'year': str(record['year']), 'summary': record['overview'], 'url': 'paper-example.html', 'parentIds': [], 'position': {'x': 7.0, 'y': 0.0, 'z': 0.0}}], 'links': []}
            self.write_json(root/'assets/data/atlas.json', atlas)
            (root/'assets/vendor/three/three.module.mjs').write_text("export * from './three.core.js';", encoding='utf-8')
            (root/'assets/vendor/three/three.core.js').write_text('export const REVISION = 186;', encoding='utf-8')
            (root/'assets/vendor/three/LICENSE').write_text('MIT License\n\nCopyright three.js authors', encoding='utf-8')
            (root/'assets/js/main.js').write_text("import { initAtlasLoader } from './atlas-loader.js'; initAtlasLoader();", encoding='utf-8')
            (root/'assets/js/atlas-loader.js').write_text("export function initAtlasLoader() { return import('./research-atlas.js'); }", encoding='utf-8')
            (root/'assets/js/research-atlas.js').write_text('export function initResearchAtlas() {}', encoding='utf-8')
            registry = {}
            for kind in ('publication', 'project', 'result', 'code', 'evidence'):
                icon = root/f'assets/img/atlas/aux-{kind}.webp'
                Image.new('RGB', (4, 4), 'white').save(icon, 'WEBP')
                registry[f'assets/img/atlas/aux-{kind}.webp'] = {'source': f'https://3dicons.co/{kind}', 'license': 'CC0-1.0', 'sha256': hashlib.sha256(icon.read_bytes()).hexdigest()}
            Image.new('RGB', (20, 12), 'black').save(root/'assets/img/atlas/atlas-poster.webp', 'WEBP')
            self.write_json(root/'docs/ASSET_SOURCES.json', registry)
            (root/'index.html').write_text('<!doctype html><h1 id="home">Home</h1><a href="paper-example.html#details">Research</a><a href="atlas.html">Atlas</a><img src="assets/img/figure.png" alt="Test figure"><section data-atlas-home-preview><div data-atlas-root data-atlas-module-ready="true"></div></section><script type="module" src="assets/js/main.js"></script>', encoding='utf-8')
            (root/'paper-example.html').write_text('<!doctype html><h1 id="details">Example</h1><a href="index.html#home">Home</a>', encoding='utf-8')
            (root/'atlas.html').write_text('<!doctype html><h1>Research Evidence Atlas</h1><section data-atlas-root data-atlas-module-ready="true"><div data-atlas-scene><img src="assets/img/atlas/atlas-poster.webp" alt="Atlas poster"></div><article data-atlas-record="pub-1"><a href="paper-example.html">Open record</a></article><noscript>Complete Atlas index</noscript></section><script type="module" src="assets/js/main.js"></script>', encoding='utf-8')
            yield root, data

    @staticmethod
    def write_json(path, value):
        path.write_text(json.dumps(value, ensure_ascii=False), encoding='utf-8')

    def errors(self, root):
        return [check for check in audit.audit_local(root) if check['status'] == 'error']

    def test_cover_helper_preserves_prepared_html_and_manifest_hashes(self):
        self.assertTrue(callable(getattr(build_share_cards, 'expected_cover', None)), 'Cover expectation must be pure and reusable.')
        records = json.loads((ROOT/'assets/data/portfolio.json').read_text(encoding='utf-8'))['publications']
        manifest = {item['id']: item for item in json.loads((ROOT/'.preview/share-cards/index.json').read_text(encoding='utf-8'))}
        for record in records:
            html, spec = build_share_cards.expected_cover(record)
            self.assertEqual(html, (ROOT/spec['source']).read_text(encoding='utf-8'))
            self.assertEqual(spec, manifest[record['id']])

    def test_valid_local_fixture_has_no_errors(self):
        self.require_audit()
        with self.fixture() as (root, _):
            self.assertEqual(self.errors(root), [])

    def test_stale_cover_is_detected_from_changed_canonical_metadata(self):
        self.require_audit()
        with self.fixture() as (root, data):
            data['publications'][0]['overview'] = 'New canonical overview, with every cached artifact unchanged.'
            self.write_json(root/'assets/data/portfolio.json', data)
            self.assertTrue(any(check['kind'] == 'share_freshness' for check in self.errors(root)))

    def test_stale_cover_is_detected_from_changed_source_image_bytes(self):
        self.require_audit()
        with self.fixture() as (root, _):
            Image.new('RGB', (20, 20), 'black').save(root/'assets/img/figure.png')
            self.assertTrue(any(check['kind'] == 'share_freshness' for check in self.errors(root)))

    def test_stale_citation_is_detected_against_canonical_doi(self):
        self.require_audit()
        with self.fixture() as (root, data):
            data['publications'][0]['doi'] = '10.1234/changed'
            self.write_json(root/'assets/data/portfolio.json', data)
            kinds = {check['kind'] for check in self.errors(root)}
            self.assertIn('citation_metadata', kinds)
            self.assertIn('source_metadata', kinds)

    def test_source_registry_may_include_known_non_doi_publications(self):
        self.require_audit()
        with self.fixture() as (root, data):
            extra = copy.deepcopy(data['publications'][0])
            extra.update(id='pub-2', slug='other', title='Known non-DOI research')
            extra['doi'] = ''
            data['publications'].append(extra)
            self.write_json(root/'assets/data/portfolio.json', data)
            source_path = root/'assets/data/research-sources.json'
            sources = json.loads(source_path.read_text(encoding='utf-8'))
            sources['records'].append({'id': extra['id'], 'title': extra['title'], 'publication_year': extra['year']})
            self.write_json(source_path, sources)
            self.assertFalse(any(check['kind'] == 'source_metadata' for check in self.errors(root)))

    def test_downloaded_bib_and_citation_text_must_match_canonical_data(self):
        self.require_audit()
        with self.fixture() as (root, _):
            path = root/'assets/data/citations.json'
            citations = json.loads(path.read_text(encoding='utf-8'))
            citations['pub-1']['text'] = 'Stale copied citation text'
            self.write_json(path, citations)
            (root/'assets/citations/pub-1.bib').write_text('@article{stale}', encoding='utf-8')
            kinds = {check['kind'] for check in self.errors(root)}
            self.assertIn('citation_metadata', kinds)
            self.assertIn('citation_download', kinds)

    def test_markup_audit_checks_fragments_srcset_duplicate_ids_and_alt(self):
        self.require_audit()
        with self.fixture() as (root, _):
            (root/'bad.html').write_text('<h1 id="same">Bad</h1><p id="same">Duplicate</p><a href="index.html#absent">Missing anchor</a><img src="missing.png" srcset="assets/img/figure.png 1x, missing-2x.png 2x">', encoding='utf-8')
            errors = self.errors(root)
            self.assertTrue(any(check['kind'] == 'fragment' for check in errors))
            self.assertTrue(any(check['kind'] == 'duplicate_id' for check in errors))
            self.assertTrue(any(check['kind'] == 'image_alt' for check in errors))
            self.assertEqual(sum(check['kind'] == 'local_reference' for check in errors), 2)

    def test_fragment_only_links_resolve_in_the_current_document(self):
        self.require_audit()
        with self.fixture() as (root, _):
            (root/'paper-example.html').write_text('<h1 id="details">Example</h1><a href="#details">This paper</a>', encoding='utf-8')
            self.assertEqual(self.errors(root), [])

    def test_search_index_must_match_current_counts_titles_and_updated_date(self):
        self.require_audit()
        with self.fixture() as (root, _):
            self.write_json(root/'assets/data/search-index.json', {'updated': '2000-01-01', 'records': [{'id': 'pub-1', 'kind': 'publication', 'title': 'Old title', 'url': 'paper-example.html'}, {'id': 'ghost', 'kind': 'project', 'title': 'Ghost', 'url': 'index.html'}]})
            self.assertTrue(any(check['kind'] == 'search_index' for check in self.errors(root)))

    def test_share_png_must_exist_and_have_social_preview_dimensions(self):
        self.require_audit()
        with self.fixture() as (root, _):
            Image.new('RGB', (100, 100), 'white').save(root/'assets/img/shares/pub-1.png')
            self.assertTrue(any(check['kind'] == 'share_image' for check in self.errors(root)))

    def test_external_head_failure_falls_back_to_get_and_success_is_verified(self):
        self.require_audit()
        calls = []
        class Response:
            status = 200
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def geturl(self): return 'https://example.test/paper'
        def request(req, timeout):
            calls.append(req.method)
            if req.method == 'HEAD': raise HTTPError(req.full_url, 405, 'Method not allowed', {}, None)
            return Response()
        with patch.object(audit, 'urlopen', side_effect=request):
            result = audit.verify_external('https://example.test/paper')
        self.assertEqual(result['status'], 'verified')
        self.assertEqual(calls, ['HEAD', 'GET'])

    def test_external_access_failures_are_unverified_and_only_404_410_are_errors(self):
        self.require_audit()
        for code, expected in ((401, 'unverified'), (403, 'unverified'), (429, 'unverified'), (503, 'unverified'), (404, 'error'), (410, 'error')):
            with self.subTest(code=code), patch.object(audit, 'urlopen', side_effect=HTTPError('https://example.test/paper', code, 'Unavailable', {}, None)):
                self.assertEqual(audit.verify_external('https://example.test/paper')['status'], expected)
        with patch.object(audit, 'urlopen', side_effect=socket.timeout('timed out')):
            self.assertEqual(audit.verify_external('https://example.test/paper')['status'], 'unverified')

    def test_private_and_api_endpoints_are_excluded_from_external_checks(self):
        self.require_audit()
        for url in ('https://mail.google.com/mail/u/0', 'https://drive.google.com/file/d/private', 'https://docs.google.com/document/d/private', 'http://127.0.0.1/private', 'https://api.github.com/repos/example', 'https://example.test/api/private'):
            self.assertFalse(audit.is_public_link(url), url)

    def test_default_cli_reads_local_files_without_network_requests_or_writes(self):
        self.require_audit()
        with self.fixture() as (root, _):
            before = {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest() for path in root.rglob('*') if path.is_file()}
            with patch.object(audit, 'urlopen', side_effect=AssertionError('Default audit must remain offline')), redirect_stdout(io.StringIO()):
                code = audit.main(['--root', str(root)])
            after = {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest() for path in root.rglob('*') if path.is_file()}
            self.assertEqual(code, 0)
            self.assertEqual(after, before)

    def test_connection_hints_do_not_become_content_destinations_but_stylesheets_do(self):
        self.require_audit()
        class Response:
            status = 200
            def __init__(self, url): self.url = url
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def geturl(self): return self.url
        def request(req, timeout):
            if req.full_url in ('https://fonts.googleapis.com', 'https://fonts.gstatic.com'):
                raise HTTPError(req.full_url, 404, 'Root has no document', {}, None)
            return Response(req.full_url)
        with self.fixture() as (root, _):
            path = root/'index.html'
            path.write_text(path.read_text(encoding='utf-8')+'<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="dns-prefetch preconnect" href="https://fonts.gstatic.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter">', encoding='utf-8')
            report = root/'report.json'
            with patch.object(audit, 'urlopen', side_effect=request), redirect_stdout(io.StringIO()):
                code = audit.main(['--root', str(root), '--external', '--max-links', '60', '--report', str(report)])
            summary = json.loads(report.read_text(encoding='utf-8'))['summary']
            self.assertEqual(code, 0)
            self.assertEqual(summary['errors'], 0)
            self.assertEqual(summary['external_checked'], 1)
            self.assertEqual(summary['verified'], 1)

    def test_cli_exits_nonzero_and_reports_an_actual_local_error(self):
        self.require_audit()
        with self.fixture() as (root, _):
            (root/'assets/img/shares/pub-1.png').unlink()
            report = root/'report.json'
            with redirect_stdout(io.StringIO()):
                code = audit.main(['--root', str(root), '--report', str(report)])
            self.assertEqual(code, 1)
            self.assertGreater(json.loads(report.read_text(encoding='utf-8'))['summary']['errors'], 0)

    def test_wrong_json_top_level_shape_is_reported_as_an_error(self):
        self.require_audit()
        with self.fixture() as (root, _):
            self.write_json(root/'assets/data/citations.json', [])
            self.assertTrue(any(check['kind'] == 'json' for check in self.errors(root)))

    def test_atlas_detects_missing_primary_node(self):
        with self.fixture() as (root, _):
            atlas = json.loads((root/'assets/data/atlas.json').read_text(encoding='utf-8'))
            atlas['nodes'] = []
            self.write_json(root/'assets/data/atlas.json', atlas)
            self.assertTrue(any(check['kind'] == 'atlas_data' for check in self.errors(root)))

    def test_atlas_detects_duplicate_node_id(self):
        with self.fixture() as (root, _):
            path = root/'assets/data/atlas.json'
            atlas = json.loads(path.read_text(encoding='utf-8'))
            atlas['nodes'].append(copy.deepcopy(atlas['nodes'][0]))
            self.write_json(path, atlas)
            self.assertTrue(any(check['kind'] == 'atlas_data' for check in self.errors(root)))

    def test_atlas_detects_dangling_relationship(self):
        with self.fixture() as (root, _):
            path = root/'assets/data/atlas.json'
            atlas = json.loads(path.read_text(encoding='utf-8'))
            atlas['links'] = [{'id': 'broken', 'source': 'pub-1', 'target': 'missing', 'kind': 'record-code', 'label': 'Broken'}]
            self.write_json(path, atlas)
            self.assertTrue(any(check['kind'] == 'atlas_data' for check in self.errors(root)))

    def test_atlas_detects_stale_updated_date_and_unsafe_destination(self):
        with self.fixture() as (root, _):
            path = root/'assets/data/atlas.json'
            atlas = json.loads(path.read_text(encoding='utf-8'))
            atlas['updated'] = '2000-01-01'
            atlas['nodes'][0]['url'] = 'javascript:alert(1)'
            self.write_json(path, atlas)
            errors = self.errors(root)
            self.assertTrue(any(check['kind'] == 'atlas_data' and 'date' in check['basis'].lower() for check in errors))
            self.assertTrue(any(check['kind'] == 'atlas_destination' for check in errors))

    def test_atlas_detects_stale_canonical_title_and_summary(self):
        with self.fixture() as (root, _):
            path = root/'assets/data/atlas.json'
            atlas = json.loads(path.read_text(encoding='utf-8'))
            atlas['nodes'][0]['title'] = 'Stale Atlas title'
            atlas['nodes'][0]['summary'] = 'Stale Atlas summary'
            self.write_json(path, atlas)
            self.assertTrue(any(check['kind'] == 'atlas_freshness' for check in self.errors(root)))

    def test_atlas_detects_fabricated_but_well_formed_relationship(self):
        with self.fixture() as (root, _):
            path = root/'assets/data/atlas.json'
            atlas = json.loads(path.read_text(encoding='utf-8'))
            atlas['nodes'].append({'id': 'project-x', 'kind': 'project', 'title': 'Extra', 'year': '2026', 'summary': 'Extra', 'url': 'index.html', 'parentIds': [], 'position': {'x': 11.0, 'y': 0.0, 'z': 0.0}})
            atlas['counts']['project'] = 1
            atlas['links'].append({'id': 'publication-project:pub-1:project-x', 'source': 'pub-1', 'target': 'project-x', 'kind': 'publication-project', 'label': 'Fabricated'})
            self.write_json(path, atlas)
            self.assertTrue(any(check['kind'] == 'atlas_freshness' for check in self.errors(root)))

    def test_atlas_requires_three_license_and_local_runtime(self):
        with self.fixture() as (root, _):
            (root/'assets/vendor/three/LICENSE').unlink()
            (root/'atlas.html').write_text((root/'atlas.html').read_text(encoding='utf-8')+'<script type="module" src="https://cdn.jsdelivr.net/npm/three/build/three.module.js"></script>', encoding='utf-8')
            errors = self.errors(root)
            self.assertTrue(any(check['kind'] == 'atlas_runtime' and 'license' in check['basis'].lower() for check in errors))
            self.assertTrue(any(check['kind'] == 'atlas_runtime' and 'remote' in check['basis'].lower() for check in errors))

    def test_atlas_requires_icon_provenance_and_no_home_static_three_import(self):
        with self.fixture() as (root, _):
            registry_path = root/'docs/ASSET_SOURCES.json'
            registry = json.loads(registry_path.read_text(encoding='utf-8'))
            registry.pop('assets/img/atlas/aux-project.webp')
            self.write_json(registry_path, registry)
            (root/'assets/js/main.js').write_text("import * as THREE from '../vendor/three/three.module.mjs';", encoding='utf-8')
            errors = self.errors(root)
            self.assertTrue(any(check['kind'] == 'atlas_provenance' for check in errors))
            self.assertTrue(any(check['kind'] == 'atlas_runtime' and 'homepage' in check['basis'].lower() for check in errors))


if __name__ == '__main__':
    unittest.main(verbosity=2)
