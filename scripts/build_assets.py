"""Generate the animated SVGs used by the profile README.

Edit the HERO_*, CASE_FILES and SHELF data below, then run:

    python scripts/build_assets.py

Output goes to assets/. The SVGs use only system fonts and inline CSS/SMIL,
because GitHub serves README images through a proxy that blocks external
fonts and scripts.
"""

from __future__ import annotations

import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

ASSETS = Path(__file__).resolve().parent.parent / "assets"

MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

# GitHub dark palette, so the panels feel native on github.com.
BG = "#0d1117"
BORDER = "#30363d"
TEXT = "#e6edf3"
SOFT = "#c9d1d9"
DIM = "#7d8590"
GREEN = "#3fb950"
RED = "#f85149"
AMBER = "#d29922"
CYAN = "#39c5cf"
VIOLET = "#a78bfa"
BLUE = "#58a6ff"
PINK = "#f778ba"
ORANGE = "#ffa657"

# --------------------------------------------------------------------------
# Hero: a terminal that prints who I am, line by line.
# --------------------------------------------------------------------------

HERO_NAME = "Pavankalyan Ghanta"
HERO_TAGLINE = "I ship AI products people use, and I make them check their own work."
HERO_SUBLINE = "Full Stack AI Engineer at 100 Miles of Summer. Product explorer everywhere else."
HERO_COMMAND = "pavan --whoami"

# (headline, tag on the right, evidence)
HERO_LINES = [
    (
        "shipping an AI coach to real members",
        "100 Miles of Summer",
        "QUANTUM Health Coach, live inside our iOS and Android apps",
    ),
    (
        "people actually use it",
        "reach",
        "10,000+ subscribers today, rolling out to a 270,000 person community",
    ),
    (
        "the model never gets the last word",
        "every product",
        "the model proposes, code verifies, a person decides",
    ),
    (
        "builds wherever the problem lives",
        "range",
        "health, legal, retail, insurance, utilities, restaurants and more",
    ),
]

HERO_STATUS = "SHIPPING"
HERO_STATUS_NOTE = "every claim below links to something you can run ↓"


def _fade(delay: float) -> str:
    """Attributes that fade an element in after `delay` seconds."""
    return f'class="in" style="animation-delay:{delay:.2f}s"'


def build_hero() -> str:
    width, height = 960, 580
    x = 48
    tag_x = width - 48

    # Typing animation for the command: reveal one character per step.
    char_w = 8.6  # generous monospace estimate at 15px, so the clip never cuts early
    cmd_chars = len(HERO_COMMAND) + 2  # "$ " prefix
    steps = ";".join(f"{i * char_w:.1f}" for i in range(cmd_chars + 1))
    type_start, type_dur = 0.4, cmd_chars * 0.06

    rows: list[str] = []
    y = 268
    t = type_start + type_dur + 0.35
    for headline, tag, evidence in HERO_LINES:
        rows.append(
            f"<g {_fade(t)}>"
            f'<text x="{x}" y="{y}" class="mono" fill="{CYAN}">▸</text>'
            f'<text x="{x + 24}" y="{y}" class="mono" fill="{TEXT}">{escape(headline)}</text>'
            f'<text x="{tag_x}" y="{y}" class="mono tag" text-anchor="end">{escape(tag)}</text>'
            f"</g>"
        )
        t += 0.45
        rows.append(
            f"<g {_fade(t)}>"
            f'<text x="{x + 24}" y="{y + 26}" class="mono" fill="{GREEN}">✓</text>'
            f'<text x="{x + 46}" y="{y + 26}" class="mono" fill="{SOFT}">{escape(evidence)}</text>'
            f"</g>"
        )
        t += 0.55
        y += 62

    status_y = y + 8
    pill_w = len(HERO_STATUS) * 9.4 + 28
    status = (
        f"<g {_fade(t + 0.2)}>"
        f'<text x="{x}" y="{status_y}" class="mono" fill="{DIM}">STATUS</text>'
        f'<rect x="{x + 72}" y="{status_y - 19}" width="{pill_w:.0f}" height="28" rx="6" '
        f'fill="{GREEN}" fill-opacity="0.16" stroke="{GREEN}" stroke-opacity="0.6"/>'
        f'<text x="{x + 72 + pill_w / 2:.0f}" y="{status_y}" class="mono bold" fill="{GREEN}" '
        f'text-anchor="middle">{escape(HERO_STATUS)}</text>'
        f'<text x="{x + 72 + pill_w + 16:.0f}" y="{status_y}" class="mono" fill="{DIM}">'
        f"{escape(HERO_STATUS_NOTE)}</text>"
        f"</g>"
    )
    prompt_y = status_y + 40
    prompt = (
        f"<g {_fade(t + 0.7)}>"
        f'<text x="{x}" y="{prompt_y}" class="mono" fill="{GREEN}">$</text>'
        f'<rect class="cursor" x="{x + 18}" y="{prompt_y - 14}" width="9" height="18" fill="{SOFT}"/>'
        f"</g>"
    )

    description = " ".join(f"{h}: {e}." for h, _, e in HERO_LINES)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t d">
