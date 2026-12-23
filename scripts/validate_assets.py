#!/usr/bin/env python3
"""Validate catalog coverage, hashes, image dimensions and review metadata."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

spec = importlib.util.spec_from_file_location("register_assets", Path(__file__).with_name("register_assets.py"))
register_assets = importlib.util.module_from_spec(spec)
spec.loader.exec_module(register_assets)
image_info = register_assets.image_info

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
FORMATS = {"png", "jpg", "jpeg", "webp", "gif"}


def main() -> int:
    manifest = json.loads((ASSETS / "manifest.json").read_text(encoding="utf-8"))
    entries = manifest["assets"]
    assert manifest["schema_version"] == 2, "Catalog schema must be version 2"
    assert manifest["asset_count"] == len(entries), "asset_count does not match entries"
    catalogued = set()
    hashes = set()
    errors = []

    for item in entries:
        path = ASSETS.parent / item["file"]
        relative = item["file"]
        if not path.is_file() or ASSETS not in path.parents:
            errors.append(f"Missing or out-of-assets file: {relative}")
            continue
        if relative in catalogued:
            errors.append(f"Duplicate catalog path: {relative}")
        catalogued.add(relative)
        if item["sha256"] in hashes:
            errors.append(f"Duplicate image content: {relative}")
        hashes.add(item["sha256"])
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != item["sha256"] or len(data) != item["bytes"]:
            errors.append(f"Hash or byte size mismatch: {relative}")
        try:
            fmt, width, height = image_info(data)
        except ValueError as exc:
            errors.append(f"{relative}: {exc}")
        else:
            expected_fmt = "jpg" if item["format"] == "jpeg" else item["format"]
            if (fmt, width, height) != (expected_fmt, item["width"], item["height"]):
                errors.append(f"Format or dimensions mismatch: {relative}")
        if item.get("truth_status") == "real-sanitized" and item.get("privacy_status") != "reviewed":
            errors.append(f"Real screenshot lacks privacy review: {relative}")
        if item.get("category") == "user-input" and item.get("truth_status") == "real-sanitized" and item.get("rights_status") != "client-authorized":
            errors.append(f"Real user input lacks client authorization: {relative}")
        for field in ("batch", "category", "truth_status", "privacy_status", "rights_status", "source"):
            if not item.get(field):
                errors.append(f"Missing {field}: {relative}")

    discovered = {
        path.relative_to(ROOT).as_posix()
        for path in ASSETS.rglob("*")
        if path.is_file() and path.suffix.lower().lstrip(".") in FORMATS
    }
    for relative in sorted(discovered - catalogued):
        errors.append(f"Image is not catalogued: {relative}")
    for relative in sorted(catalogued - discovered):
        errors.append(f"Catalog entry has no discoverable image: {relative}")

    if errors:
        raise SystemExit("Asset validation failed:\n- " + "\n- ".join(errors))
    print(f"Asset catalog valid: {len(entries)} files, all hashes, dimensions and review fields verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
