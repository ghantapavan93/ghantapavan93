"""Draw the contact buttons used in the README's closing section.

Each button is its own small SVG so the README can wrap it in a link (links
inside an SVG are not clickable on GitHub). The slate fill and light text read
well on both GitHub themes, so one file per button is enough.

    python scripts/build_buttons.py
"""

from __future__ import annotations

from pathlib import Path

from build_assets import ASSETS, SANS

OUT = ASSETS / "contact"
WIDTH, HEIGHT = 184, 46
FILL, STROKE, TEXT, ACCENT = "#182635", "#2E4259", "#E8EEF5", "#E9A16D"

# 16 x 16 icons, drawn in the accent colour.
ICONS = {
    "portfolio": (
        '<circle cx="8" cy="8" r="6.6" fill="none" stroke="{a}" stroke-width="1.4"/>'
        '<ellipse cx="8" cy="8" rx="2.9" ry="6.6" fill="none" stroke="{a}" stroke-width="1.2"/>'
        '<path d="M1.6 8H14.4M2.6 4.6H13.4M2.6 11.4H13.4" stroke="{a}" stroke-width="1.1"/>'
    ),
    "linkedin": (
        '<rect x="0.8" y="0.8" width="14.4" height="14.4" rx="3" fill="none" stroke="{a}" stroke-width="1.4"/>'
        '<path d="M4.6 6.8V11.6M4.6 4.4V4.5M7.4 11.6V6.8M7.4 8.6C7.4 7.4 8.3 6.7 9.4 6.7C10.6 6.7 11.4 7.4 11.4 8.8V11.6" '
        'fill="none" stroke="{a}" stroke-width="1.5" stroke-linecap="round"/>'
    ),
    "email": (
        '<rect x="0.8" y="2.6" width="14.4" height="10.8" rx="2" fill="none" stroke="{a}" stroke-width="1.4"/>'
        '<path d="M1.4 3.6L8 8.6L14.6 3.6" fill="none" stroke="{a}" stroke-width="1.4" stroke-linejoin="round"/>'
    ),
    # GitHub mark from Primer Octicons (MIT licence).
    "github": (
        '<path fill="{a}" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49'
        '-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87'
        ' 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21'
        ' 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82'
        ' 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016'
        ' 8c0-4.42-3.58-8-8-8z"/>'
    ),
}

LABELS = {"portfolio": "Portfolio", "linkedin": "LinkedIn", "email": "Email", "github": "GitHub"}


def button(name: str) -> str:
    icon = ICONS[name].format(a=ACCENT)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="{LABELS[name]}">
<title>{LABELS[name]}</title>
<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="12" fill="{FILL}" stroke="{STROKE}"/>
<g transform="translate(24 15)">{icon}</g>
<text x="52" y="28.5" fill="{TEXT}" style="font-family:{SANS};font-size:15px;font-weight:600">{LABELS[name]}</text>
<path d="M{WIDTH - 30} 18L{WIDTH - 24} 23L{WIDTH - 30} 28" fill="none" stroke="#7C8CA1" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""


# The three shortcuts under the hero: one way in for each kind of reader.
SHORTCUT_OUT = ASSETS / "start"
SHORTCUT_W, SHORTCUT_H = 260, 84
SHORTCUTS = {
    "quantum": ("PRODUCTION AI", "QUANTUM Health Coach", "The product I shipped", "#E9A16D"),
    "backstop": ("INDEPENDENT ENGINEERING", "Backstop", "What it caught in my own fix", "#83C5DC"),
    "collection": ("PRODUCT CURIOSITY", "12 products I built", "Industries I explore", "#6FD3A5"),
}


# The invitation inside the selected work: three places to try breaking what I built.
CHALLENGE_OUT = ASSETS / "challenge"
CHALLENGES = {
    "move-relay": ("CHALLENGE 01  /  MOVE RELAY", "Lose an order reply", "Then see if it books twice", "#83C5DC"),
    "verity": ("CHALLENGE 02  /  VERITY", "Catch a wrong conclusion", "Questions built to trick it", "#E9A16D"),
    "backstop": ("CHALLENGE 03  /  BACKSTOP", "Question my best fix", "Why I refused to ship it", "#F07C7C"),
}


def shortcut(kicker: str, title: str, line: str, accent: str) -> str:
    w, h = SHORTCUT_W, SHORTCUT_H
    mono = "ui-monospace, SFMono-Regular, 'SF Mono', 'Cascadia Mono', Menlo, Consolas, monospace"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{title}. {line}">
<title>{title}. {line}</title>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{FILL}" stroke="{STROKE}"/>
<rect x="0.5" y="16" width="3" height="{h - 32}" rx="1.5" fill="{accent}"/>
<text x="20" y="27" fill="{accent}" style="font-family:{mono};font-size:10.5px;font-weight:700;letter-spacing:1.4px">{kicker}</text>
<text x="20" y="50" fill="{TEXT}" style="font-family:{SANS};font-size:16px;font-weight:700">{title}</text>
<text x="20" y="69" fill="#B4C1CF" style="font-family:{SANS};font-size:13px">{line}</text>
<path d="M{w - 28} {h / 2 - 6}L{w - 22} {h / 2}L{w - 28} {h / 2 + 6}" fill="none" stroke="#7C8CA1" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for name in ICONS:
        (OUT / f"{name}.svg").write_text(button(name), encoding="utf-8")
    SHORTCUT_OUT.mkdir(exist_ok=True)
    for name, spec in SHORTCUTS.items():
        (SHORTCUT_OUT / f"{name}.svg").write_text(shortcut(*spec), encoding="utf-8")
    CHALLENGE_OUT.mkdir(exist_ok=True)
    for name, spec in CHALLENGES.items():
        (CHALLENGE_OUT / f"{name}.svg").write_text(shortcut(*spec), encoding="utf-8")
    print(f"Wrote {len(ICONS)} buttons, {len(SHORTCUTS)} shortcuts and {len(CHALLENGES)} challenges")


if __name__ == "__main__":
    main()