<title id="t">{escape(HERO_NAME)}. {escape(HERO_TAGLINE)}</title>
<desc id="d">{escape(description)}</desc>
<defs>
  <linearGradient id="name" x1="0" x2="1" y1="0" y2="0">
    <stop offset="0" stop-color="#a78bfa"/>
    <stop offset="0.55" stop-color="#60a5fa"/>
    <stop offset="1" stop-color="#34d399"/>
  </linearGradient>
  <radialGradient id="glow" cx="0.15" cy="0" r="0.9">
    <stop offset="0" stop-color="#7c3aed" stop-opacity="0.22"/>
    <stop offset="1" stop-color="#7c3aed" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="typing">
    <rect x="{x}" y="196" height="30" width="0">
      <animate attributeName="width" values="{steps}" calcMode="discrete" begin="{type_start}s" dur="{type_dur:.2f}s" fill="freeze"/>
    </rect>
  </clipPath>
</defs>
<style>
  .mono {{ font-family: {MONO}; font-size: 15px; }}
  .bold {{ font-weight: 700; }}
  .tag {{ fill: {DIM}; font-size: 13px; }}
  .in {{ opacity: 0; animation: in .4s ease-out forwards; }}
  .cursor {{ animation: blink 1.05s steps(1) infinite; }}
  @keyframes in {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: none; }} }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{
    .in {{ animation: none; opacity: 1; }}
    .cursor {{ animation: none; }}
  }}
</style>
<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="{BG}" stroke="{BORDER}"/>
<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="url(#glow)"/>
<circle cx="26" cy="22" r="6" fill="#ff5f57"/>
<circle cx="46" cy="22" r="6" fill="#febc2e"/>
<circle cx="66" cy="22" r="6" fill="#28c840"/>
<text x="{width / 2:.0f}" y="27" text-anchor="middle" class="mono" style="font-size:12px" fill="{DIM}">pavan@ghanta: ~</text>
<line x1="1" x2="{width - 1}" y1="43" y2="43" stroke="{BORDER}"/>

<text x="{x}" y="104" fill="url(#name)" style="font-family:{SANS}; font-size:46px; font-weight:800; letter-spacing:-0.5px">{escape(HERO_NAME)}</text>
<text x="{x}" y="142" fill="{TEXT}" style="font-family:{SANS}; font-size:21px; font-weight:600">{escape(HERO_TAGLINE)}</text>
<text x="{x}" y="170" fill="{DIM}" style="font-family:{SANS}; font-size:14px">{escape(HERO_SUBLINE)}</text>
<line x1="{x}" x2="{width - x}" y1="190" y2="190" stroke="{BORDER}" stroke-dasharray="3 5"/>

<g clip-path="url(#typing)">
  <text x="{x}" y="218" class="mono"><tspan fill="{GREEN}">$ </tspan><tspan fill="{TEXT}">{escape(HERO_COMMAND)}</tspan></text>
