"""Prepare my logo for the profile, from the original artwork.

    python scripts/build_mark.py art/logo-artwork.png

The artwork is the same file I upload as my GitHub avatar. This script crops it
to a tight square around the drawing and writes:

  assets/mark/logo.png               512 px, used by the hero and the sign-off
  assets/mark/signoff-dark.svg       the logo with my name, for the README's end
  assets/mark/signoff-light.svg

Run it again whenever the artwork changes, then run build_assets.py.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

from build_assets import ASSETS, LOGO, SANS, THEMES, logo_mark

LOGO_PX = 512
PADDING = 0.09        # space kept around the drawing, as a share of its size
INK_THRESHOLD = 60    # red channel above this counts as part of the drawing


def crop_logo(source: Path) -> Image.Image:
    """Find the drawing on the dark background and cut a square around it."""
    image = Image.open(source).convert("RGB")
    mask = image.getchannel("R").point(lambda v: 255 if v > INK_THRESHOLD else 0)
    left, top, right, bottom = mask.getbbox()
    cx, cy = (left + right) / 2, (top + bottom) / 2
    half = max(right - left, bottom - top) * (0.5 + PADDING)
    square = image.crop((round(cx - half), round(cy - half), round(cx + half), round(cy + half)))
    return square.resize((LOGO_PX, LOGO_PX), Image.LANCZOS)


def signoff_svg(theme: str) -> str:
    c = THEMES[theme]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="150" height="44" viewBox="0 0 150 44" role="img" aria-label="Pavan"><title>Pavan</title>'
            f'{logo_mark(0, 0, 44)}'
            f'<text x="56" y="29" fill="{c["text"]}" style="font-family:{SANS};font-size:19px;font-weight:700">Pavan</text></svg>\n')


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(f"usage: {argv[0]} path/to/logo-artwork.png", file=sys.stderr)
        return 2
    LOGO.parent.mkdir(exist_ok=True)
    crop_logo(Path(argv[1])).save(LOGO, optimize=True)
    for theme in THEMES:
        (LOGO.parent / f"signoff-{theme}.svg").write_text(signoff_svg(theme), encoding="utf-8")
    print(f"Wrote {LOGO.relative_to(ASSETS.parent)} and the sign-off")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
