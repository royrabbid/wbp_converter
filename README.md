# WebP Converter

A small command-line tool that converts WebP images to **JPG** (default) or **PNG**.

## Download

```bash
git clone https://github.com/royrabbid/wbp_converter.git
cd wbp_converter
python3 webp_jpg.py photo.webp
```

It's a single Python script, so there is nothing to build. To update later, run `git pull`.

### Install as a command (optional)

To use it from any folder, copy it to `~/.local/bin`:

```bash
install -Dm755 webp_jpg.py ~/.local/bin/webp_jpg
webp_jpg photo.webp
```

If the command isn't found, `~/.local/bin` isn't in your `PATH` yet: log out and back in, or add it.
Run the `install` line again after a `git pull`. To uninstall: `rm ~/.local/bin/webp_jpg`.

## Requirements

- Python 3.10 or newer
- [Pillow](https://pypi.org/project/pillow/), which is installed automatically

If Pillow is missing, the script installs it with pip the first time you run it, then continues. In a virtual environment it installs Pillow there. Otherwise it tries a normal install and falls back to a per-user install (`--user`) if that fails.

First run without Pillow:
```
$ python3 webp_jpg.py photo.webp
Pillow is not installed. Installing it now...
...
Successfully installed Pillow-12.3.0
Pillow installed. Restarting...
Saved: photo_wbpconverte.jpg
```

Later runs skip this step. If the automatic install doesn't work (for example, because pip isn't available), install it manually:

```bash
python3 -m pip install Pillow
```

## Usage

```bash
python3 webp_jpg.py <file> [-f {jpg,png}] [-p <folder>]
```

| Argument | Description |
|---|---|
| `file` | Path to the `.webp` image to convert (required) |
| `-f`, `--format` | Output format: `jpg` (default) or `png` |
| `-p`, `--path` | Folder to save the converted file in. Default: the same folder as the input. The folder is created if it doesn't exist. |

The converted file keeps the original name and adds the suffix `_wbpconverte`:

```
photo.webp  ->  photo_wbpconverte.jpg
```

## Examples

Convert to JPG, saved next to the original:
```bash
python3 webp_jpg.py photo.webp
# Saved: photo_wbpconverte.jpg
```

Convert to PNG:
```bash
python3 webp_jpg.py photo.webp -f png
# Saved: photo_wbpconverte.png
```

Save the result in another folder:
```bash
python3 webp_jpg.py photo.webp -p ~/Pictures/converted
# Saved: /home/you/Pictures/converted/photo_wbpconverte.jpg
```

Combine both options:
```bash
python3 webp_jpg.py photo.webp --format png --path output
# Saved: output/photo_wbpconverte.png
```

Show help:
```bash
python3 webp_jpg.py --help
```

## Notes

- **Transparency:** JPG doesn't support transparency, so transparent areas become white. Use `-f png` to keep them.
- **Quality:** JPG files are saved at quality 95.
- **Overwriting:** if a converted file with the same name already exists, it is replaced.
- **Errors:** the script stops with a message if the file doesn't exist, isn't a WebP image, or if `--path` points to a file instead of a folder.

## License

Copyright (C) 2026 Rod (royrabbid)

WebP Converter is free software: you can use, share and change it under the terms of
the [GNU General Public License](LICENSE), version 3 or, at your option, any later
version. If you share a changed version, it must stay free under the same license,
with its source code available. It comes with no warranty.
