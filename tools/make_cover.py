"""Render the LatinCy Installer cover: Gesner's shell four times, light to dark, and the title.

Layout of the 0.3.0 cover (assets/latincy-v0_3-cover.png): two brand-blue rules, the shell
stood upright and repeated left to right from faint to full, and the title under the lower
rule. The title is set as on the LatinCy Pipelines cover: the wordmark from
../latincy-logo/generate_logo.py (Lexend Bold, brand blue), then the version and the release's
nickname, lowercase and slanted (Lexend has no italic).

The plate is "Cancelli in buccino effigies", from Gesner's Historiae animalium liber IV, qui
est de piscium et aquatilium animantium natura (Frankfurt, 1604), p. 164; Smithsonian
Libraries scan via the Biodiversity Heritage Library, archive.org item ConradiGesnerimIVGess,
leaf 210. With no SOURCE, the script fetches that leaf (LEAF_URL), crops it to PLATE_BOX and
keeps the largest connected mass of ink (the shell), so scan specks fall away.

Rights (checked 2026-12-31): item metadata, field possible-copyright-status
(https://archive.org/metadata/ConradiGesnerimIVGess): "Public domain. The BHL considers that
this work is no longer under copyright protection." Basis: Gessner d. 1565; this edition 1604.
Credit: the README caption names the work and links the archive.org page.

    uv run --no-project --with pillow --with numpy --with scipy python tools/make_cover.py

Writes assets/latincy-v<version>-cover.png (dots as underscores), a new file per release so
that the README of each release on PyPI keeps its own cover.
"""

from __future__ import annotations

import argparse
import io
import sys
import tomllib
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[1]
LOGO_REPO = ROOT.parent / "latincy-logo"
sys.path.insert(0, str(LOGO_REPO))
import generate_logo as gl  # noqa: E402

LEAF_URL = "https://archive.org/download/ConradiGesnerimIVGess/page/leaf210.jpg"
PLATE_BOX = (860, 540, 2700, 1700)   # the shell on that leaf, lying on its side
LABEL = "installer"
NICKNAME = "cancellus"
COPIES = 4             # shells, faint to full
FAINT = 0.22           # ink strength of the first copy
RULE_Y = (0.10, 0.90)  # blue rules, fraction of the canvas height
RULE_X = 0.047         # rules' inset from the sides
SHELL_H = 0.62         # shell height, fraction of the canvas
SHELLS_W = 0.86        # width the four shells span
VERSION_FRAC = 0.62    # version and nickname size relative to the wordmark
TITLE_W = 0.50         # title width, fraction of the canvas


def _ink(img: Image.Image) -> Image.Image:
    mask = ImageOps.invert(img.convert("L")).point(lambda v: 255 if v > 20 else 0)
    return img.crop(mask.getbbox())


def plate(source: Path | None, lo: int = 100, hi: int = 165) -> Image.Image:
    """The shell as black on white, stood upright (spire at the top)."""
    if source:
        raw = Image.open(source).convert("L")
    else:
        with urllib.request.urlopen(LEAF_URL, timeout=120) as r:
            raw = Image.open(io.BytesIO(r.read())).convert("L").crop(PLATE_BOX)
    src = ImageOps.autocontrast(raw, cutoff=1)
    lut = [0 if v < lo else 255 if v > hi else int((v - lo) * 255 / (hi - lo)) for v in range(256)]
    clean = np.array(src.point(lut).filter(ImageFilter.MedianFilter(3)))
    joined = ndi.binary_closing(clean < 128, structure=np.ones((9, 9)))
    lab, n = ndi.label(joined)
    sizes = ndi.sum(joined, lab, range(1, n + 1))
    keep = ndi.binary_fill_holes(ndi.binary_dilation(lab == 1 + int(np.argmax(sizes)), iterations=4))
    shell = _ink(Image.fromarray(np.where(keep, clean, 255).astype(np.uint8)))
    return shell.rotate(90, expand=True, fillcolor=255)


