"""Generate the animated SVGs used by the profile README.

Edit the HERO_* and CARDS data below, then run:

    python scripts/build_assets.py

Output goes to assets/. The SVGs use only system fonts and inline CSS/SMIL,
because GitHub serves README images through a proxy that blocks external
fonts and scripts.
"""

from __future__ import annotations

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

# --------------------------------------------------------------------------
# Hero: a terminal that "verifies" the profile's claims, one by one.
# --------------------------------------------------------------------------

HERO_NAME = "Pavankalyan Ghanta"
HERO_TAGLINE = "I build AI that checks its own work."
HERO_SUBLINE = "Full-Stack AI Engineer · 100 Miles of Summer · ex-Vosyn · ex-Krowd Guide"
HERO_COMMAND = "pavan verify --claims ./README.md"

# (claim, source tag, evidence)
HERO_CLAIMS = [
    (
        "ships AI that real people use",
        "100 Miles of Summer",
        "10,000+ subscribers train with the LLM coach I pitched and built",
    ),
    (
        "the model is never the source of truth",
        "Move Relay",
        "lost provider reply → UNKNOWN → reconcile. One order. Never two.",
    ),
    (
        "catches what a human review misses",
        "Threshold",
        "a one-operator policy edit silently widened 21 sessions → BLOCKED",
    ),
    (
        "holds up under real load",
        "Vosyn",
        "1,200+ concurrent requests at 274 ms p95, 5.2M-question eval gate",
    ),
]

HERO_VERDICT = "ELIGIBLE_FOR_HIRE"
HERO_VERDICT_NOTE = "4/4 claims verified · evidence below ↓"


def _fade(delay: float) -> str:
    """Inline style that fades an element in after `delay` seconds."""
    return f'class="in" style="animation-delay:{delay:.2f}s"'


