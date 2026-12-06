"""Generate every image used by the profile README.

Design direction: "Engineering Observatory". One restrained visual system
(obsidian, deep slate, copper, ice blue, a faint blueprint grid) used by the
intro, the flagship exhibits, the process strip and the engineering atlas.
Every SVG is built twice, for GitHub's dark and light themes, and the README
swaps them with <picture>.

    python scripts/build_assets.py

Inputs:  assets/shots/*.jpg   real screenshots of the products
         profile.jpg          the portrait used in the intro and the atlas
Output:  assets/*.svg and assets/products/*.jpg

Rules the images follow, because GitHub serves README images through a proxy:
system fonts only, inline CSS and SMIL only, no external requests. Screenshots
are embedded as base64. Motion plays once and settles on the final state, and
the resting state is fully visible, so nothing depends on animation running.
"""

from __future__ import annotations

import base64
import io
import math
from dataclasses import dataclass, field
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SHOTS = ASSETS / "shots"
PRODUCTS = ASSETS / "products"
PORTRAIT = ROOT / "profile.jpg"
PORTRAIT_CROP = (820, 980, 700)  # centre x, centre y, square size in the source photo

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Inter', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', 'Cascadia Mono', Menlo, Consolas, monospace"

# --------------------------------------------------------------------------
# Design tokens
# --------------------------------------------------------------------------

THEMES = {
    "dark": {
        "bg": "#0C1119", "panel": "#111A26", "slate": "#182635", "line": "#24364D",
        "grid": "#83C5DC", "grid_op": 0.07,
        "text": "#E8EEF5", "soft": "#B4C1CF", "dim": "#7C8CA1",
        "copper": "#E9A16D", "ice": "#83C5DC",
        "green": "#6FD3A5", "red": "#F07C7C", "amber": "#F2C26B",
        "frame": "#1B2737", "shadow": 0.45,
    },
    "light": {
        "bg": "#F7F9FC", "panel": "#FFFFFF", "slate": "#EDF2F7", "line": "#D3DCE6",
        "grid": "#2B7A98", "grid_op": 0.06,
        "text": "#0C1119", "soft": "#334155", "dim": "#64748B",
        "copper": "#B8662E", "ice": "#2B7A98",
        "green": "#1F8F5F", "red": "#C2413A", "amber": "#A86B00",
        "frame": "#E6ECF2", "shadow": 0.12,
    },
}

STATUS_COLOR = {"pass": "green", "fail": "red", "hold": "amber", "info": "ice", "done": "green"}


# --------------------------------------------------------------------------
# Shared helpers
# --------------------------------------------------------------------------

def jpeg_data_uri(image: Image.Image, width: int, quality: int = 80) -> str:
    """Resize to `width` and return a base64 JPEG data URI."""
    image = image.convert("RGB")
    if image.width != width:
        image = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS)
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", quality=quality, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode()


def portrait_uri(size: int) -> str:
    cx, cy, s = PORTRAIT_CROP
    face = Image.open(PORTRAIT).crop((cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2))
    return jpeg_data_uri(face.resize((size, size), Image.LANCZOS), size, quality=84)


def shot_uri(name: str, width: int, crop_height_ratio: float = 0.625) -> tuple[str, float]:
    """Screenshot as a data URI, cropped to a 16:10 window. Returns (uri, height/width)."""
    image = Image.open(SHOTS / f"{name}.jpg").convert("RGB")
    target_h = round(image.width * crop_height_ratio)
    if image.height > target_h:
        image = image.crop((0, 0, image.width, target_h))
    return jpeg_data_uri(image, width, quality=78), image.height / image.width


def svg_document(width: int, height: int, title: str, desc: str, theme: str, body: str,
                 extra_css: str = "") -> str:
    c = THEMES[theme]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t d">
<title id="t">{escape(title)}</title>
<desc id="d">{escape(desc)}</desc>
<defs>
  <pattern id="minor" width="24" height="24" patternUnits="userSpaceOnUse">
    <path d="M24 0H0V24" fill="none" stroke="{c['grid']}" stroke-opacity="{c['grid_op']}" stroke-width="1"/>
  </pattern>
  <pattern id="major" width="120" height="120" patternUnits="userSpaceOnUse">
    <rect width="120" height="120" fill="url(#minor)"/>
    <path d="M120 0H0V120" fill="none" stroke="{c['grid']}" stroke-opacity="{c['grid_op'] * 1.8:.3f}" stroke-width="1"/>
  </pattern>
  <radialGradient id="fade" cx="0.5" cy="0.35" r="0.75">
    <stop offset="0" stop-color="#fff" stop-opacity="1"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <mask id="gridmask"><rect width="{width}" height="{height}" fill="url(#fade)"/></mask>
  <clipPath id="frame"><rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="18"/></clipPath>
