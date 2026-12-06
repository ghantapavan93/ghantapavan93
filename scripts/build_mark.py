"""Draw the personal mark ("Proof Path") as standalone files.

    python scripts/build_mark.py [path/to/chrome]

Writes:
  assets/mark/mark-dark.svg, mark-light.svg   the mark on each theme's background
  assets/mark/avatar.svg                      the GitHub avatar, a dark rounded tile
  assets/mark/avatar.png                      the same avatar at 460 px, for upload
                                              (only when a Chrome path is given)

The mark itself is defined once, in build_assets.MARK_PATH and build_assets.mark.
"""

from __future__ import annotations

import sys

from build_assets import ASSETS, THEMES, mark

OUT = ASSETS / "mark"
AVATAR_PX = 460


def mark_svg(theme: str, size: int = 64) -> str:
    c = THEMES[theme]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 64 64" '
            f'role="img" aria-label="Pavan\'s mark, a single line that ends in a checked point">'
            f'<title>Pavan\'s mark</title>'
            f'<rect width="64" height="64" rx="16" fill="{c["panel"]}" stroke="{c["line"]}"/>'
            f'{mark(0, 0, 64, c, bg=c["panel"])}</svg>\n')


def signoff_svg(theme: str) -> str:
    """The mark with my name beside it, for the end of the README."""
    c = THEMES[theme]
    sans = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Inter', Helvetica, Arial, sans-serif"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="150" height="44" viewBox="0 0 150 44" '
            f'role="img" aria-label="Pavan"><title>Pavan</title>'
            f'{mark(0, 0, 44, c, bg="none")}'
            f'<text x="50" y="29" fill="{c["text"]}" style="font-family:{sans};font-size:19px;font-weight:700">Pavan</text></svg>\n')


def avatar_svg() -> str:
    """Full bleed: GitHub crops the avatar to a circle, so the mark sits inside it."""
    c = THEMES["dark"]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{AVATAR_PX}" height="{AVATAR_PX}" viewBox="0 0 64 64">'
            f'<rect width="64" height="64" fill="{c["slate"]}"/>'
            f'{mark(5, 4, 54, c, bg=c["slate"])}</svg>\n')


def rasterize(svg_path, png_path, chrome: str) -> None:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=chrome)
        page = browser.new_page(viewport={"width": AVATAR_PX, "height": AVATAR_PX})
        page.goto(svg_path.as_uri())
        page.screenshot(path=str(png_path))
        browser.close()


def main(argv: list[str]) -> int:
    OUT.mkdir(exist_ok=True)
    for theme in THEMES:
        (OUT / f"mark-{theme}.svg").write_text(mark_svg(theme), encoding="utf-8")
        (OUT / f"signoff-{theme}.svg").write_text(signoff_svg(theme), encoding="utf-8")
    avatar = OUT / "avatar.svg"
    avatar.write_text(avatar_svg(), encoding="utf-8")
    if len(argv) > 1:
        rasterize(avatar, OUT / "avatar.png", argv[1])
    print(f"Wrote the mark to {OUT.relative_to(ASSETS.parent)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