def _slanted(text: str, font, fill, slant: float = 0.21):
    """Text sheared to the right (Lexend has no italic); returns the image and its baseline."""
    bb = ImageDraw.Draw(Image.new("RGB", (1, 1))).textbbox((0, 0), text, font=font, anchor="ls")
    h = bb[3] - bb[1]
    img = Image.new("RGB", (bb[2] - bb[0] + int(h * slant) + 4, h + 4), gl.BRAND_WHITE)
    base = 2 - bb[1]
    ImageDraw.Draw(img).text((2 - bb[0], base), text, font=font, fill=fill, anchor="ls")
    return img.transform(img.size, Image.AFFINE, (1, slant, -slant * base, 0, 1, 0),
                         resample=Image.BICUBIC, fillcolor=gl.BRAND_WHITE), base


def title(version: str, nickname: str, scale: float) -> Image.Image:
    """'LatinCy Installer  v0.4.1  cancellus' on one baseline."""
    wm = gl.horizontal(LABEL, scale=scale).convert("RGB")
    font = gl._font(scale)
    bb = gl._bbox(ImageDraw.Draw(Image.new("RGB", (1, 1))), gl.LATINCY, font)
    baseline = int(gl.PAD * scale) - bb[1] + font.getmetrics()[0]
    small = gl._font(scale * VERSION_FRAC)
    gap = int(font.size * 0.4)
    vtext = f"v{version}"
    vw = int(ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(vtext, font=small))
    nick, nbase = _slanted(nickname.lower(), small, gl.BRAND_BLACK)
    canvas = Image.new("RGB", (wm.width + 3 * gap + vw + nick.width, wm.height), gl.BRAND_WHITE)
    canvas.paste(wm, (0, 0))
    x = wm.width + gap
    ImageDraw.Draw(canvas).text((x, baseline), vtext, font=small, fill=gl.BRAND_BLACK, anchor="ls")
    canvas.paste(nick, (x + vw + gap, baseline - nbase))
    return _ink(canvas)


def cover(source: Path | None, version: str, nickname: str, size: int) -> Image.Image:
    S = size
    canvas = Image.new("RGB", (S, S), gl.BRAND_WHITE)
    d = ImageDraw.Draw(canvas)
    rule = max(2, int(S * 0.004))
    for fy in RULE_Y:
        y = int(S * fy)
        d.rectangle((int(S * RULE_X), y - rule // 2, S - int(S * RULE_X), y - rule // 2 + rule - 1),
                    fill=gl.BRAND_BLUE)

    shell = plate(source)
    h = int(S * SHELL_H)
    shell = shell.resize((int(shell.width * h / shell.height), h), Image.LANCZOS)
    span = int(S * SHELLS_W)
    step = (span - shell.width) / (COPIES - 1)
    x0 = (S - span) // 2
    y0 = int(S * (RULE_Y[0] + RULE_Y[1]) / 2) - h // 2
    layer = Image.new("L", (S, S), 255)
    for i in range(COPIES):
        strength = FAINT + (1 - FAINT) * i / (COPIES - 1)
        faded = shell.point(lambda v, a=strength: int(255 - (255 - v) * a))
        piece = Image.new("L", (S, S), 255)
        piece.paste(faded, (int(x0 + i * step), y0))
        layer = ImageChops.multiply(layer, piece)
    canvas = ImageChops.multiply(canvas, layer.convert("RGB"))

    probe = title(version, nickname, 1.0)
    t = title(version, nickname, TITLE_W * S / probe.width)
    ty = int(S * RULE_Y[1]) + (S - int(S * RULE_Y[1]) - t.height) // 2
    canvas.paste(t, ((S - t.width) // 2, ty))
    return canvas


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("source", type=Path, nargs="?", help="plate image (default: fetch LEAF_URL)")
    ap.add_argument("--version", help="default: [project] version in pyproject.toml")
    ap.add_argument("--nickname", default=NICKNAME)
    ap.add_argument("--size", type=int, default=1000)
    ap.add_argument("--out", type=Path, default=ROOT / "assets")
    args = ap.parse_args()
    version = args.version or tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    img = cover(args.source, version, args.nickname, args.size)
    out = args.out / f"latincy-v{version.replace('.', '_')}-cover.png"
    args.out.mkdir(parents=True, exist_ok=True)
    # greys and brand blue only: a 256-colour palette keeps it small in the sdist
    img.quantize(256, method=Image.Quantize.MEDIANCUT).save(out, optimize=True)
    print(out, img.size, f"v{version}", args.nickname)


if __name__ == "__main__":
    main()