</g>
{chr(10).join(rows)}
{status}
{prompt}
</svg>
"""


# --------------------------------------------------------------------------
# Case files: the four deepest builds, each with a verdict "stamp".
# --------------------------------------------------------------------------

CASE_FILES = [
    {
        "file": "card-move-relay.svg",
        "industry": "HOME SERVICES",
        "title": "Move Relay",
        "stamp": ("ONE ORDER", GREEN),
        "hook": [
            "A provider creates the order. The reply is lost.",
            "Retry blindly and the customer gets two.",
        ],
        "proof": [
            "refuses to guess when the reply goes missing",
            "checks with the provider, recovers the order",
        ],
        "stack": "TypeScript · Next.js · PostgreSQL · Ollama",
    },
    {
        "file": "card-verity.svg",
        "industry": "LEGAL",
        "title": "Verity",
        "stamp": ("VERIFIED", GREEN),
        "hook": [
            "A contract AI can quote the right passage",
            "and still reach the wrong conclusion.",
        ],
        "proof": [
            "code checks every quote against the contract",
            "a local model, so nothing leaves the laptop",
        ],
        "stack": "FastAPI · Next.js · Ollama · Python",
    },
    {
        "file": "card-shelftrace.svg",
        "industry": "RETAIL",
        "title": "ShelfTrace",
        "stamp": ("ZONE BLOCKED", RED),
        "hook": [
            "The shelf label shows the new price.",
            "The register still charges the old one.",
        ],
        "proof": [
            "rolls a price out to a few stores first",
            "stops until register, shelf and site agree",
        ],
        "stack": "FastAPI · PostgreSQL · Next.js",
    },
    {
        "file": "card-proof-layer.svg",
        "industry": "SUBSCRIPTIONS",
        "title": "Proof Layer",
        "stamp": ("CHARGED ONCE", AMBER),
        "hook": [
            "A parent paid for the plan.",
            "The camera still says subscribe.",
        ],
        "proof": [
            "finds the real reason access is missing",
            "a crash after payment never charges twice",
        ],
        "stack": "FastAPI · PostgreSQL · React",
    },
]


def build_case_file(card: dict) -> str:
    width, height = 460, 264
    stamp_text, stamp_color = card["stamp"]
    stamp_w = len(stamp_text) * 11.5 + 30

    hook = "".join(
        f'<text x="28" y="{116 + i * 23}" class="sans" fill="{SOFT}">{escape(line)}</text>'
        for i, line in enumerate(card["hook"])
    )
    proof = "".join(
        f'<g class="in" style="animation-delay:{0.9 + i * 0.35:.2f}s">'
        f'<text x="28" y="{196 + i * 24}" class="mono" fill="{GREEN}">✓</text>'
        f'<text x="48" y="{196 + i * 24}" class="mono" fill="{TEXT}">{escape(line)}</text></g>'
        for i, line in enumerate(card["proof"])
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t">
<title id="t">Case file, {escape(card['industry'].lower())}: {escape(card['title'])}. {escape(' '.join(card['hook']))} Verdict: {escape(stamp_text.lower())}.</title>
<style>
  .sans {{ font-family: {SANS}; font-size: 15px; }}
  .mono {{ font-family: {MONO}; font-size: 13px; }}
  .in {{ opacity: 0; animation: in .4s ease-out forwards; }}
  .stamp {{ transform-box: fill-box; transform-origin: center; opacity: 0;
           animation: slam .35s cubic-bezier(.2,1.6,.4,1) .45s forwards; }}
  @keyframes in {{ to {{ opacity: 1; }} }}
  @keyframes slam {{ from {{ opacity: 0; transform: scale(1.9); }} to {{ opacity: .92; transform: scale(1); }} }}
  @media (prefers-reduced-motion: reduce) {{
    .in {{ animation: none; opacity: 1; }}
    .stamp {{ animation: none; opacity: .92; }}
  }}
</style>
<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14" fill="{BG}" stroke="{BORDER}"/>
<text x="28" y="40" class="mono" style="font-size:11px; letter-spacing:2.5px" fill="{DIM}">CASE FILE · {escape(card['industry'])}</text>
<text x="28" y="78" fill="{TEXT}" style="font-family:{SANS}; font-size:28px; font-weight:800; letter-spacing:-0.3px">{escape(card['title'])}</text>
<g transform="translate({width - 28 - stamp_w / 2:.0f} 66) rotate(-8)">
  <g class="stamp">
    <rect x="{-stamp_w / 2:.0f}" y="-20" width="{stamp_w:.0f}" height="40" rx="5" fill="none" stroke="{stamp_color}" stroke-width="2.5"/>
    <text x="0" y="7" text-anchor="middle" fill="{stamp_color}" style="font-family:{MONO}; font-size:18px; font-weight:800; letter-spacing:1.5px">{escape(stamp_text)}</text>
  </g>
</g>
{hook}
<line x1="28" x2="{width - 28}" y1="166" y2="166" stroke="{BORDER}" stroke-dasharray="3 5"/>
{proof}
<text x="28" y="{height - 18}" class="mono" style="font-size:11.5px" fill="{DIM}">{escape(card['stack'])}</text>
</svg>
"""


# --------------------------------------------------------------------------
# Product shelf: one tile per industry.
# --------------------------------------------------------------------------

