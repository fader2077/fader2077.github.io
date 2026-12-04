"""Behavior contracts for the canonical Research Evidence Atlas dataset."""
from __future__ import annotations

import json
import math
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import portfolio_extensions
from portfolio_extensions import build_atlas_data


class AtlasDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.portfolio = json.loads(
            (ROOT / "assets/data/portfolio.json").read_text(encoding="utf-8")
        )

    def test_primary_record_coverage_and_kinds(self):
        atlas = build_atlas_data(self.portfolio)
        nodes = atlas["nodes"]
        counts = {
            kind: sum(node["kind"] == kind for node in nodes)
            for kind in {node["kind"] for node in nodes}
        }

        self.assertEqual(counts["publication"], 18)
        self.assertEqual(counts["project"], 10)
        self.assertEqual(counts["evidence"], 17)
        self.assertEqual(
            {node["id"] for node in nodes if node["kind"] == "result"},
            {"result:pub-1", "result:pub-3", "result:pub-4", "result:pub-9"},
        )
        self.assertEqual(
            set(counts), {"publication", "project", "result", "code", "evidence"}
        )
        self.assertEqual(atlas["updated"], self.portfolio["updated"])

    def test_code_urls_are_deduplicated(self):
        atlas = build_atlas_data(self.portfolio)
        code_nodes = [node for node in atlas["nodes"] if node["kind"] == "code"]
        urls = [node["url"] for node in code_nodes]

        self.assertEqual(len(urls), len(set(urls)))
        zelpha = next(
            node
            for node in code_nodes
            if node["url"] == "https://github.com/fader2077/Zelpha"
        )
        self.assertEqual(zelpha["parentIds"], ["pub-1", "zelpha"])
        self.assertFalse(
            any(
                marker in node["url"]
                for node in code_nodes
                for marker in ("final_results.csv", "-poster.webp")
            )
        )

    def test_relationship_endpoints_exist(self):
        atlas = build_atlas_data(self.portfolio)
        node_ids = {node["id"] for node in atlas["nodes"]}
        links = atlas["links"]

        self.assertGreater(len(links), 0)
        self.assertEqual(len(links), len({link["id"] for link in links}))
        self.assertTrue(
            all(link["source"] in node_ids and link["target"] in node_ids for link in links)
        )
        self.assertEqual(
            {link["kind"] for link in links},
            {"publication-project", "record-evidence", "record-result", "record-code"},
        )
        self.assertTrue(
            any(
                link["source"] == "pub-1"
                and link["target"].startswith("code:")
                and link["kind"] == "record-code"
                for link in links
            )
        )

    def test_layout_is_deterministic_and_uses_distinct_primary_orbits(self):
        first = build_atlas_data(self.portfolio)
        second = build_atlas_data(self.portfolio)
        self.assertEqual(
            [node["position"] for node in first["nodes"]],
            [node["position"] for node in second["nodes"]],
        )

        radius = {"publication": 7.0, "project": 11.0, "evidence": 15.0}
        for node in first["nodes"]:
            self.assertTrue(all(math.isfinite(value) for value in node["position"].values()))
            if node["kind"] in radius:
                planar = math.hypot(node["position"]["x"], node["position"]["y"])
                self.assertAlmostEqual(planar, radius[node["kind"]], places=5)

    def test_satellites_stay_near_a_parent_and_range_years_are_preserved(self):
        atlas = build_atlas_data(self.portfolio)
        by_id = {node["id"]: node for node in atlas["nodes"]}
        satellites = [node for node in atlas["nodes"] if node["kind"] in {"result", "code"}]

        self.assertTrue(satellites)
        for node in satellites:
            distances = []
            for parent_id in node["parentIds"]:
                parent = by_id[parent_id]
                distances.append(
                    math.sqrt(
                        sum(
                            (node["position"][axis] - parent["position"][axis]) ** 2
                            for axis in ("x", "y", "z")
                        )
                    )
                )
            self.assertLess(min(distances), 5.0)

        expected_ranges = {
            str(item["year"])
            for item in self.portfolio["projects"] + self.portfolio["related_materials"]
            if not str(item["year"]).isdigit()
        }
        self.assertTrue(expected_ranges)
        self.assertTrue(expected_ranges.issubset({node["year"] for node in atlas["nodes"]}))

    def test_writer_emits_stable_utf8_json_with_trailing_newline(self):
        atlas = build_atlas_data(self.portfolio)
        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory) / "assets/data"
            data_dir.mkdir(parents=True)
            for name in ("resource-links.json", "explorable-results.json"):
                shutil.copyfile(ROOT / "assets/data" / name, data_dir / name)
            original_root = portfolio_extensions.ROOT
            try:
                portfolio_extensions.ROOT = Path(directory)
                written = portfolio_extensions.write_atlas_data(self.portfolio)
                raw = (Path(directory) / "assets/data/atlas.json").read_bytes()
            finally:
                portfolio_extensions.ROOT = original_root

        self.assertEqual(written, atlas)
        self.assertTrue(raw.endswith(b"\n"))
        self.assertEqual(json.loads(raw.decode("utf-8")), atlas)

    def test_non_code_resources_are_metadata_on_supported_record_kinds(self):
        atlas = build_atlas_data(self.portfolio)
        publication = next(node for node in atlas["nodes"] if node["id"] == "pub-1")
        self.assertEqual(
            {item["kind"] for item in publication["resources"]},
            {"paper", "data"},
        )
        self.assertTrue(all(item["url"].startswith(("https://", "assets/")) for item in publication["resources"]))
        self.assertEqual(
            {node["kind"] for node in atlas["nodes"]},
            {"publication", "project", "result", "code", "evidence"},
        )

    def test_generator_rejects_duplicate_ids_unknown_resource_parents_and_unsafe_urls(self):
        duplicate = json.loads(json.dumps(self.portfolio))
        duplicate["projects"].append(dict(duplicate["projects"][0]))
        with self.assertRaisesRegex(ValueError, "Duplicate canonical record id"):
            build_atlas_data(duplicate)

        repeated_result = {"datasets": [{"id": "pub-1", "title": "A", "scope": "A"}, {"id": "pub-1", "title": "B", "scope": "B"}]}
        with patch.object(portfolio_extensions, "load", side_effect=lambda name, fallback: repeated_result if name == "explorable-results.json" else fallback):
            with self.assertRaisesRegex(ValueError, "Duplicate Atlas node id"):
                build_atlas_data(self.portfolio)

        with patch.object(portfolio_extensions, "load", return_value={
            "publications": {"missing": {"links": []}}, "projects": {}
        }):
            with self.assertRaisesRegex(ValueError, "Unknown resource parent"):
                build_atlas_data(self.portfolio)

        unsafe_graph = {
            "publications": {"pub-1": {"links": [{"kind": "code", "label": "Bad", "url": "javascript:alert(1)"}]}},
            "projects": {},
        }
        with patch.object(portfolio_extensions, "load", side_effect=lambda name, fallback: unsafe_graph if name == "resource-links.json" else fallback):
            with self.assertRaisesRegex(ValueError, "Unsafe Atlas resource URL"):
                build_atlas_data(self.portfolio)


