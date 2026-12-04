"""Fetch and validate the pinned local runtime and CC0 Atlas auxiliaries."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
RETRIEVED = "2026-10-23"

ASSETS = {
    "threeVersion": "0.186.0",
    "items": [
        {
            "path": "assets/vendor/three/three.module.mjs",
            "source": "https://cdn.jsdelivr.net/npm/three@0.186.0/build/three.module.min.js",
            "license": "MIT",
            "mediaType": "text/javascript",
            "kind": "runtime",
            "sha256": "6a238d5d0c711f1f008488aff06a2ab9ab478959842044d243e89c316f6a5fc2",
        },
        {
            "path": "assets/vendor/three/three.core.js",
            "source": "https://cdn.jsdelivr.net/npm/three@0.186.0/build/three.core.min.js",
            "license": "MIT",
            "mediaType": "text/javascript",
            "kind": "runtime-core",
            "sha256": "f3556fb8c9aff8fc6f8e090b918ae5d4e6b45152afb93815002d3319d875cdec",
        },
        {
            "path": "assets/vendor/three/LICENSE",
            "source": "https://cdn.jsdelivr.net/npm/three@0.186.0/LICENSE",
            "license": "MIT",
            "mediaType": "text/plain",
            "kind": "license",
            "sha256": "8b378ebe60e2fe500158cb0ac71cb5e8b7d92953c2abcc63a0eb90499653b5bc",
        },
        {
            "path": "assets/img/atlas/aux-publication.webp",
            "source": "https://bvconuycpdvgzbvbkijl.supabase.co/storage/v1/object/public/sizes/65d841-file-text/dynamic/200/color.webp",
            "license": "CC0-1.0",
            "mediaType": "image/webp",
            "kind": "publication",
            "sha256": "44ddc9bd59613090007d21219ca5a15d72e637bd68f2957401ee29444e59b600",
        },
        {
            "path": "assets/img/atlas/aux-project.webp",
            "source": "https://bvconuycpdvgzbvbkijl.supabase.co/storage/v1/object/public/sizes/56180e-lab/dynamic/200/color.webp",
            "license": "CC0-1.0",
            "mediaType": "image/webp",
            "kind": "project",
            "sha256": "b82ef15ec2cc1b0fefb39064647aad0f8347f8752c9e7c7faaeceb69941a1b4b",
        },
        {
            "path": "assets/img/atlas/aux-result.webp",
            "source": "https://bvconuycpdvgzbvbkijl.supabase.co/storage/v1/object/public/sizes/4a4275-chart/dynamic/200/color.webp",
            "license": "CC0-1.0",
            "mediaType": "image/webp",
            "kind": "result",
            "sha256": "e10fa9633c1b96641f57db06ccdd50267e982fcbf6ae363f68481d4b5b94dee1",
        },
        {
            "path": "assets/img/atlas/aux-code.webp",
            "source": "https://bvconuycpdvgzbvbkijl.supabase.co/storage/v1/object/public/sizes/ff5be0-tools/dynamic/200/color.webp",
            "license": "CC0-1.0",
            "mediaType": "image/webp",
            "kind": "code",
            "sha256": "9bc4a531c0d9019deade968486cfddc52a201205c60e1a1146b5a6218f905b61",
        },
        {
            "path": "assets/img/atlas/aux-evidence.webp",
            "source": "https://bvconuycpdvgzbvbkijl.supabase.co/storage/v1/object/public/sizes/39121b-medal/dynamic/200/color.webp",
            "license": "CC0-1.0",
            "mediaType": "image/webp",
            "kind": "evidence",
            "sha256": "b4665ea8df0ecdfb8d2d2cf4a48efed13e3810b69d244575ec2b1ec04f5b0966",
        },
    ],
}


def _validate_bytes(item: dict, payload: bytes) -> None:
    if not payload:
        raise ValueError(f"Empty asset: {item['path']}")
    media_type = item["mediaType"]
    if media_type == "image/webp" and not (
        payload[:4] == b"RIFF" and payload[8:12] == b"WEBP"
    ):
        raise ValueError(f"Invalid WebP signature: {item['path']}")
    if item["kind"] == "runtime" and b"WebGLRenderer" not in payload:
        raise ValueError("Downloaded Three.js module is not the expected distribution")
    if item["kind"] == "license" and b"MIT License" not in payload:
        raise ValueError("Downloaded Three.js license does not contain the MIT grant")


def _download(item: dict, target: Path, temporary: Path) -> None:
    request = urllib.request.Request(
        item["source"], headers={"User-Agent": "portfolio-atlas-asset-preparer/1.0"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = response.read()
    _validate_bytes(item, payload)
    temporary.parent.mkdir(parents=True, exist_ok=True)
    temporary.write_bytes(payload)
    target.parent.mkdir(parents=True, exist_ok=True)
    os.replace(temporary, target)


def _registry_records(root: Path, records: list[dict]) -> None:
    path = root / "docs/ASSET_SOURCES.json"
    registry = json.loads(path.read_text(encoding="utf-8"))
    for item in records:
        registry[item["path"]] = {
            "source": item["source"],
            "license": item["license"],
            "retrieved": RETRIEVED,
            "mediaType": item["mediaType"],
            "size": item["size"],
            "sha256": item["sha256"],
            "usage": "Research Evidence Atlas auxiliary asset" if item["kind"] not in {"runtime", "runtime-core", "license"} else "Local Research Evidence Atlas runtime",
        }
    path.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def prepare_assets(root: Path = ROOT, fetch: bool = False) -> list[dict]:
    records = []
    download_dir = root / ".preview/atlas-20261023/downloads"
    for item in ASSETS["items"]:
        target = root / item["path"]
        if fetch:
            temporary = download_dir / (target.name + ".tmp")
            _download(item, target, temporary)
        if not target.is_file():
            raise FileNotFoundError(f"Missing Atlas asset: {item['path']}")
        payload = target.read_bytes()
        _validate_bytes(item, payload)
        digest = hashlib.sha256(payload).hexdigest()
        if item.get("sha256") and digest != item["sha256"]:
            raise ValueError(f"SHA-256 mismatch: {item['path']}")
        records.append({**item, "size": len(payload), "sha256": digest, "retrieved": RETRIEVED})
    _registry_records(root, records)
    return records


def main() -> None:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--fetch", action="store_true")
    group.add_argument("--check", action="store_true")
    args = parser.parse_args()
    records = prepare_assets(ROOT, fetch=args.fetch)
    for item in records:
        print(f"{item['path']} {item['size']} bytes {item['sha256']}")


if __name__ == "__main__":
    main()
