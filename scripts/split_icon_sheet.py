#!/usr/bin/env python3
"""Split an icon sheet into transparent PNG icon assets."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image


def alpha_from_light_background(image: Image.Image, threshold: int, gain: float) -> Image.Image:
    rgba = image.convert("RGBA")
    pixels = rgba.load()
    width, height = rgba.size

    for y in range(height):
        for x in range(width):
            r, g, b, a0 = pixels[x, y]
            luminance = 0.299 * r + 0.587 * g + 0.114 * b
            alpha = min(a0, int(max(0, min(255, (threshold - luminance) * gain))))
            if alpha < 12:
                alpha = 0
            pixels[x, y] = (23, 22, 21, alpha)

    return rgba


def trim(image: Image.Image, padding: int) -> Image.Image:
    bbox = image.getchannel("A").getbbox()
    if not bbox:
        return image

    left, top, right, bottom = bbox
    width, height = image.size
    return image.crop(
        (
            max(0, left - padding),
            max(0, top - padding),
            min(width, right + padding),
            min(height, bottom + padding),
        )
    )


def upscale(image: Image.Image, target: int | None) -> Image.Image:
    if not target:
        return image

    width, height = image.size
    longest = max(width, height)
    if longest >= target:
        return image

    scale = target / longest
    size = (round(width * scale), round(height * scale))
    return image.resize(size, Image.Resampling.LANCZOS)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sheet", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--names", required=True, help="Comma-separated names in row-major order.")
    parser.add_argument("--cols", required=True, type=int)
    parser.add_argument("--rows", required=True, type=int)
    parser.add_argument("--padding", type=int, default=12)
    parser.add_argument("--threshold", type=int, default=238)
    parser.add_argument("--gain", type=float, default=4.8)
    parser.add_argument("--remove-light-background", action="store_true")
    parser.add_argument("--upscale-to", type=int, default=None, help="Upscale icons so the longest side reaches this many pixels.")
    args = parser.parse_args()

    names = [name.strip() for name in args.names.split(",") if name.strip()]
    expected = args.cols * args.rows
    if len(names) != expected:
        raise SystemExit(f"Expected {expected} names for {args.cols}x{args.rows}, got {len(names)}.")

    sheet = Image.open(args.sheet).convert("RGBA")
    cell_w = sheet.width / args.cols
    cell_h = sheet.height / args.rows
    args.out.mkdir(parents=True, exist_ok=True)

    for index, name in enumerate(names):
        col = index % args.cols
        row = index // args.cols
        box = (
            round(col * cell_w),
            round(row * cell_h),
            round((col + 1) * cell_w),
            round((row + 1) * cell_h),
        )
        icon = sheet.crop(box)
        if args.remove_light_background:
            icon = alpha_from_light_background(icon, args.threshold, args.gain)
        icon = trim(icon, args.padding)
        icon = upscale(icon, args.upscale_to)
        icon.save(args.out / f"{name}.png")


if __name__ == "__main__":
    main()
