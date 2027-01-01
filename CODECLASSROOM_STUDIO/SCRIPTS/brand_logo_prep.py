#!/usr/bin/env python3
"""Prepare clean RGBA working copy of the authoritative CodeClassroom emblem.

Preserves EVERY pixel, color, proportion, and typography inside the golden
circular border of the supplied original artwork. Only the pure black outer
corner area outside the circular emblem is converted to clean alpha
transparency with soft anti-aliased feathering.
"""
from pathlib import Path
import hashlib
import numpy as np
from PIL import Image

STUDIO = Path(__file__).resolve().parent.parent
SRC = STUDIO / "BRAND" / "LOGO" / "codeclassroom_emblem.jpg"
DST = STUDIO / "BRAND" / "LOGO" / "codeclassroom_emblem_rgba.png"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_emblem_rgba() -> None:
    if not SRC.exists():
        raise FileNotFoundError(f"Original emblem not found: {SRC}")

    img = Image.open(SRC).convert("RGB")
    arr = np.array(img, dtype=np.float32)
    h, w, _ = arr.shape

    # Detect outer gold circle boundary cleanly by radial luminance profile
    cy, cx = h / 2.0, w / 2.0
    yy, xx = np.ogrid[:h, :w]
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)

    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    max_r = int(min(h, w) * 0.5)

    # Scan inward from edge to find where the bright golden rim begins
    outer_radius = max_r - 2
    for r in range(max_r - 1, int(max_r * 0.85), -1):
        ring = (dist >= r - 1) & (dist < r + 1)
        if ring.any() and np.percentile(lum[ring], 75) > 28:
            outer_radius = r + 3.0
            break

    # Build smooth anti-aliased circular alpha mask (preserve 100% inside rim)
    feather = 4.0
    alpha = np.clip((outer_radius - dist) / feather, 0.0, 1.0)

    # Subtle cleanup for stray pure-black pixels just outside edge
    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[:, :, :3] = arr.astype(np.uint8)
    rgba[:, :, 3] = (alpha * 255.0).astype(np.uint8)

    out = Image.fromarray(rgba, mode="RGBA")
    DST.parent.mkdir(parents=True, exist_ok=True)
    out.save(DST, format="PNG", optimize=True)
    print(f"Prepared emblem RGBA: {DST} ({w}x{h}), outer_radius={outer_radius:.1f}px")
    print(f"Source SHA256: {sha256(SRC)}")
    print(f"Output SHA256: {sha256(DST)}")


if __name__ == "__main__":
    build_emblem_rgba()