SHELF = [
    ("shelf-future-vision.svg", "FITNESS", "Future Vision", VIOLET,
     "Where 100 Miles of Summer goes next, with live 3D and a coach that stays inside approved advice."),
    ("shelf-threshold.svg", "COMMERCE", "Threshold", RED,
     "Replays shopper sessions and blocks a checkout offer change before it quietly reaches the wrong people."),
    ("shelf-revenue-signal.svg", "MARKETING", "Revenue Signal", ORANGE,
     "Shows which ad leads became paying customers, and repairs the numbers when a tracking feed breaks."),
    ("shelf-efficast.svg", "MANUFACTURING", "EfficastVRA", CYAN,
     "Checks that a factory line truly recovered after a repair, and reopens the case if it slips back."),
    ("shelf-backstop.svg", "INSURANCE", "Backstop", BLUE,
     "When a sales rule changes, finds every script and prompt that is now wrong, and shows the evidence."),
    ("shelf-canopyops.svg", "UTILITIES", "CanopyOps", GREEN,
     "Proves tree trimming near power lines actually worked, even when the crew had no signal."),
    ("shelf-daysheet.svg", "EQUINE", "Daysheet", AMBER,
     "Runs the back office for a horse breeding business. Nothing gets billed until the rules allow it."),
    ("shelf-savy.svg", "RESTAURANTS", "Savy Live Ops", PINK,
     "One calm view of a busy night that surfaces only the decisions the owner actually needs to make."),
    ("shelf-first-scene.svg", "DATING", "First Scene", PINK,
     "Picks the right first date setting for a matched pair, and says not this week when nothing fits."),
    ("shelf-value-shift.svg", "ENGINEERING", "Value Shift", BLUE,
     "Shows a firm whether a faster AI agent really pays off once fees, reviews and training are counted."),
    ("shelf-fanflow.svg", "EVENTS", "FanFlow AI", VIOLET,
     "Turns a ticket into a personal arrival plan for the event. Rules decide and AI only explains."),
    ("shelf-censys.svg", "SECURITY", "Censys Agent", RED,
     "Turns huge internet scan files into a short brief on the riskiest exposed systems."),
]


def build_shelf_tile(industry: str, name: str, accent: str, blurb: str, index: int) -> str:
    width, height = 380, 232
    lines = textwrap.wrap(blurb, width=37)
    if len(lines) > 3:
        raise ValueError(f"{name}: blurb needs {len(lines)} lines, the tile fits 3. Shorten it.")
    body = "".join(
        f'<text x="24" y="{122 + i * 25}" class="sans" fill="{SOFT}">{escape(line)}</text>'
        for i, line in enumerate(lines)
    )
    delay = 0.08 * (index % 3)  # a gentle left to right ripple across each row
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t">
<title id="t">{escape(name)}, {escape(industry.lower())}. {escape(blurb)}</title>
<style>
  .sans {{ font-family: {SANS}; font-size: 16.5px; }}
  .tile {{ opacity: 0; animation: rise .5s ease-out {delay:.2f}s forwards; }}
  .bar {{ transform-origin: left; transform: scaleX(0); animation: grow .6s ease-out {delay + 0.25:.2f}s forwards; }}
  @keyframes rise {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
  @keyframes grow {{ to {{ transform: scaleX(1); }} }}
  @media (prefers-reduced-motion: reduce) {{
    .tile {{ animation: none; opacity: 1; }}
    .bar {{ animation: none; transform: none; }}
  }}
</style>
<g class="tile">
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14" fill="{BG}" stroke="{BORDER}"/>
  <rect class="bar" x="24" y="24" width="36" height="4" rx="2" fill="{accent}"/>
  <text x="24" y="54" fill="{accent}" style="font-family:{MONO}; font-size:12px; letter-spacing:2.5px">{escape(industry)}</text>
  <text x="24" y="88" fill="{TEXT}" style="font-family:{SANS}; font-size:27px; font-weight:800; letter-spacing:-0.3px">{escape(name)}</text>
  {body}
  <text x="{width - 24}" y="{height - 20}" text-anchor="end" fill="{DIM}" style="font-family:{MONO}; font-size:12px">open ↗</text>
</g>
</svg>
"""


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "hero.svg").write_text(build_hero(), encoding="utf-8")
    for card in CASE_FILES:
        (ASSETS / card["file"]).write_text(build_case_file(card), encoding="utf-8")
    for i, (file, industry, name, accent, blurb) in enumerate(SHELF):
        (ASSETS / file).write_text(build_shelf_tile(industry, name, accent, blurb, i), encoding="utf-8")
    print(f"Wrote hero.svg, {len(CASE_FILES)} case files and {len(SHELF)} shelf tiles to {ASSETS}")


if __name__ == "__main__":
    main()
