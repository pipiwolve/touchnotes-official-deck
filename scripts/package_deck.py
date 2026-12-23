#!/usr/bin/env python3
"""Package a local-asset HTML deck into one portable HTML file.

Usage:
  python3 -I scripts/package_deck.py starter.html dist/deck.html

Run with --force to replace an existing output file. No third-party packages.
"""
from __future__ import annotations

import argparse
import base64
import mimetypes
from pathlib import Path
import re
import sys


def local_file(base: Path, reference: str) -> Path:
    path = (base / reference).resolve()
    if base not in path.parents or not path.is_file():
        raise ValueError(f"Missing or out-of-library asset: {reference}")
    return path


def package(source: Path) -> str:
    base = source.parent.resolve()
    html = source.read_text(encoding="utf-8")

    def inline_css(match: re.Match[str]) -> str:
        tag = match.group(0)
        href = re.search(r"\bhref=(['\"])([^'\"]+)\1", tag)
        if not href or re.match(r"(?:https?:)?//", href.group(2)):
            return tag
        path = local_file(base, href.group(2))
        return "<style>\n" + path.read_text(encoding="utf-8") + "\n</style>"

    html = re.sub(r"<link\b[^>]*\brel=(['\"])stylesheet\1[^>]*>", inline_css, html, flags=re.I)

    def inline_image(match: re.Match[str]) -> str:
        reference = match.group(3)
        path = local_file(base, reference)
        mime = mimetypes.guess_type(path.name)[0]
        if mime not in {"image/png", "image/jpeg", "image/gif", "image/webp", "image/svg+xml"}:
            raise ValueError(f"Unsupported image type: {reference}")
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
        return f'{match.group(1)}{match.group(2)}data:{mime};base64,{encoded}{match.group(2)}'

    html = re.sub(
        r"(<img\b[^>]*?\bsrc=)(['\"])(?!data:|https?:|//)([^'\"]+)\2",
        inline_image,
        html,
        flags=re.I,
    )
    return html


def validate(html: str) -> tuple[int, int]:
    slides = len(re.findall(r"<section\b[^>]*\bclass=(['\"])[^'\"]*\bslide\b", html, flags=re.I))
    pages = [(int(a), int(b)) for a, b in re.findall(r"<span>(\d+)\s*/\s*(\d+)</span>", html)]
    if slides < 1:
        raise ValueError("No .slide sections found")
    if pages != [(n, slides) for n in range(1, slides + 1)]:
        raise ValueError(f"Footer page numbers must be 1..{slides} with the same total")
    if re.search(r"<script\b[^>]*\bsrc=", html, flags=re.I):
        raise ValueError("External scripts are not allowed")
    if re.search(r"<link\b[^>]*\brel=(['\"])stylesheet\1", html, flags=re.I):
        raise ValueError("Unpacked stylesheet link remains")
    external_images = re.findall(r"<img\b[^>]*\bsrc=(['\"])(?!data:)([^'\"]+)\1", html, flags=re.I)
    if external_images:
        raise ValueError(f"Unpacked image references: {external_images}")
    images = re.findall(r"<img\b[^>]*>", html, flags=re.I)
    if any(not re.search(r"\balt=(['\"])[^'\"]*\1", image) for image in images):
        raise ValueError("Every img needs an alt attribute")
    return slides, len(images)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    if args.output.exists() and not args.force:
        parser.error(f"Output exists: {args.output}; pass --force to replace it")
    html = package(args.source.resolve())
    slides, images = validate(html)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(html, encoding="utf-8")
    print(f"Packaged {args.output} | {slides} slides | {images} embedded images | {args.output.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