class AtlasAssetTests(unittest.TestCase):
    def test_pinned_runtime_and_cc0_assets_match_manifest_and_registry(self):
        from prepare_atlas_assets import ASSETS, prepare_assets

        self.assertEqual(ASSETS["threeVersion"], "0.186.0")
        items = ASSETS["items"]
        webp = [item for item in items if item["mediaType"] == "image/webp"]
        self.assertEqual(
            {item["kind"] for item in webp},
            {"publication", "project", "result", "code", "evidence"},
        )
        self.assertTrue(all(item["license"] == "CC0-1.0" for item in webp))
        self.assertTrue(any(item["license"] == "MIT" for item in items))

        checked = prepare_assets(ROOT, fetch=False)
        self.assertEqual(len(checked), 8)
        self.assertTrue(any(item["path"].endswith("three.core.js") for item in checked))
        self.assertTrue(all(item["size"] > 0 and len(item["sha256"]) == 64 for item in checked))
        license_text = (ROOT / "assets/vendor/three/LICENSE").read_text(encoding="utf-8")
        self.assertIn("MIT License", license_text)

        registry = json.loads((ROOT / "docs/ASSET_SOURCES.json").read_text(encoding="utf-8"))
        for item in checked:
            record = registry[item["path"]]
            self.assertEqual(record["source"], item["source"])
            self.assertEqual(record["license"], item["license"])
            self.assertEqual(record["sha256"], item["sha256"])


if __name__ == "__main__":
    unittest.main()
