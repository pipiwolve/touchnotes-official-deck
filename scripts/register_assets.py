#!/usr/bin/env python3
"""Copy reviewed images into a dated batch and register them in assets/manifest.json."""
from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "assets" / "manifest.json"
MAX_BYTES = 25 * 1024 * 1024
FORMATS = {"png", "jpg", "jpeg", "webp", "gif"}
CATEGORIES = {"official", "product", "cases", "user-input", "api-evidence", "mvp", "other"}
TRUTH = {"official", "real-sanitized", "mock", "planning"}
PRIVACY = {"not-applicable", "reviewed"}
RIGHTS = {"official", "internal", "client-authorized", "public"}


def image_info(data: bytes) -> tuple[str, int, int]:
    if data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) >= 24:
        return "png", int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    if data[:6] in {b"GIF87a", b"GIF89a"} and len(data) >= 10:
        return "gif", int.from_bytes(data[6:8], "little"), int.from_bytes(data[8:10], "little")
    if data.startswith(b"\xff\xd8"):
        pos = 2
        while pos + 9 < len(data):
            if data[pos] != 0xFF:
                pos += 1
                continue
            marker = data[pos + 1]
            pos += 2
            if marker in {0xD8, 0xD9} or 0xD0 <= marker <= 0xD7:
                continue
            length = int.from_bytes(data[pos:pos + 2], "big")
            if length < 2 or pos + length > len(data):
                break
            if marker in {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}:
                return "jpg", int.from_bytes(data[pos + 5:pos + 7], "big"), int.from_bytes(data[pos + 3:pos + 5], "big")
            pos += length
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP" and len(data) >= 30:
        kind = data[12:16]
        if kind == b"VP8X":
            return "webp", 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
        if kind == b"VP8 " and data[23:26] == b"\x9d\x01\x2a":
            return "webp", int.from_bytes(data[26:28], "little") & 0x3FFF, int.from_bytes(data[28:30], "little") & 0x3FFF
        if kind == b"VP8L" and data[20] == 0x2F:
            bits = int.from_bytes(data[21:25], "little")
            return "webp", (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    raise ValueError("Unsupported or damaged image; use PNG, JPEG, GIF or WebP")


def slug(value: str) -> str:
    result = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return result[:60] or "image"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--batch", required=True, help="Batch ID such as 2026-12-touchnotes-multimodal")
    parser.add_argument("--category", required=True, choices=sorted(CATEGORIES))
    parser.add_argument("--truth", required=True, choices=sorted(TRUTH))
    parser.add_argument("--privacy", required=True, choices=sorted(PRIVACY))
    parser.add_argument("--rights", required=True, choices=sorted(RIGHTS))
    parser.add_argument("--source", required=True, help="Short source description without local paths or personal names")
    parser.add_argument("--alt", required=True, help="Shared alternative text; register different cases in separate runs")
    parser.add_argument("--api", default="", help="Related API or capability, optional")
    parser.add_argument("--tags", default="", help="Comma-separated tags")
    args = parser.parse_args()
    if not re.fullmatch(r"\d{4}-\d{2}-[a-z0-9-]+", args.batch):
        parser.error("--batch must look like YYYY-MM-project-phase")
    if args.truth == "real-sanitized" and args.privacy != "reviewed":
        parser.error("Real screenshots require --privacy reviewed after visual redaction review")
    if args.category == "user-input" and args.truth == "real-sanitized" and args.rights != "client-authorized":
        parser.error("Real user inputs require --rights client-authorized")
    if Path(args.source).is_absolute() or "/Users/" in args.source:
        parser.error("--source must not contain a local path")

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assets = manifest["assets"]
    by_hash = {item["sha256"]: item for item in assets}
    if args.batch not in manifest.get("batches", []):
        manifest.setdefault("batches", []).append(args.batch)
        manifest["batches"].sort()
    target_dir = ROOT / "assets" / "batches" / args.batch / args.category
    target_dir.mkdir(parents=True, exist_ok=True)
    registered = 0

    for source in args.files:
        if not source.is_file():
            raise ValueError(f"Missing input: {source}")
        data = source.read_bytes()
        if len(data) > MAX_BYTES:
            raise ValueError(f"Image exceeds 25 MiB; optimize or use Git LFS before registering: {source}")
        fmt, width, height = image_info(data)
        if width < 1 or height < 1:
            raise ValueError(f"Invalid dimensions: {source}")
        digest = hashlib.sha256(data).hexdigest()
        if digest in by_hash:
            existing = by_hash[digest]
            used = existing.setdefault("also_used_in", [])
            if args.batch != existing["batch"] and args.batch not in used:
                used.append(args.batch)
                used.sort()
            print(f"Already retained: {source} -> {existing['file']}")
            continue
        extension = "jpg" if fmt == "jpeg" else fmt
        if source.suffix.lower().lstrip(".") not in {extension, "jpeg" if extension == "jpg" else extension}:
            raise ValueError(f"File extension does not match image content: {source}")
        name = f"{date.today():%Y%m%d}-{digest[:10]}-{slug(source.stem)}.{extension}"
        target = target_dir / name
        if target.exists():
            raise ValueError(f"Refusing to overwrite: {target}")
        shutil.copyfile(source, target)
        relative = target.relative_to(ROOT).as_posix()
        item = {
            "id": digest[:16],
            "file": relative,
            "batch": args.batch,
            "category": args.category,
            "format": extension,
            "width": width,
            "height": height,
            "bytes": len(data),
            "sha256": digest,
            "registered_at": date.today().isoformat(),
            "source": args.source,
            "alt": args.alt,
            "truth_status": args.truth,
            "privacy_status": args.privacy,
            "rights_status": args.rights,
            "related_api": args.api,
            "tags": [tag.strip() for tag in args.tags.split(",") if tag.strip()],
        }
        assets.append(item)
        by_hash[digest] = item
        registered += 1
        print(f"Registered: {relative}")

    assets.sort(key=lambda item: item["file"])
    manifest["asset_count"] = len(assets)
    manifest["schema_version"] = 2
    manifest["updated_at"] = date.today().isoformat()
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Catalog updated: {registered} new files, {len(assets)} total assets")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}")
        raise SystemExit(1)
