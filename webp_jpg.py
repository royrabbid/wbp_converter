#!/usr/bin/env python3
"""Convert a WebP image to JPG (default) or PNG.

The output is saved next to the input file (or in the folder given with
-p/--path) with the suffix "_wbpconverte", e.g. photo.webp -> photo_wbpconverte.jpg

Usage:
    python webp_jpg.py path/to/image.webp
    python webp_jpg.py path/to/image.webp --format png
    python webp_jpg.py path/to/image.webp -f png
    python webp_jpg.py path/to/image.webp -p output/folder
"""

import argparse
import sys
from pathlib import Path

from PIL import Image

SUFFIX = "_wbpconverte"


def convert(src: Path, fmt: str, out_dir: Path | None = None) -> Path:
    if out_dir is None:
        out_dir = src.parent
    elif out_dir.exists() and not out_dir.is_dir():
        raise ValueError(f"output path is not a folder: {out_dir}")
    dst = out_dir / f"{src.stem}{SUFFIX}.{fmt}"

    with Image.open(src) as img:
        if img.format != "WEBP":
            raise ValueError(f"{src} is not a WebP image (detected: {img.format})")

        if fmt == "jpg":
            # JPEG has no alpha channel: flatten transparency onto white.
            if img.mode in ("RGBA", "LA", "P"):
                img = img.convert("RGBA")
                background = Image.new("RGB", img.size, (255, 255, 255))
                background.paste(img, mask=img.getchannel("A"))
                img = background
            else:
                img = img.convert("RGB")
            out_dir.mkdir(parents=True, exist_ok=True)
            img.save(dst, "JPEG", quality=95)
        else:
            out_dir.mkdir(parents=True, exist_ok=True)
            img.save(dst, "PNG")

    return dst


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert a WebP image to JPG or PNG.")
    parser.add_argument("file", type=Path, help="path to the .webp file")
    parser.add_argument(
        "-f", "--format",
        choices=["jpg", "png"],
        default="jpg",
        type=str.lower,
        help="output format (default: jpg)",
    )
    parser.add_argument(
        "-p", "--path",
        type=Path,
        help="folder to save the converted file in (default: same folder as the input); "
             "created if it does not exist",
    )
    args = parser.parse_args()

    if not args.file.is_file():
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 1

    try:
        dst = convert(args.file, args.format, args.path)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Saved: {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
