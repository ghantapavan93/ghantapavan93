"""Compose the 100 Miles of Summer App Store screens into one image.

Input: the published App Store screenshots saved in assets/app/
(home.png, leaderboard.png, events.png). Output: assets/app-showcase.png,
three phones side by side on a transparent background so it sits well on
GitHub's light and dark themes.

    python scripts/build_app_showcase.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ASSETS = Path(__file__).resolve().parent.parent / "assets"
SOURCE = ASSETS / "app"
OUTPUT = ASSETS / "app-showcase.png"

# Left to right. The middle phone is drawn larger and in front.
SCREENS = ["leaderboard.png", "home.png", "events.png"]
SIDE_SCALE = 0.86
SIDE_DROP = 70            # how far the side phones sit below the middle one
OVERLAP = 40              # side phones tuck slightly behind the middle one
BEZEL = 14
SCREEN_RADIUS = 56
BEZEL_COLOR = (24, 24, 27, 255)
EDGE_COLOR = (63, 63, 70, 255)
FINAL_WIDTH = 1200


def rounded_mask(size: tuple[int, int], radius: int) -> Image.Image:
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return mask


def phone(screen_path: Path, scale: float) -> Image.Image:
    """Wrap one screenshot in a simple rounded phone frame with a soft shadow."""
    screen = Image.open(screen_path).convert("RGBA")
    screen = screen.resize((round(screen.width * scale), round(screen.height * scale)), Image.LANCZOS)
    bezel = round(BEZEL * scale)
    radius = round(SCREEN_RADIUS * scale)
    body_size = (screen.width + bezel * 2, screen.height + bezel * 2)

    body = Image.new("RGBA", body_size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(body)
    draw.rounded_rectangle((0, 0, body_size[0] - 1, body_size[1] - 1), radius=radius + bezel,
                           fill=BEZEL_COLOR, outline=EDGE_COLOR, width=2)
    body.paste(screen, (bezel, bezel), rounded_mask(screen.size, radius))

    # Shadow canvas is padded so the blur has room to spread.
    pad = 40
    canvas = Image.new("RGBA", (body_size[0] + pad * 2, body_size[1] + pad * 2), (0, 0, 0, 0))
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        (pad, pad + 18, pad + body_size[0], pad + body_size[1] + 18), radius=radius + bezel, fill=(0, 0, 0, 90))
    canvas = Image.alpha_composite(canvas, shadow.filter(ImageFilter.GaussianBlur(22)))
    canvas.alpha_composite(body, (pad, pad))
    return canvas


def main() -> None:
    missing = [name for name in SCREENS if not (SOURCE / name).exists()]
    if missing:
        raise SystemExit(f"Missing screenshots in {SOURCE}: {', '.join(missing)}")

    left, middle, right = (
        phone(SOURCE / name, 1.0 if i == 1 else SIDE_SCALE) for i, name in enumerate(SCREENS)
    )
    width = left.width + middle.width + right.width - OVERLAP * 2
    height = max(middle.height, left.height + SIDE_DROP)
    sheet = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    sheet.alpha_composite(left, (0, SIDE_DROP))
    sheet.alpha_composite(right, (width - right.width, SIDE_DROP))
    sheet.alpha_composite(middle, (left.width - OVERLAP, 0))

    final_height = round(height * FINAL_WIDTH / width)
    sheet = sheet.resize((FINAL_WIDTH, final_height), Image.LANCZOS)
    sheet.save(OUTPUT, optimize=True)
    print(f"Wrote {OUTPUT.name} {sheet.size} {OUTPUT.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
