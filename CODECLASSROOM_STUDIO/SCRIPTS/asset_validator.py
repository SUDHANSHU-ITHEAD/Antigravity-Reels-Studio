#!/usr/bin/env python3
"""Validate CodeClassroom studio assets, logo checksums, fonts, and palette."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

STUDIO = Path(__file__).resolve().parent.parent


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    errors = []
    warnings = []

    print("=== CODECLASSROOM ASSET VALIDATOR ===")
    # 1. Check original logo checksums
    cs_file = STUDIO / "BACKUPS" / "CHECKSUMS.sha256"
    if not cs_file.exists():
        errors.append("Missing BACKUPS/CHECKSUMS.sha256")
    else:
        for line in cs_file.read_text().strip().splitlines():
            expected, fpath = line.split(None, 1)
            p = Path(fpath)
            if not p.exists():
                errors.append(f"Missing checksummed asset: {p}")
            elif sha256(p) != expected:
                errors.append(f"Checksum mismatch: {p}")
            else:
                print(f"[OK] Checksum verified: {p.name}")

    # 2. Check RGBA emblem
    rgba = STUDIO / "BRAND" / "LOGO" / "codeclassroom_emblem_rgba.png"
    if rgba.exists():
        print(f"[OK] Emblem RGBA ready: {rgba.name} ({rgba.stat().st_size:,} bytes)")
    else:
        warnings.append("codeclassroom_emblem_rgba.png not yet generated")

    # 3. Check official fonts
    required_fonts = [
        "Montserrat-ExtraBold-Static.ttf",
        "Poppins-Regular.ttf",
        "Poppins-SemiBold.ttf",
        "Poppins-Bold.ttf",
        "JetBrainsMono-Regular.ttf",
        "JetBrainsMono-Bold.ttf",
    ]
    for fn in required_fonts:
        fp = STUDIO / "BRAND" / "FONTS" / fn
        if fp.exists() and fp.stat().st_size > 10_000:
            print(f"[OK] Font verified: {fn} ({fp.stat().st_size // 1024} KB)")
        else:
            errors.append(f"Missing or invalid font: {fn}")

    # 4. Check brand palette JSON
    pal = STUDIO / "BRAND" / "COLOURS" / "brand_palette.json"
    if pal.exists():
        data = json.loads(pal.read_text())
        print(f"[OK] Brand palette loaded: {len(data['colors'])} tokens")
    else:
        errors.append("Missing brand_palette.json")

    # 5. Check CLI toolchain
    for tool in ["ffmpeg", "ffprobe", "blender", "sox", "convert"]:
        path = shutil.which(tool)
        if path:
            print(f"[OK] Tool found: {tool} -> {path}")
        else:
            warnings.append(f"CLI tool missing from PATH: {tool}")

    print("\n--- SUMMARY ---")
    print(f"Errors: {len(errors)} | Warnings: {len(warnings)}")
    for w in warnings:
        print(f"  [WARN] {w}")
    for e in errors:
        print(f"  [ERR]  {e}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