</defs>
<style>
  .sans {{ font-family: {SANS}; }}
  .mono {{ font-family: {MONO}; }}
  .pulse {{ animation: pulse 2.4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
  @keyframes pulse {{ 0%, 100% {{ opacity: 1; transform: scale(1); }} 50% {{ opacity: .35; transform: scale(.7); }} }}
  {extra_css}
  @media (prefers-reduced-motion: reduce) {{
    .pulse {{ animation: none; }}
    .motion {{ display: none; }}
  }}
</style>
<g clip-path="url(#frame)">
  <rect width="{width}" height="{height}" fill="{c['bg']}"/>
  <rect width="{width}" height="{height}" fill="url(#major)" mask="url(#gridmask)"/>
  {body}
</g>
<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="18" fill="none" stroke="{c['line']}"/>
</svg>
"""


CYCLE_GAP = 4.0  # seconds the finished flow rests before the playhead runs again


def playhead(path: str, start_frac: float, end_frac: float, cycle: float, color: str, r: float = 4.5) -> str:
    """A dot that travels along `path` once per cycle. Purely additive: invisible at rest."""
    a, b = start_frac, end_frac
    return (f'<g class="motion"><circle r="{r}" fill="{color}" opacity="0">'
            f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{a:.3f};{a + 0.01:.3f};{b:.3f};{min(b + 0.03, 0.999):.3f};1" '
            f'dur="{cycle:.2f}s" repeatCount="indefinite"/>'
            f'<animateMotion path="{path}" keyPoints="0;0;1;1" keyTimes="0;{a:.3f};{b:.3f};1" calcMode="linear" '
            f'dur="{cycle:.2f}s" repeatCount="indefinite"/></circle>'
            f'<circle r="{r * 2.4:.1f}" fill="{color}" opacity="0">'
            f'<animate attributeName="opacity" values="0;0;.18;.18;0;0" keyTimes="0;{a:.3f};{a + 0.01:.3f};{b:.3f};{min(b + 0.03, 0.999):.3f};1" '
            f'dur="{cycle:.2f}s" repeatCount="indefinite"/>'
            f'<animateMotion path="{path}" keyPoints="0;0;1;1" keyTimes="0;{a:.3f};{b:.3f};1" calcMode="linear" '
            f'dur="{cycle:.2f}s" repeatCount="indefinite"/></circle></g>')


def flash(shape: str, at_frac: float, cycle: float, peak: float = 0.22, width: float = 0.06) -> str:
    """Briefly light up `shape` (an SVG element missing its closing tag) at a point in the cycle."""
    a = at_frac
    return (f'<g class="motion">{shape} opacity="0">'
            f'<animate attributeName="opacity" values="0;0;{peak};0;0" keyTimes="0;{a:.3f};{min(a + width / 2, 0.998):.3f};{min(a + width, 0.999):.3f};1" '
            f'dur="{cycle:.2f}s" repeatCount="indefinite"/></rect></g>')


def delay(seconds: float) -> str:
    return f'style="animation-delay:{seconds:.2f}s"'


def text(x: float, y: float, value: str, *, size: float, fill: str, weight: int = 400,
         family: str = "sans", anchor: str = "start", spacing: float = 0, extra: str = "") -> str:
    letter = f"letter-spacing:{spacing}px;" if spacing else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" class="{family}" text-anchor="{anchor}" fill="{fill}" '
            f'style="font-size:{size}px;font-weight:{weight};{letter}" {extra}>{escape(value)}</text>')


def browser_frame(x: float, y: float, w: float, uri: str, ratio: float, host: str, c: dict) -> tuple[str, float]:
    """A minimal browser window around a real screenshot. Returns (svg, total height)."""
    bar = 30
    h = w * ratio
    clip_id = f"shot{int(x)}{int(y)}"
    svg = f"""<g>
  <rect x="{x + 4}" y="{y + 10}" width="{w}" height="{h + bar}" rx="12" fill="#000" opacity="{c['shadow']}"/>
  <clipPath id="{clip_id}"><rect x="{x}" y="{y}" width="{w}" height="{h + bar}" rx="12"/></clipPath>
  <g clip-path="url(#{clip_id})">
    <rect x="{x}" y="{y}" width="{w}" height="{bar}" fill="{c['frame']}"/>
    <circle cx="{x + 16}" cy="{y + bar / 2}" r="4.5" fill="{c['line']}"/>
    <circle cx="{x + 31}" cy="{y + bar / 2}" r="4.5" fill="{c['line']}"/>
    <circle cx="{x + 46}" cy="{y + bar / 2}" r="4.5" fill="{c['line']}"/>
    <rect x="{x + w / 2 - 120}" y="{y + 7}" width="240" height="16" rx="8" fill="{c['bg']}" opacity=".7"/>
    {text(x + w / 2, y + 19, host, size=10.5, fill=c['dim'], family='mono', anchor='middle')}
    <image x="{x}" y="{y + bar}" width="{w}" height="{h:.1f}" preserveAspectRatio="xMidYMin slice" href="{uri}" xlink:href="{uri}"/>
  </g>
  <rect x="{x}" y="{y}" width="{w}" height="{h + bar}" rx="12" fill="none" stroke="{c['line']}"/>
</g>"""
    return svg, h + bar


# --------------------------------------------------------------------------
# 01  Intro
# --------------------------------------------------------------------------

HERO = {
    "name": "Pavankalyan Ghanta",
    "roles": "AI ENGINEER  /  FULL STACK ENGINEER  /  PRODUCT BUILDER",
    "line": "I learn how a business works, find the problem worth solving and build the software around it.",
    "stats": [
        ("270,000", "people in the 100 Miles of Summer", "community we are building for"),
        ("QUANTUM", "the AI health coach I proposed and built,", "used by 10,000+ subscribers"),
    ],
    "capabilities": ["AI SYSTEMS", "FULL STACK", "RELIABILITY", "OPERATIONS", "PRODUCT"],
    "selected": ["Backstop", "Move Relay", "Verity", "ShelfTrace", "Revenue Signal", "Recovery Agent"],
}


def build_hero(theme: str) -> str:
    c = THEMES[theme]
    W, H = 960, 560
    x0 = 48
    body: list[str] = []

    # Top rail: name tag on the left, a live "building" status on the right.
    body.append(f'<g class="rise" {delay(0)}>'
                + text(x0, 46, "PAVANKALYAN GHANTA", size=11.5, fill=c['dim'], family='mono', spacing=2.5)
                + f'<circle class="pulse" cx="{W - 136}" cy="42" r="4" fill="{c["copper"]}"/>'
                + f'<circle cx="{W - 136}" cy="42" r="8" fill="none" stroke="{c["copper"]}" stroke-opacity=".35"/>'
                + text(W - 48, 46, "BUILDING", size=11.5, fill=c['copper'], family='mono', anchor='end', spacing=2.5)
                + "</g>")
    body.append(f'<line x1="{x0}" x2="{W - x0}" y1="66" y2="66" stroke="{c["line"]}"/>')

    # Portrait and identity.
    photo = portrait_uri(176)
    body.append(f"""<g class="rise" {delay(0.1)}>
  <clipPath id="face"><circle cx="{x0 + 44}" cy="128" r="44"/></clipPath>
  <image x="{x0}" y="84" width="88" height="88" href="{photo}" xlink:href="{photo}" clip-path="url(#face)"/>
  <circle cx="{x0 + 44}" cy="128" r="44" fill="none" stroke="{c['copper']}" stroke-width="1.5"/>
  <circle cx="{x0 + 44}" cy="128" r="52" fill="none" stroke="{c['copper']}" stroke-opacity=".25" stroke-dasharray="2 5"/>
</g>""")
    body.append(f'<g class="rise" {delay(0.2)}>' + text(x0 + 116, 112, HERO["roles"], size=12, fill=c['copper'],
                                                         family='mono', weight=600, spacing=1.6) + "</g>")
    body.append(f'<g class="rise" {delay(0.28)}>' + text(x0 + 114, 160, HERO["name"], size=46, fill=c['text'],
                                                          weight=800, spacing=-1.2) + "</g>")
    body.append(f'<g class="rise" {delay(0.38)}>' + text(x0, 214, HERO["line"], size=17.5, fill=c['soft']) + "</g>")

    # Left column: two evidence cards.
    for i, (big, l1, l2) in enumerate(HERO["stats"]):
        y = 246 + i * 112
        body.append(f"""<g class="rise" {delay(0.5 + i * 0.15)}>
  <rect x="{x0}" y="{y}" width="404" height="96" rx="14" fill="{c['panel']}" stroke="{c['line']}"/>
  <rect x="{x0}" y="{y + 18}" width="3" height="60" rx="1.5" fill="{c['copper'] if i == 0 else c['ice']}"/>
  {text(x0 + 24, y + 50, big, size=34, fill=c['text'], weight=800, spacing=-0.8)}
  {text(x0 + 24, y + 72, l1, size=13.5, fill=c['soft'])}
  {text(x0 + 24, y + 88, l2, size=13.5, fill=c['soft'])}
</g>""")

    # Right column: how the capabilities meet in a product, as a small orbit.
    cx, cy, r = 704, 362, 70
    body.append(f'<g class="rise" {delay(0.55)}>'
                f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c["line"]}" stroke-dasharray="3 6"/>'
                f'<circle cx="{cx}" cy="{cy}" r="{r + 52}" fill="none" stroke="{c["line"]}" stroke-opacity=".6"/>'
                "</g>")
    nodes = HERO["capabilities"][:4]
    for i, label in enumerate(nodes):
        angle = math.radians(-135 + i * 90)
        nx, ny = cx + (r + 52) * math.cos(angle), cy + (r + 52) * math.sin(angle)
        length = math.dist((cx, cy), (nx, ny))
        body.append(f'<line class="draw" x1="{cx}" y1="{cy}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="{c["ice"]}" '
                    f'stroke-opacity=".55" stroke-dasharray="{length:.0f}" style="--len:{length:.0f};animation-delay:{0.7 + i * 0.12:.2f}s"/>')
        # A packet travels from each capability into the product, once.
        body.append(playhead(f"M{nx:.1f},{ny:.1f} L{cx},{cy}", 0.1 + i * 0.12, 0.3 + i * 0.12, 7.0, c["ice"], r=3))
        bw = len(label) * 8.2 + 30
        body.append(f'<g class="rise" {delay(0.8 + i * 0.12)}>'
                    f'<rect x="{nx - bw / 2:.1f}" y="{ny - 17:.1f}" width="{bw:.1f}" height="34" rx="9" fill="{c["panel"]}" stroke="{c["line"]}"/>'
                    f'<circle cx="{nx - bw / 2 + 14:.1f}" cy="{ny:.1f}" r="3" fill="{c["ice"]}"/>'
                    + text(nx + 7, ny + 4.5, label, size=11.5, fill=c['text'], family='mono', anchor='middle', spacing=1.2)
                    + "</g>")
    body.append(f"""<g class="rise" {delay(1.2)}>
  <circle cx="{cx}" cy="{cy}" r="46" fill="{c['panel']}" stroke="{c['copper']}" stroke-width="1.5"/>
  <circle cx="{cx}" cy="{cy}" r="54" fill="none" stroke="{c['copper']}" stroke-opacity=".3"/>
  {text(cx, cy - 2, "PRODUCT", size=15, fill=c['copper'], weight=800, anchor='middle', spacing=1.5)}
  {text(cx, cy + 16, "what ships", size=11, fill=c['dim'], family='mono', anchor='middle')}
</g>""")

    # Bottom rail: the flagship work, so breadth is visible in the first screen.
    body.append(f'<line x1="{x0}" x2="{W - x0}" y1="496" y2="496" stroke="{c["line"]}"/>')
    body.append(f'<g class="rise" {delay(1.4)}>' + text(x0, 528, "SELECTED WORK", size=11, fill=c['dim'],
                                                         family='mono', spacing=2.2) + "</g>")
    x = x0 + 134
    for i, name in enumerate(HERO["selected"]):
        w = len(name) * 7.9 + 30
        body.append(f'<g class="rise" {delay(1.5 + i * 0.07)}>'
                    f'<rect x="{x:.1f}" y="510" width="{w:.1f}" height="28" rx="14" fill="none" stroke="{c["line"]}"/>'
                    f'<circle cx="{x + 13:.1f}" cy="524" r="3" fill="{c["copper"] if i % 2 == 0 else c["ice"]}"/>'
                    + text(x + 21, 528.5, name, size=12.5, fill=c['text'], weight=600) + "</g>")
        x += w + 8
    if x > W - x0 + 8:
        raise ValueError("The selected work row is wider than the intro. Shorten HERO['selected'].")

    desc = (f"{HERO['name']}. AI engineer, full stack engineer and product builder. {HERO['line']} "
            "270,000 people in the 100 Miles of Summer community we are building for. QUANTUM, the AI health "
            "coach I proposed and built, used by 10,000+ subscribers. Selected work: " + ", ".join(HERO["selected"]) + ".")
    return svg_document(W, H, f"{HERO['name']}, AI Engineer, Full Stack Engineer and Product Builder", desc,
                        theme, "\n".join(body))


# --------------------------------------------------------------------------
# 03  Flagship exhibits
# --------------------------------------------------------------------------

@dataclass
class Step:
    label: str
    status: str = "info"       # pass, fail, hold, info, done
    chip: str = ""             # short verdict shown on the right


@dataclass
class Exhibit:
    slug: str
    number: str
    title: str
    capability: str
    industry: str
    tagline: str
    shot: str
    host: str
    trace_title: str
    steps: list[Step] = field(default_factory=list)
    sequence: list[tuple[str, str, str, str]] = field(default_factory=list)  # (from, to, label, status)
    footnote: str = "Steps from the scenario documented in the repo"


EXHIBITS = [
    Exhibit(
        "backstop", "01", "Backstop", "AI EVALUATION AND CHANGE CONTROL", "INSURANCE",
        "Catches the AI change that looks like a win and is not one.",
        "backstop-compare", "backstop  /  compare runs",
        "WHAT HAPPENED WHEN A PROMPT CHANGED",
        steps=[
            Step("A compliance rule changes on its date"),
            Step("Every prompt and script using it goes stale", "hold", "STALE"),
            Step("A prompt fix looks better on tuning calls", "pass", "BETTER"),
            Step("The same fix gets worse on unseen calls", "fail", "WORSE"),
            Step("Contracts block the release", "fail", "BLOCKED"),
            Step("The result is pinned as a regression test", "done", "KEPT"),
        ],
    ),
    Exhibit(
        "move-relay", "02", "Move Relay", "INTEGRATION RELIABILITY", "HOME SERVICES",
        "Treats a lost reply as unknown, so a customer never gets two orders.",
        "move-relay-dashboard", "utility-connect-move-relay.vercel.app",
        "WHEN THE PROVIDER'S REPLY GOES MISSING",
        sequence=[
            ("Customer", "Move Relay", "Book the move", "info"),
            ("Move Relay", "Provider", "Create order", "info"),
            ("Provider", "Move Relay", "Reply lost", "fail"),
            ("Move Relay", "Move Relay", "State: UNKNOWN", "hold"),
            ("Move Relay", "Move Relay", "Blind retry refused", "fail"),
            ("Move Relay", "Provider", "Look up existing order", "info"),
            ("Provider", "Move Relay", "Order found", "pass"),
            ("Move Relay", "Customer", "One order confirmed", "done"),
        ],
    ),
    Exhibit(
        "verity", "03", "Verity", "EVIDENCE AND AI REASONING", "LEGAL",
        "Checks every quote a contract AI makes, and knows a quote is not a conclusion.",
        "verity-drawer", "verity  /  evidence drawer",
        "ONE ANSWER, FROM QUESTION TO SIGN OFF",
        steps=[
            Step("Contract is split into sections"),
            Step("A local model answers with quotes"),
            Step("Code finds every quote word for word", "pass", "VERIFIED"),
            Step("The conclusion still needs judgment", "hold", "REVIEW"),
            Step("A person confirms or overrules it", "pass", "DECIDED"),
            Step("The run is frozen and can be rebuilt", "done", "SEALED"),
        ],
    ),
    Exhibit(
        "shelftrace", "04", "ShelfTrace", "CONTROLLED EXECUTION", "GROCERY RETAIL",
        "Makes sure an approved price reaches the register, the shelf and the website.",
        "shelftrace", "shelf-trace.vercel.app",
        "ROLLING OUT ONE PRICE CHANGE",
        steps=[
            Step("Price change approved"),
            Step("Sent to a few test stores first"),
            Step("Register, shelf label and website checked"),
            Step("The register disagrees", "fail", "MISMATCH"),
            Step("The zone is blocked and retried", "hold", "BLOCKED"),
            Step("All three agree", "pass", "VERIFIED"),
            Step("Rolled out to every store", "done", "EXPANDED"),
        ],
    ),
    Exhibit(
        "revenue-signal", "05", "Revenue Signal", "DATA RECONCILIATION", "MARKETING",
        "Finds why ad platforms and the CRM disagree, and fixes the records safely.",
        "revenue-signal", "revenue-signal-os-green.vercel.app",
        "REPAIRING RECORDS SAFELY",
        steps=[
            Step("Cost per customer spikes at one branch", "hold", "ALERT"),
            Step("A call tracking feed changed shape"),
            Step("Affected records held in quarantine", "hold", "HELD"),
            Step("An engineer dry runs the fix"),
            Step("A second person approves it", "pass", "APPROVED"),
            Step("Records replayed, numbers recomputed", "done", "RECONCILED"),
        ],
    ),
    Exhibit(
        "recovery-agent", "06", "Verified Recovery Agent", "INDUSTRIAL AI", "MANUFACTURING",
        "Proves a production line recovered before the repair is closed.",
        "efficast", "efficast-vra.vercel.app",
        "A REPAIR THAT DID NOT HOLD",
        steps=[
            Step("Repair marked complete", "pass", "CLOSED?"),
            Step("Agent drafts a recovery contract"),
            Step("The line is watched after the fix"),
            Step("The fault comes back", "fail", "RELAPSE"),
            Step("The case is reopened", "hold", "REOPENED"),
            Step("Second fix holds long enough to prove it", "done", "VERIFIED"),
        ],
    ),
]


def _chip(x: float, y: float, label: str, color: str, c: dict) -> str:
    w = len(label) * 7.4 + 18
    return (f'<rect x="{x - w:.1f}" y="{y - 12}" width="{w:.1f}" height="20" rx="5" fill="{color}" fill-opacity=".12" '
            f'stroke="{color}" stroke-opacity=".55"/>'
            + text(x - w / 2, y + 2.5, label, size=10.5, fill=color, family='mono', weight=700, anchor='middle', spacing=0.8))


def _tag(x: float, y: float, label: str, color: str) -> str:
    """A small verdict label under a step, e.g. BLOCKED."""
    return (f'<rect x="{x:.1f}" y="{y - 10}" width="{len(label) * 6.9 + 14:.1f}" height="15" rx="3.5" fill="{color}" '
            f'fill-opacity=".13"/>' + text(x + 7, y + 1.5, label, size=9.5, fill=color, family='mono', weight=700, spacing=0.9))


def _stepper(ex: Exhibit, x: float, y: float, w: float, c: dict, start: float) -> str:
    out = []
    gap = min(50, 250 / max(len(ex.steps) - 1, 1))
    rail_len = gap * (len(ex.steps) - 1)
    out.append(f'<line x1="{x + 10}" x2="{x + 10}" y1="{y}" y2="{y + rail_len:.1f}" stroke="{c["line"]}" stroke-width="2"/>')
    per_step = 0.9
    run = per_step * (len(ex.steps) - 1)
    cycle = start + run + CYCLE_GAP
    a, b = start / cycle, (start + run) / cycle
    for i, step in enumerate(ex.steps):
        sy = y + i * gap
        at = (start + i * per_step) / cycle
        out.append(flash(f'<rect x="{x - 8}" y="{sy - 17:.1f}" width="{w + 16:.1f}" height="{34 if not step.chip else 46}" rx="8" '
                         f'fill="{c[STATUS_COLOR[step.status]]}"', at, cycle, peak=0.16, width=0.12))
    out.append(playhead(f"M{x + 10},{y} V{y + rail_len:.1f}", a, b, cycle, c["ice"]))
    for i, step in enumerate(ex.steps):
        sy = y + i * gap
        color = c[STATUS_COLOR[step.status]]
        t = start + i * 0.45
        mark = ""
        if step.status == "fail":
            mark = f'<path d="M{x + 6.5},{sy - 3.5} l7,7 M{x + 13.5},{sy - 3.5} l-7,7" stroke="{c["bg"]}" stroke-width="2" stroke-linecap="round"/>'
        elif step.status in ("pass", "done"):
            mark = f'<path d="M{x + 5.5},{sy} l3,3 l6,-6" fill="none" stroke="{c["bg"]}" stroke-width="2" stroke-linecap="round"/>'
        node_fill = color if step.status != "info" else c["panel"]
        out.append(f'<g class="glow" {delay(t)}>'
                   f'<circle cx="{x + 10}" cy="{sy:.1f}" r="9" fill="{node_fill}" stroke="{color}" stroke-width="1.5"/>{mark}'
                   + text(x + 30, sy + 4.5, step.label, size=13.5, fill=c['text'] if step.status != "info" else c['soft'],
                          weight=600 if step.status != "info" else 400)
                   + (_tag(x + 30, sy + 23, step.chip, color) if step.chip else "")
                   + "</g>")
    return "\n".join(out)


def _sequence(ex: Exhibit, x: float, y: float, w: float, c: dict, start: float) -> str:
    lanes = ["Customer", "Move Relay", "Provider"]
    lane_x = {name: x + 26 + i * (w - 52) / 2 for i, name in enumerate(lanes)}
    gap = 33
    bottom = y + 30 + gap * len(ex.sequence)
    out = []
    for name, lx in lane_x.items():
        out.append(text(lx, y, name, size=12, fill=c['dim'], family='mono', anchor='middle', weight=600))
        out.append(f'<line x1="{lx:.1f}" x2="{lx:.1f}" y1="{y + 10}" y2="{bottom:.1f}" stroke="{c["line"]}" stroke-dasharray="3 5"/>')
    per_msg = 0.85
    cycle = start + per_msg * len(ex.sequence) + CYCLE_GAP
    for i, (src, dst, label, status) in enumerate(ex.sequence):
        sy = y + 38 + i * gap
        a = (start + i * per_msg) / cycle
        b = (start + (i + 0.7) * per_msg) / cycle
        x1m, x2m = lane_x[src], lane_x[dst]
        if src == dst:
            bwm = len(label) * 7.6 + 22
            out.append(flash(f'<rect x="{x1m - bwm / 2 - 4:.1f}" y="{sy - 18}" width="{bwm + 8:.1f}" height="32" rx="8" '
                             f'fill="{c[STATUS_COLOR[status]]}"', a, cycle, peak=0.3, width=0.1))
        else:
            out.append(playhead(f"M{x1m:.1f},{sy} H{x2m:.1f}", a, b, cycle, c[STATUS_COLOR[status]], r=3.8))
        color = c[STATUS_COLOR[status]]
        t = start + i * 0.42
        x1, x2 = lane_x[src], lane_x[dst]
        if src == dst:  # a state on the relay's own lane
            bw = len(label) * 7.6 + 22
            out.append(f'<g class="glow" {delay(t)}>'
                       f'<rect x="{x1 - bw / 2:.1f}" y="{sy - 14}" width="{bw:.1f}" height="24" rx="6" fill="{c["panel"]}" stroke="{color}"/>'
                       + text(x1, sy + 2.5, label, size=11.5, fill=color, family='mono', weight=700, anchor='middle')
                       + "</g>")
            continue
        direction = 1 if x2 > x1 else -1
        tip = x2 - direction * 4
        dash = ' stroke-dasharray="5 4"' if status == "fail" else ""
        end = (f'<path d="M{tip:.1f},{sy} l{-direction * 7},-4.5 v9 z" fill="{color}"/>' if status != "fail" else
               f'<path d="M{(x1 + x2) / 2 - 5:.1f},{sy - 5} l10,10 M{(x1 + x2) / 2 + 5:.1f},{sy - 5} l-10,10" stroke="{color}" stroke-width="2.2"/>')
        out.append(f'<g class="glow" {delay(t)}>'
                   f'<line x1="{x1:.1f}" x2="{tip:.1f}" y1="{sy}" y2="{sy}" stroke="{color}" stroke-width="1.6"{dash}/>{end}'
                   + text((x1 + x2) / 2, sy - 7, label, size=11.5, fill=color if status != "info" else c['soft'], anchor='middle',
                          weight=600)
                   + "</g>")
    return "\n".join(out)


def build_exhibit(ex: Exhibit, theme: str) -> str:
    c = THEMES[theme]
    W, H = 960, 560
    body: list[str] = []
    body.append(f'<g class="rise" {delay(0)}>'
                + text(32, 44, f"EXHIBIT {ex.number}", size=11.5, fill=c['copper'], family='mono', weight=700, spacing=2.4)
                + text(132, 44, ex.capability, size=11.5, fill=c['dim'], family='mono', spacing=2.2)
                + "</g>")
    tag_w = len(ex.industry) * 8 + 26
    body.append(f'<g class="rise" {delay(0.05)}>'
                f'<rect x="{W - 32 - tag_w:.1f}" y="27" width="{tag_w:.1f}" height="24" rx="12" fill="none" stroke="{c["line"]}"/>'
                + text(W - 32 - tag_w / 2, 43.5, ex.industry, size=11, fill=c['soft'], family='mono', anchor='middle', spacing=1.4)
                + "</g>")
    body.append(f'<g class="rise" {delay(0.12)}>' + text(30, 92, ex.title, size=36, fill=c['text'], weight=800, spacing=-1)
                + text(32, 122, ex.tagline, size=16, fill=c['soft']) + "</g>")

    uri, ratio = shot_uri(ex.shot, 900)
    frame_w = 548
    frame, frame_h = browser_frame(32, 150, frame_w, uri, ratio, ex.host, c)
    body.append(f'<g class="rise" {delay(0.25)}>{frame}</g>')

    px, pw = 608, W - 608 - 32
    body.append(f'<rect x="{px - 14}" y="150" width="{pw + 14}" height="{frame_h:.1f}" rx="12" fill="{c["panel"]}" stroke="{c["line"]}"/>')
    body.append(text(px + 4, 178, ex.trace_title, size=10.5, fill=c['dim'], family='mono', weight=700, spacing=1.6))
    body.append(f'<line x1="{px + 4}" x2="{px + pw - 14}" y1="190" y2="190" stroke="{c["line"]}"/>')
    if ex.sequence:
        body.append(_sequence(ex, px - 4, 212, pw - 6, c, start=0.6))
    else:
        body.append(_stepper(ex, px + 4, 218, pw - 22, c, start=0.6))
    body.append(text(px + 4, 150 + frame_h - 14, ex.footnote, size=10, fill=c['dim'], family='mono'))

    flow = "; ".join(s.label for s in ex.steps) or "; ".join(f"{a} to {b}: {l}" for a, b, l, _ in ex.sequence)
    desc = f"{ex.title}, {ex.industry.lower()}. {ex.tagline} A real screenshot of the product beside the flow: {flow}."
    return svg_document(W, H, f"Exhibit {ex.number}: {ex.title}", desc.replace(";", ","), theme, "\n".join(body))


# --------------------------------------------------------------------------
# 05  How I build: six stages
# --------------------------------------------------------------------------

PROCESS = [
    ("Understand", "the business", "how it runs and earns"),
    ("Find", "the opportunity", "the problem worth fixing"),
    ("Prototype", "the experience", "fast, with AI beside me"),
    ("Engineer", "the system", "AI, APIs, data and UI"),
    ("Break it", "on purpose", "failure cases first"),
    ("Ship", "and improve", "watch it used, iterate"),
]


def build_process(theme: str) -> str:
    c = THEMES[theme]
    W, H = 960, 220
    x0, step = 92, (960 - 184) / (len(PROCESS) - 1)
    body = [f'<line x1="{x0}" x2="{W - x0}" y1="86" y2="86" stroke="{c["line"]}" stroke-width="2"/>']
    length = W - 2 * x0
    body.append(f'<line x1="{x0}" x2="{W - x0}" y1="86" y2="86" stroke="{c["copper"]}" stroke-opacity=".55" stroke-width="2"/>')
    cycle = 9.0
    body.append(playhead(f"M{x0},86 H{W - x0}", 0.05, 0.6, cycle, c["copper"], r=5))
    for i in range(len(PROCESS)):
        at = 0.05 + 0.55 * i / (len(PROCESS) - 1)
        body.append(flash(f'<rect x="{x0 + i * step - 70:.1f}" y="56" width="140" height="146" rx="14" fill="{c["copper"]}"',
                          at, cycle, peak=0.1, width=0.12))
    for i, (verb, obj, note) in enumerate(PROCESS):
        x = x0 + i * step
        body.append(f'<g class="rise" {delay(0.3 + i * 0.45)}>'
                    f'<circle cx="{x:.1f}" cy="86" r="22" fill="{c["panel"]}" stroke="{c["copper"] if i in (0, 5) else c["ice"]}" stroke-width="1.6"/>'
                    + text(x, 91, f"0{i + 1}", size=13, fill=c['text'], family='mono', weight=700, anchor='middle')
                    + text(x, 142, verb, size=16, fill=c['text'], weight=700, anchor='middle')
                    + text(x, 162, obj, size=13.5, fill=c['soft'], anchor='middle')
                    + text(x, 186, note, size=12, fill=c['dim'], anchor='middle')
                    + "</g>")
    body.insert(0, text(32, 38, "HOW A PRODUCT GETS BUILT, END TO END", size=11, fill=c['dim'], family='mono', spacing=2.2))
    desc = "Six stages: " + ", ".join(f"{v} {o} ({n})" for v, o, n in PROCESS) + "."
    return svg_document(W, H, "How I build a product, end to end", desc, theme, "\n".join(body))


# --------------------------------------------------------------------------
# 06  Engineering atlas
# --------------------------------------------------------------------------

ATLAS = [
    ("AI EVALUATION AND TRUST", "ice", ["Backstop", "Verity", "QUANTUM coach"]),
    ("RECOVERY AND RELIABILITY", "copper", ["Move Relay", "Proof Layer", "Daysheet"]),
    ("VERIFYING OPERATIONS", "green", ["ShelfTrace", "Recovery Agent", "CanopyOps"]),
    ("DATA AND DECISIONS", "amber", ["Revenue Signal", "Threshold", "Value Shift"]),
    ("BUSINESS WORKFLOWS", "ice", ["ISL Compiler", "NexusWatch", "Savy Live Ops"]),
    ("CONSUMER PRODUCTS", "copper", ["Future Vision", "First Scene", "FanFlow AI"]),
]


def build_atlas(theme: str) -> str:
    c = THEMES[theme]
    W, H = 960, 600
    cx, cy = W / 2, 306
    body = [text(32, 44, "ENGINEERING ATLAS", size=11.5, fill=c['copper'], family='mono', weight=700, spacing=2.4),
            text(196, 44, "PROJECTS GROUPED BY THE PROBLEM THEY INVESTIGATE", size=11.5, fill=c['dim'], family='mono', spacing=2)]
    body.append(f'<circle cx="{cx}" cy="{cy}" r="150" fill="none" stroke="{c["line"]}" stroke-dasharray="2 6"/>')
    body.append(f'<circle cx="{cx}" cy="{cy}" r="96" fill="none" stroke="{c["line"]}" stroke-opacity=".7"/>')
    box_w, box_h = 236, 118
    positions = [(32, 84), (W - 32 - box_w, 84), (32, 246), (W - 32 - box_w, 246), (32, 408), (W - 32 - box_w, 408)]
    for i, ((title, color_key, projects), (bx, by)) in enumerate(zip(ATLAS, positions)):
        color = c[color_key]
        ax = bx + box_w if bx < cx else bx
        ay = by + box_h / 2
        mid_x = (ax + cx) / 2
        path = f"M{ax:.1f},{ay:.1f} C{mid_x:.1f},{ay:.1f} {mid_x:.1f},{cy:.1f} {cx - (60 if bx < cx else -60):.1f},{cy:.1f}"
        body.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-opacity=".6" stroke-width="1.4"/>')
        body.append(playhead(path, 0.05 + i * 0.1, 0.25 + i * 0.1, 9.0, color, r=3.5))
        lines = "".join(text(bx + 20, by + 62 + j * 20, p, size=14, fill=c['text'], weight=600 if j == 0 else 500)
                        for j, p in enumerate(projects))
        body.append(f'<g class="rise" {delay(0.2 + i * 0.1)}>'
                    f'<rect x="{bx}" y="{by}" width="{box_w}" height="{box_h}" rx="14" fill="{c["panel"]}" stroke="{c["line"]}"/>'
                    f'<rect x="{bx}" y="{by + 18}" width="3" height="{box_h - 36}" rx="1.5" fill="{color}"/>'
                    + text(bx + 20, by + 32, title, size=10.5, fill=color, family='mono', weight=700, spacing=1.3)
                    + lines + "</g>")
    photo = portrait_uri(150)
    body.append(f"""<g class="rise" {delay(1.1)}>
  <circle cx="{cx}" cy="{cy}" r="62" fill="{c['panel']}" stroke="{c['copper']}" stroke-width="1.6"/>
  <clipPath id="atlasface"><circle cx="{cx}" cy="{cy - 10}" r="30"/></clipPath>
  <image x="{cx - 30}" y="{cy - 40}" width="60" height="60" href="{photo}" xlink:href="{photo}" clip-path="url(#atlasface)"/>
  {text(cx, cy + 40, "PAVAN", size=12, fill=c['copper'], family='mono', weight=700, anchor='middle', spacing=2)}
</g>""")
    body.append(text(W / 2, H - 22, "Links to every project are listed below this map", size=10.5, fill=c['dim'], family='mono', anchor='middle'))
    desc = " ".join(f"{t.title()}: {', '.join(p)}." for t, _, p in ATLAS)
    return svg_document(W, H, "Engineering atlas: projects grouped by the problem they investigate", desc, theme, "\n".join(body))


# --------------------------------------------------------------------------
# 06  Research and professional impact
# --------------------------------------------------------------------------
# Every figure below comes from Pavan's own portfolio records
# (portfolio-main/src/data/experiences.js). Reach numbers only.

def photo_uri(name: str, width: int, height: int, focus_y: float = 0.5) -> str:
    """Crop a photo in assets/shots to fill width x height, keeping `focus_y` in view."""
    image = Image.open(SHOTS / f"{name}.jpg").convert("RGB")
    target = width / height
    if image.width / image.height > target:
        new_w = round(image.height * target)
        left = (image.width - new_w) // 2
        image = image.crop((left, 0, left + new_w, image.height))
    else:
        new_h = round(image.width / target)
        top = max(0, min(image.height - new_h, round(image.height * focus_y - new_h / 2)))
        image = image.crop((0, top, image.width, top + new_h))
    return jpeg_data_uri(image.resize((width * 2, height * 2), Image.LANCZOS), width * 2, quality=80)


def _pill(right_x: float, y: float, label: str, c: dict, color: str | None = None) -> str:
    w = len(label) * 8 + 26
    return (f'<rect x="{right_x - w:.1f}" y="{y}" width="{w:.1f}" height="24" rx="12" fill="none" stroke="{color or c["line"]}"/>'
            + text(right_x - w / 2, y + 16.5, label, size=11, fill=color or c['soft'], family='mono', anchor='middle', spacing=1.4))


@dataclass
class Station:
    years: str
    org: str
    role: str
    big: str
    caption: tuple[str, str]
    color: str


JOURNEY = [
    Station("2023 TO 2025", "University of North Texas", "Research and outreach",
            "10,000", ("the campus community", "Scrappy AI was built for"), "green"),
    Station("2025", "Krowd Guide", "Founding Software Engineer",
            "12,000+", ("people reached", "at live venues"), "ice"),
    Station("2025 TO 2026", "Vosyn", "Machine Learning Intern",
            "Voice + video", ("localization models,", "gated before release"), "ice"),
    Station("2026 TO NOW", "100 Miles of Summer", "Software Engineer, Full Stack AI",
            "10,000+", ("subscribers coaching", "with QUANTUM"), "copper"),
]


def build_journey(theme: str) -> str:
    c = THEMES[theme]
    W, H = 960, 330
    x0, x1, ty = 120, W - 120, 112
    step = (x1 - x0) / (len(JOURNEY) - 1)
    body = [text(32, 44, "THE PATH SO FAR", size=11.5, fill=c['copper'], family='mono', weight=700, spacing=2.4),
            text(176, 44, "FROM UNIVERSITY RESEARCH TO PRODUCTION AI", size=11.5, fill=c['dim'], family='mono', spacing=2)]
    body.append(f'<line x1="{x0 - 60}" x2="{x1 + 60}" y1="{ty}" y2="{ty}" stroke="{c["line"]}" stroke-width="2"/>')
    body.append(f'<line x1="{x0}" x2="{x1}" y1="{ty}" y2="{ty}" stroke="{c["copper"]}" stroke-opacity=".5" stroke-width="2"/>')
    cycle = 9.0
    body.append(playhead(f"M{x0},{ty} H{x1}", 0.05, 0.6, cycle, c["copper"], r=5))
    for i, s in enumerate(JOURNEY):
        x = x0 + i * step
        color = c[s.color]
        at = 0.05 + 0.55 * i / (len(JOURNEY) - 1)
        body.append(flash(f'<rect x="{x - 108:.1f}" y="70" width="216" height="244" rx="14" fill="{color}"', at, cycle, peak=0.08, width=0.12))
        current = i == len(JOURNEY) - 1
        body.append(text(x, 84, s.years, size=11, fill=c['dim'], family='mono', anchor='middle', spacing=1.6))
        body.append(f'<circle cx="{x:.1f}" cy="{ty}" r="11" fill="{c["panel"]}" stroke="{color}" stroke-width="2"/>')
        pulse = 'class="pulse" ' if current else ""
        body.append(f'<circle {pulse}cx="{x:.1f}" cy="{ty}" r="4.5" fill="{color}"/>')
        big_size = 30 if len(s.big) < 9 else 22
        body.append(text(x, 158, s.org, size=16.5, fill=c['text'], weight=700, anchor='middle')
                    + text(x, 180, s.role, size=12.5, fill=c['soft'], anchor='middle')
                    + f'<line x1="{x - 40:.1f}" x2="{x + 40:.1f}" y1="200" y2="200" stroke="{c["line"]}"/>'
                    + text(x, 240, s.big, size=big_size, fill=color, weight=800, anchor='middle', spacing=-0.6)
                    + text(x, 266, s.caption[0], size=12.5, fill=c['soft'], anchor='middle')
                    + text(x, 284, s.caption[1], size=12.5, fill=c['soft'], anchor='middle'))
    desc = "Career path. " + " ".join(
        f"{s.years.lower()}, {s.org}, {s.role}: {s.big} {s.caption[0]} {s.caption[1]}." for s in JOURNEY)
    return svg_document(W, H, "From university research to production AI", desc, theme, "\n".join(body))


SCRAPPY_STATS = [
    ("10,000", "campus community", "it was built for"),
    ("5", "person core team", "with faculty support"),
    ("20+", "workshops", "I designed and ran"),
    ("200+", "learners", "building with AI"),
]


def build_scrappy(theme: str) -> str:
    c = THEMES[theme]
    W, H = 960, 648
    g = c['green']
    body = [text(32, 44, "UNIVERSITY OF NORTH TEXAS", size=11.5, fill=g, family='mono', weight=700, spacing=2.4),
            text(292, 44, "AI FIRST DISCOVERY INITIATIVE", size=11.5, fill=c['dim'], family='mono', spacing=2),
            _pill(W - 32, 27, "2023 TO 2025", c, g),
            text(30, 92, "Scrappy AI", size=36, fill=c['text'], weight=800, spacing=-1),
            text(32, 122, "A campus assistant that answers from UNT sources and shows where each answer came from.",
                 size=16, fill=c['soft'])]

    uri, ratio = shot_uri("scrappy", 900, crop_height_ratio=0.7)
    frame, frame_h = browser_frame(32, 150, 548, uri, ratio, "scrappy / unt academic assistant", c)
    body.append(frame)

    # Right column: a real workshop photo, then the reach in a 2 x 2 grid.
    rx, rw = 604, W - 604 - 32
    ph = 168
    photo = photo_uri("unt-workshop", rw, ph, focus_y=0.42)
    body.append(f"""<clipPath id="workshop"><rect x="{rx}" y="150" width="{rw}" height="{ph}" rx="12"/></clipPath>
<image x="{rx}" y="150" width="{rw}" height="{ph}" preserveAspectRatio="xMidYMid slice" href="{photo}" xlink:href="{photo}" clip-path="url(#workshop)"/>
<rect x="{rx}" y="{150 + ph - 34}" width="{rw}" height="34" fill="#0C1119" opacity=".72" clip-path="url(#workshop)"/>
<rect x="{rx}" y="150" width="{rw}" height="{ph}" rx="12" fill="none" stroke="{c['line']}"/>""")
    body.append(text(rx + 14, 150 + ph - 12, "Teaching JavaScript at Discovery Park", size=12.5, fill="#E8EEF5", weight=600))

    gy, gap = 150 + ph + 14, 12
    cw = (rw - gap) / 2
    ch = (150 + frame_h - gy - gap) / 2
    for i, (big, l1, l2) in enumerate(SCRAPPY_STATS):
        x = rx + (i % 2) * (cw + gap)
        y = gy + (i // 2) * (ch + gap)
        body.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="12" fill="{c["panel"]}" stroke="{c["line"]}"/>'
                    f'<rect x="{x:.1f}" y="{y + 14:.1f}" width="3" height="{ch - 28:.1f}" rx="1.5" fill="{g}"/>'
                    + text(x + 18, y + 40, big, size=28, fill=c['text'], weight=800, spacing=-0.6)
                    + text(x + 18, y + 62, l1, size=12.5, fill=c['soft'])
                    + text(x + 18, y + 78, l2, size=12.5, fill=c['dim']))
        body.append(flash(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="12" fill="{g}"',
                          0.1 + i * 0.12, 8.0, peak=0.12, width=0.14))

    fy = 150 + frame_h + 34
    body.append(f'<line x1="32" x2="{W - 32}" y1="{fy - 18}" y2="{fy - 18}" stroke="{c["line"]}"/>')
    body.append(text(32, fy + 2, "PUBLISHED", size=10.5, fill=g, family='mono', weight=700, spacing=1.8)
                + text(128, fy + 2, "Bridging Technology, Creativity and Outreach, UNT Digital Library, 2025",
                       size=13, fill=c['soft']))
    desc = ("Scrappy AI, University of North Texas, AI First Discovery Initiative. A campus assistant that answers from "
            "UNT sources and shows where each answer came from. A real screenshot of Scrappy beside a photo of a "
            "JavaScript workshop at Discovery Park. " + " ".join(f"{b} {l1} {l2}." for b, l1, l2 in SCRAPPY_STATS)
            + " Published in the UNT Digital Library, 2025.")
    return svg_document(W, H, "Scrappy AI at the University of North Texas", desc, theme, "\n".join(body))


def logo_uri(name: str, size: int) -> str:
    """A small logo from assets/shots as a PNG data URI, at 2x for sharp edges."""
    image = Image.open(SHOTS / f"{name}.png").convert("RGBA").resize((size * 2, size * 2), Image.LANCZOS)
    buffer = io.BytesIO()
    image.save(buffer, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()


def logo_tile(name: str, x: float, y: float, size: int, c: dict) -> str:
    """A logo in a rounded square with a hairline border."""
    uri = logo_uri(name, size)
    clip = f"logo-{name}"
    return (f'<clipPath id="{clip}"><rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{size / 4}"/></clipPath>'
            f'<image x="{x}" y="{y}" width="{size}" height="{size}" href="{uri}" xlink:href="{uri}" clip-path="url(#{clip})"/>'
            f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{size / 4}" fill="none" stroke="{c["line"]}"/>')


def build_unt_banner(theme: str) -> str:
    """Chapter opener for UNT: the Discovery Park campus photo, with the story set low so the building sign shows."""
    c = THEMES[theme]
    W, H = 960, 420
    photo = photo_uri("unt-campus", W, H, focus_y=0.5)
    logo = logo_uri("unt-logo", 56)
    on_photo, soft, accent = "#E8EEF5", "#D5DEE8", "#6FD3A5"
    body = [f"""<defs>
  <linearGradient id="untfloor" x1="0" x2="0" y1="0" y2="1">
    <stop offset=".28" stop-color="#0C1119" stop-opacity="0"/>
    <stop offset=".72" stop-color="#0C1119" stop-opacity=".82"/>
    <stop offset="1" stop-color="#0C1119" stop-opacity=".94"/>
  </linearGradient>
  <linearGradient id="untside" x1="0" x2="1" y1="0" y2="0">
    <stop offset="0" stop-color="#0C1119" stop-opacity=".55"/>
    <stop offset=".62" stop-color="#0C1119" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="untlogo"><circle cx="70" cy="200" r="28"/></clipPath>
</defs>
<image x="0" y="0" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice" href="{photo}" xlink:href="{photo}"/>
<rect width="{W}" height="{H}" fill="url(#untfloor)"/>
<rect width="{W}" height="{H}" fill="url(#untside)"/>
<image x="42" y="172" width="56" height="56" href="{logo}" xlink:href="{logo}" clip-path="url(#untlogo)"/>"""]
    body.append(text(114, 196, "WHERE MY AI ENGINEERING JOURNEY BEGAN", size=11.5, fill=accent, family='mono', weight=700, spacing=2.2))
    body.append(text(114, 218, "DISCOVERY PARK, DENTON  /  2023 TO 2025", size=11, fill="#C9D3DE", family='mono', spacing=1.8))
    body.append(text(40, 282, "University of North Texas", size=40, fill=on_photo, weight=800, spacing=-1.2))
    body.append(text(42, 314, "Where I started building with AI, taught it to others", size=17, fill=soft))
    body.append(text(42, 338, "and helped build the campus assistant below.", size=17, fill=soft))
    chips = ["Scrappy AI", "AI First Discovery Initiative", "20+ workshops", "Published research"]
    x = 42.0
    for label in chips:
        w = len(label) * 7.4 + 28
        body.append(f'<rect x="{x:.1f}" y="362" width="{w:.1f}" height="28" rx="14" fill="#0C1119" fill-opacity=".6" stroke="{accent}" stroke-opacity=".6"/>'
                    + text(x + w / 2, 380.5, label, size=12.5, fill=on_photo, weight=600, anchor='middle'))
        x += w + 10
    body.append(text(W - 18, H - 14, "Photo: University of North Texas", size=10, fill=on_photo, anchor='end',
                     extra='opacity=".75"'))
    desc = ("Where my AI engineering journey began. University of North Texas, Discovery Park in Denton, 2023 to 2025. "
            "Where I started building with AI, taught it to others and helped build the campus assistant below. "
            "Scrappy AI, AI First Discovery Initiative, 20+ workshops, published research. "
            "Photo of the Discovery Park building by the University of North Texas.")
    return svg_document(W, H, "University of North Texas, where my AI engineering began", desc, theme, "\n".join(body))


SCRAPPY_SOURCES = ["Course information", "Academic resources", "Campus services"]
SCRAPPY_AUDIENCE = ["Students", "Faculty", "Researchers"]


def build_scrappy_flow(theme: str) -> str:
    """A simplified, clearly labelled view of how Scrappy answers a question."""
    c = THEMES[theme]
    W, H = 960, 274
    g = c['green']
    body = [text(32, 40, "HOW SCRAPPY ANSWERS", size=11.5, fill=g, family='mono', weight=700, spacing=2.4),
            text(W - 32, 40, "SIMPLIFIED VIEW", size=11, fill=c['dim'], family='mono', anchor='end', spacing=2)]
    bw, bh = 196, 40
    cx, cy, cw, ch = W / 2, 148, 252, 92
    cycle = 8.0
    for side, labels, x in (("in", SCRAPPY_SOURCES, 32), ("out", SCRAPPY_AUDIENCE, W - 32 - bw)):
        for i, label in enumerate(labels):
            y = 76 + i * 56
            body.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="10" fill="{c["panel"]}" stroke="{c["line"]}"/>'
                        + text(x + bw / 2, y + 25, label, size=14, fill=c['text'], weight=600, anchor='middle'))
            if side == "in":
                ax, ay, bx = x + bw, y + bh / 2, cx - cw / 2
                path = f"M{ax},{ay} C{(ax + bx) / 2},{ay} {(ax + bx) / 2},{cy} {bx},{cy}"
                start = 0.04 + i * 0.05
            else:
                ax, ay, bx = cx + cw / 2, cy, x
                path = f"M{ax},{ay} C{(ax + bx) / 2},{ay} {(ax + bx) / 2},{y + bh / 2} {bx},{y + bh / 2}"
                start = 0.5 + i * 0.05
            body.insert(2, f'<path d="{path}" fill="none" stroke="{g if side == "in" else c["ice"]}" stroke-opacity=".55" stroke-width="1.4"/>')
            body.append(playhead(path, start, start + 0.22, cycle, g if side == "in" else c['ice'], r=3.2))
    body.append(f'<rect x="{cx - cw / 2}" y="{cy - ch / 2}" width="{cw}" height="{ch}" rx="14" fill="{c["panel"]}" stroke="{g}" stroke-width="1.6"/>'
                + text(cx, cy - 10, "Scrappy AI", size=20, fill=c['text'], weight=800, anchor='middle')
                + text(cx, cy + 12, "finds the passage and answers", size=13, fill=c['soft'], anchor='middle')
                + text(cx, cy + 32, "every answer shows its source", size=12, fill=g, family='mono', anchor='middle'))
    body.append(flash(f'<rect x="{cx - cw / 2}" y="{cy - ch / 2}" width="{cw}" height="{ch}" rx="14" fill="{g}"', 0.36, cycle, peak=0.14, width=0.14))
    body.append(text(32, H - 18, "Conceptual. The source groups mirror the assistant's own quick actions.", size=10.5, fill=c['dim'], family='mono'))
    desc = ("A simplified, conceptual view of how Scrappy answers. Questions draw on "
            + ", ".join(s.lower() for s in SCRAPPY_SOURCES) + ". Scrappy finds the passage, answers and shows the source. "
            "It serves " + ", ".join(a.lower() for a in SCRAPPY_AUDIENCE) + ".")
    return svg_document(W, H, "How Scrappy answers, a simplified view", desc, theme, "\n".join(body))


KROWD_POINTS = [
    "Took it from a founder's idea to live venues",
    "Built KrowdGuard, an agent that tells attendees where not to go",
    "Kept it running when live traffic broke the first setup",
]


def build_krowd(theme: str) -> str:
    c = THEMES[theme]
    W, H = 960, 380
    ice = c['ice']
    body = [text(32, 44, "FOUNDING SOFTWARE ENGINEER", size=11.5, fill=ice, family='mono', weight=700, spacing=2.4),
            logo_tile("krowd-logo", 32, 62, 40, c),
            text(84, 94, "Krowd Guide", size=36, fill=c['text'], weight=800, spacing=-1),
            text(32, 132, "Live crowd intelligence for venues and events.", size=16, fill=c['soft']),
            text(32, 206, "12,000+", size=62, fill=c['copper'], weight=800, spacing=-2),
            text(34, 232, "people reached, field tested at AfroTech Houston", size=14, fill=c['soft'])]
    for i, point in enumerate(KROWD_POINTS):
        y = 274 + i * 30
        body.append(f'<circle cx="38" cy="{y - 4.5}" r="3.5" fill="{ice}"/>' + text(52, y, point, size=13.5, fill=c['text']))

    uri, ratio = shot_uri("krowd", 900)
    fw = 470
    fx = W - 32 - fw
    fh = fw * ratio + 30
    fy = (H - fh) / 2 + 8
    body.append(_pill(W - 32, 27, "JUN TO DEC 2025", c))
    frame, _ = browser_frame(fx, fy, fw, uri, ratio, "krowd guide", c)
    body.append(frame)
    # A soft scan line over the live map, the only motion here.
    body.append(f'<g class="motion"><rect x="{fx}" y="{fy + 30}" width="{fw}" height="2" fill="{ice}" opacity=".0">'
                f'<animate attributeName="y" values="{fy + 30};{fy + fh - 2}" dur="5s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0;.5;.5;0" keyTimes="0;.1;.9;1" dur="5s" repeatCount="indefinite"/></rect></g>')
    desc = ("Krowd Guide. Founding software engineer, June to December 2025. Live crowd intelligence for venues and events. "
            "12,000+ people reached, field tested at AfroTech Houston. " + " ".join(p + "." for p in KROWD_POINTS)
            + " A real screenshot of the Krowd Guide home page.")
    return svg_document(W, H, "Krowd Guide, founding software engineer", desc, theme, "\n".join(body))


# --------------------------------------------------------------------------
# Product collection thumbnails (real screenshots in a quiet frame)
# --------------------------------------------------------------------------

COLLECTION = [
    # (file stem in assets/shots, host shown in the frame)
    ("proof-layer", "lullaby-rho.vercel.app"),
    ("threshold", "threshold-bice.vercel.app"),
    ("canopyops", "canopyops-uvm.vercel.app"),
    ("value-shift", "value-shift.vercel.app"),
    ("isl", "isl-performance-compiler.vercel.app"),
    ("future-vision", "100-mos-future-vision.vercel.app"),
    ("daysheet", "onemare.vercel.app"),
    ("savy", "sicily-mu.vercel.app"),
    ("first-scene", "first-scene.vercel.app"),
    ("fanflow", "fan-flow-ai.vercel.app"),
    ("nexuswatch", "nexus-watch-xem.vercel.app"),
    ("move-relay-theater", "utility-connect-move-relay.vercel.app"),
]


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    for name in (("segoeuib.ttf" if bold else "segoeui.ttf"), "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def build_thumbnail(stem: str, host: str) -> Path:
    """Screenshot inside a neutral browser frame. Neutral grey works on both themes."""
    scale = 2
    w, shot_h, bar = 600 * scale, 375 * scale, 30 * scale
    shot = Image.open(SHOTS / f"{stem}.jpg").convert("RGB")
    shot = shot.crop((0, 0, shot.width, round(shot.width * 0.625))).resize((w, shot_h), Image.LANCZOS)
    card = Image.new("RGB", (w, shot_h + bar), "#1B2737")
    draw = ImageDraw.Draw(card)
    for i in range(3):
        draw.ellipse((16 * scale + i * 15 * scale - 9, bar / 2 - 9, 16 * scale + i * 15 * scale + 9, bar / 2 + 9), fill="#3A4B61")
    font = _font(11 * scale)
    tw = draw.textlength(host, font=font)
    draw.rounded_rectangle((w / 2 - tw / 2 - 18, 7 * scale, w / 2 + tw / 2 + 18, 23 * scale), radius=8 * scale, fill="#111A26")
    draw.text((w / 2 - tw / 2, 8.5 * scale), host, fill="#8FA0B5", font=font)
    card.paste(shot, (0, bar))
    draw.rectangle((0, 0, card.width - 1, card.height - 1), outline="#2A3B52", width=2)
    card = card.resize((600, (shot_h + bar) // scale), Image.LANCZOS)
    PRODUCTS.mkdir(exist_ok=True)
    out = PRODUCTS / f"{stem}.jpg"
    card.save(out, "JPEG", quality=84, optimize=True, progressive=True)
    return out


# --------------------------------------------------------------------------

def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    written = []
    for theme in THEMES:
        for name, svg in [
            (f"hero-{theme}.svg", build_hero(theme)),
            (f"process-{theme}.svg", build_process(theme)),
            (f"atlas-{theme}.svg", build_atlas(theme)),
            (f"journey-{theme}.svg", build_journey(theme)),
            (f"scrappy-{theme}.svg", build_scrappy(theme)),
            (f"krowd-{theme}.svg", build_krowd(theme)),
            (f"unt-banner-{theme}.svg", build_unt_banner(theme)),
            (f"scrappy-flow-{theme}.svg", build_scrappy_flow(theme)),
            *[(f"exhibit-{ex.slug}-{theme}.svg", build_exhibit(ex, theme)) for ex in EXHIBITS],
        ]:
            if ";" in svg.split("<style>")[0].split("<desc")[1].split("</desc>")[0]:
                raise ValueError(f"{name}: description contains a semicolon")
            (ASSETS / name).write_text(svg, encoding="utf-8")
            written.append(name)
    thumbs = [build_thumbnail(stem, host).name for stem, host in COLLECTION]
    print(f"Wrote {len(written)} SVGs and {len(thumbs)} product thumbnails")


if __name__ == "__main__":
    main()
