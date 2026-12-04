"""Generated-markup contracts for the Atlas page and homepage v0 shell."""
from pathlib import Path
import json
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_site
from portfolio_extensions import atlas_page, build_atlas_data


class AtlasPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "assets/data/portfolio.json").read_text(encoding="utf-8"))
        cls.atlas = build_atlas_data(cls.data)

    def test_dedicated_page_has_complete_semantic_fallback_and_controls(self):
        body = atlas_page(self.data, self.atlas)
        page = build_site.page_html(
            "atlas", "Research Evidence Atlas", "Explore connected research evidence.", body
        )

        for hook in (
            'data-atlas-root', 'data-atlas-list', 'data-atlas-scene',
            'data-atlas-detail', 'data-atlas-status', 'data-atlas-search',
            'data-atlas-reset', 'data-atlas-motion',
            'data-atlas-enable',
        ):
            self.assertIn(hook, page)
        for kind in ("publication", "project", "result", "code", "evidence"):
            self.assertIn(f'value="{kind}"', page)
            self.assertIn(f'data-atlas-kind="{kind}"', page)
        self.assertEqual(page.count('data-atlas-record="'), len(self.atlas["nodes"]))
        self.assertIn('assets/img/atlas/atlas-poster.webp', page)
        self.assertIn('<noscript>', page)
        self.assertIn('Open record', page)
        self.assertIn('assets/css/atlas.css', page)
        self.assertIn('data-atlas-module-ready="true"', page)
        self.assertIn('Enable 3D Atlas', page)
        self.assertNotIn('https://cdn.jsdelivr.net', page)
        self.assertNotIn('three.module', page)

    def test_home_keeps_figures_default_and_three_original_chart_slides(self):
        body = build_site.home(self.data)
        self.assertIn('data-hero-mode="figures"', body)
        self.assertIn('data-hero-mode="atlas"', body)
        self.assertIn('aria-pressed="true">Figures', body)
        self.assertIn('aria-pressed="false">Atlas', body)
        self.assertEqual(body.count('data-chart-slide'), 3)
        self.assertIn('data-interval="6000"', body)
        self.assertIn('data-atlas-home-preview', body)
        self.assertIn('data-atlas-scene', body)
        self.assertIn('data-atlas-module-ready="true"', body)
        self.assertNotIn('three.module', body)

    def test_loader_is_small_and_contains_no_static_three_import(self):
        loader = (ROOT / "assets/js/atlas-loader.js").read_text(encoding="utf-8")
        self.assertLess(len(loader.encode("utf-8")), 12_000)
        self.assertNotIn("from '../vendor/three", loader)
        self.assertNotIn("from \"../vendor/three", loader)


if __name__ == "__main__":
    unittest.main()
