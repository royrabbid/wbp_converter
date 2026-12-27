#!/usr/bin/env python3
"""Convert WebP images to JPG (default) or PNG.

The output is saved next to the input file (or in the folder given with
-p/--path) with the same name, e.g. photo.webp -> photo.jpg

With several files, such as folder/*, every .webp among them is converted and
everything else is ignored.

Usage:
    python webp_jpg.py path/to/image.webp
    python webp_jpg.py path/to/image.webp --format png
    python webp_jpg.py path/to/image.webp -f png
    python webp_jpg.py path/to/image.webp -p output/folder
    python webp_jpg.py path/to/folder/*
    python webp_jpg.py path/to/folder/* --delete
"""

import argparse
import glob
import os
import subprocess
import sys
from pathlib import Path


def ensure_pillow() -> None:
    """Install Pillow with pip if it's missing, then restart the script."""
    try:
        import PIL  # noqa: F401
        return
    except ImportError:
        pass

    # Guard against an endless restart loop if the install didn't take effect.
    if os.environ.get("WEBP_JPG_PILLOW_INSTALLED"):
        sys.exit("Error: Pillow was installed but still can't be imported. "
                 "Install it manually: python3 -m pip install Pillow")

    print("Pillow is not installed. Installing it now...", file=sys.stderr)
    pip = [sys.executable, "-m", "pip", "install", "Pillow"]
    in_venv = sys.prefix != sys.base_prefix

    result = subprocess.run(pip)
    if result.returncode != 0 and not in_venv:
        # Outside a virtual environment, retry as a per-user install
        # (no admin rights needed).
        result = subprocess.run(pip + ["--user"])
    if result.returncode != 0:
        sys.exit("Error: could not install Pillow automatically. "
                 "Install it manually: python3 -m pip install Pillow")

    print("Pillow installed. Restarting...", file=sys.stderr)
    os.environ["WEBP_JPG_PILLOW_INSTALLED"] = "1"
    os.execv(sys.executable, [sys.executable] + sys.argv)
#-------------------------------------------------------------

ensure_pillow()
#-------------------------------------------------------------
from PIL import Image  # noqa: E402
#-------------------------------------------------------------

SUFFIX = ""

#-------------------------------------------------------------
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

#-------------------------------------------------------------
def delete_original(src: Path, dst: Path) -> None:
    """Delete the original, but only if the new picture is complete."""
    if dst.samefile(src):
        return  # a WebP image that was called .jpg was replaced by the new one
    with Image.open(src) as old, Image.open(dst) as new:
        if getattr(old, "n_frames", 1) > 1:
            print(f"Kept: {src} (it is animated, and only its first picture was converted)")
            return
        new.load()
        if new.size != old.size:
            raise ValueError(f"{dst} is not complete, so the original was kept")
    src.unlink()
    print(f"Deleted: {src}")

#-------------------------------------------------------------
def convert_all(files: list[Path], fmt: str, out_dir: Path | None, delete: bool) -> int:
    """Convert every .webp in the list and ignore the rest. A picture that is
    already there is never replaced, because it may not come from here."""
    files = [f for f in files if f.suffix.lower() == ".webp" and f.is_file()]
    if not files:
        print("Error: there are no .webp files there", file=sys.stderr)
        return 1

    saved = skipped = failed = 0
    for src in files:
        dst = (out_dir or src.parent) / f"{src.stem}{SUFFIX}.{fmt}"
        if dst.exists():
            print(f"Skipped: {src} ({dst.name} already exists)")
            skipped += 1
            continue
        try:
            print(f"Saved: {convert(src, fmt, out_dir)}")
            if delete:
                delete_original(src, dst)
            saved += 1
        except Exception as exc:
            print(f"Error: {src}: {exc}", file=sys.stderr)
            failed += 1

    print(f"{saved} converted, {skipped} skipped, {failed} failed")
    return 1 if failed else 0

#-------------------------------------------------------------
def main() -> int:
    parser = argparse.ArgumentParser(description="Convert WebP images to JPG or PNG.")
    parser.add_argument(
        "files",
        nargs="+",
        metavar="file",
        help="path to the .webp file, or several, such as folder/*: "
             "then only the .webp files are converted",
    )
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
        help="folder to save the converted files in (default: same folder as the input); "
             "created if it does not exist",
    )
    parser.add_argument(
        "-d", "--delete",
        action="store_true",
        help="delete each original after it was converted",
    )
    args = parser.parse_args()

    # The shell already turns folder/* into a list of files. In quotes it doesn't.
    files = []
    for name in args.files:
        found = sorted(glob.glob(name)) if not os.path.exists(name) else []
        files += map(Path, found or [name])
    if len(files) > 1 or files[0].name != Path(args.files[0]).name:
        return convert_all(files, args.format, args.path, args.delete)

    file = files[0]
    if not file.is_file():
        print(f"Error: file not found: {file}", file=sys.stderr)
        return 1

    try:
        dst = convert(file, args.format, args.path)
        print(f"Saved: {dst}")
        if args.delete:
            delete_original(file, dst)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