def build_hero() -> str:
    width, height = 960, 580
    x = 48
    tag_x = width - 48

    # Typing animation for the command: reveal one character per step.
    char_w = 8.6  # generous monospace estimate at 15px, so the clip never cuts early
    cmd_chars = len(HERO_COMMAND) + 2  # "$ " prefix
    steps = ";".join(f"{i * char_w:.1f}" for i in range(cmd_chars + 1))
    type_start, type_dur = 0.4, cmd_chars * 0.045

    rows: list[str] = []
    y = 268
    t = type_start + type_dur + 0.35
    for i, (claim, tag, evidence) in enumerate(HERO_CLAIMS, start=1):
        rows.append(
            f'<g {_fade(t)}>'
            f'<text x="{x}" y="{y}" class="mono" fill="{CYAN}">[{i}/{len(HERO_CLAIMS)}]</text>'
            f'<text x="{x + 62}" y="{y}" class="mono" fill="{TEXT}">{escape(claim)}</text>'
            f'<text x="{tag_x}" y="{y}" class="mono tag" text-anchor="end">{escape(tag)}</text>'
            f"</g>"
        )
        t += 0.45
        rows.append(
            f'<g {_fade(t)}>'
            f'<text x="{x + 62}" y="{y + 26}" class="mono" fill="{GREEN}">✓</text>'
            f'<text x="{x + 84}" y="{y + 26}" class="mono" fill="{SOFT}">{escape(evidence)}</text>'
            f"</g>"
        )
        t += 0.55
        y += 62

    verdict_y = y + 8
    pill_w = len(HERO_VERDICT) * 9.4 + 28
    verdict = (
        f'<g {_fade(t + 0.2)}>'
        f'<text x="{x}" y="{verdict_y}" class="mono" fill="{DIM}">VERDICT</text>'
        f'<rect x="{x + 80}" y="{verdict_y - 19}" width="{pill_w:.0f}" height="28" rx="6" '
        f'fill="{GREEN}" fill-opacity="0.16" stroke="{GREEN}" stroke-opacity="0.6"/>'
        f'<text x="{x + 80 + pill_w / 2:.0f}" y="{verdict_y}" class="mono bold" fill="{GREEN}" '
        f'text-anchor="middle">{escape(HERO_VERDICT)}</text>'
        f'<text x="{x + 80 + pill_w + 16:.0f}" y="{verdict_y}" class="mono" fill="{DIM}">'
        f"{escape(HERO_VERDICT_NOTE)}</text>"
        f"</g>"
    )
    prompt_y = verdict_y + 40
    prompt = (
        f'<g {_fade(t + 0.7)}>'
        f'<text x="{x}" y="{prompt_y}" class="mono" fill="{GREEN}">$</text>'
        f'<rect class="cursor" x="{x + 18}" y="{prompt_y - 14}" width="9" height="18" fill="{SOFT}"/>'
        f"</g>"
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t d">
<title id="t">{escape(HERO_NAME)}: {escape(HERO_TAGLINE)}</title>
<desc id="d">A terminal runs "{escape(HERO_COMMAND)}" and checks four claims, each with evidence: {escape(" ".join(c[2] for c in HERO_CLAIMS))}. Verdict: {escape(HERO_VERDICT)}.</desc>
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
<text x="{width / 2:.0f}" y="27" text-anchor="middle" class="mono" style="font-size:12px" fill="{DIM}">pavan@ghanta: ~/verify</text>
<line x1="1" x2="{width - 1}" y1="43" y2="43" stroke="{BORDER}"/>

<text x="{x}" y="104" fill="url(#name)" style="font-family:{SANS}; font-size:46px; font-weight:800; letter-spacing:-0.5px">{escape(HERO_NAME)}</text>
<text x="{x}" y="142" fill="{TEXT}" style="font-family:{SANS}; font-size:23px; font-weight:600">{escape(HERO_TAGLINE)}</text>
<text x="{x}" y="170" fill="{DIM}" style="font-family:{SANS}; font-size:14px">{escape(HERO_SUBLINE)}</text>
<line x1="{x}" x2="{width - x}" y1="190" y2="190" stroke="{BORDER}" stroke-dasharray="3 5"/>

<g clip-path="url(#typing)">
  <text x="{x}" y="218" class="mono"><tspan fill="{GREEN}">$ </tspan><tspan fill="{TEXT}">{escape(HERO_COMMAND)}</tspan></text>
</g>
{chr(10).join(rows)}
{verdict}
{prompt}
</svg>
"""


# --------------------------------------------------------------------------
# Case-file cards: one per flagship project, each with a verdict "stamp".
# --------------------------------------------------------------------------

CARDS = [
    {
        "file": "card-move-relay.svg",
        "no": "01",
        "title": "Move Relay",
        "stamp": ("ONE ORDER", GREEN),
        "hook": [
            "A provider creates the order. The reply is lost.",
            "A blind retry means two orders. It won't guess.",
        ],
        "proof": [
            "lost reply → UNKNOWN → reconcile → recover",
            "596 tests on real Postgres, one-command verify",
        ],
        "stack": "TypeScript · Next.js · PostgreSQL · Ollama",
    },
    {
        "file": "card-threshold.svg",
        "no": "02",
        "title": "Threshold",
        "stamp": ("BLOCKED", RED),
        "hook": [
            "A one-operator policy edit looked cosmetic.",
            "It silently widened 21 checkout sessions.",
        ],
        "proof": [
            "200 sessions replayed, fail-closed proofs",
            "HMAC audit trail · no LLM in the decision",
        ],
        "stack": "FastAPI · Next.js · Python",
    },
    {
        "file": "card-verity.svg",
        "no": "03",
        "title": "Verity",
        "stamp": ("VERIFIED", GREEN),
        "hook": [
            "A contract AI can quote the right passage",
            "and still reach the wrong conclusion.",
        ],
        "proof": [
            "code checks every quote, word for word",
            "local Qwen3 8B · $0 · rebuilds to same hash",
        ],
        "stack": "FastAPI · Next.js · Ollama · BM25",
    },
    {
        "file": "card-shelftrace.svg",
        "no": "04",
        "title": "ShelfTrace",
        "stamp": ("ZONE BLOCKED", RED),
        "hook": [
            "Shelf label says $4.19. Register charges $4.49.",
            "Caught in a 2-store canary, before the zone.",
        ],
        "proof": [
            "POS, shelf label and online must agree",
            "canary · transactional outbox · rollback",
        ],
        "stack": "FastAPI · PostgreSQL · Next.js",
    },
]


def build_card(card: dict) -> str:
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
<title id="t">Case file {card['no']}: {escape(card['title'])}. {escape(' '.join(card['hook']))} Verdict: {escape(stamp_text)}.</title>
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
<text x="28" y="40" class="mono" style="font-size:11px; letter-spacing:2.5px" fill="{DIM}">CASE FILE {card['no']}</text>
<text x="28" y="78" fill="{TEXT}" style="font-family:{SANS}; font-size:28px; font-weight:800; letter-spacing:-0.3px">{escape(card['title'])}</text>
<g transform="translate({width - 28 - stamp_w / 2:.0f} 60) rotate(-8)">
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


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "hero.svg").write_text(build_hero(), encoding="utf-8")
    for card in CARDS:
        (ASSETS / card["file"]).write_text(build_card(card), encoding="utf-8")
    print(f"Wrote hero.svg and {len(CARDS)} cards to {ASSETS}")


if __name__ == "__main__":
    main()
