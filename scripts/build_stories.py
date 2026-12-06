"""Draw the visuals that turn the README's longer passages into pictures.

    python scripts/build_stories.py

Run after build_assets.py (it reuses that module's tokens and helpers). Writes,
in both themes:

  assets/capabilities-*.svg      what I bring to a team, six strengths with proof
  assets/quantum-map-*.svg       what a member feels, and what I built under it
  assets/quantum-xray-*.svg      the layers underneath the QUANTUM coach
  assets/backstop-exhibit-*.svg  Backstop's real screen and its documented finding

Every label comes from the README's own text or the project's documentation.
The README keeps the full text in a fold under each picture.
"""

from __future__ import annotations

from build_assets import (ASSETS, BACKSTOP_FINDING, EXHIBITS, THEMES, _font, browser_frame, delay, flash, logo_tile,
                          logo_mark, playhead, shot_uri, svg_document, text)

# --------------------------------------------------------------------------
# Small geometric icons, drawn on a 28 unit square
# --------------------------------------------------------------------------

ICON_PATHS = {
    "bars": '<path d="M2 26H26"/><rect x="4" y="16" width="5" height="10" rx="1"/>'
            '<rect x="11.5" y="10" width="5" height="16" rx="1"/><rect x="19" y="4" width="5" height="22" rx="1"/>',
    "spark": '<path d="M14 2L17 11L26 14L17 17L14 26L11 17L2 14L11 11Z"/>',
    "nodes": '<path d="M6 21L14 7L22 21H6"/><circle cx="14" cy="7" r="3.6"/>'
             '<circle cx="6" cy="21" r="3.6"/><circle cx="22" cy="21" r="3.6"/>',
    "layers": '<path d="M14 3L26 9L14 15L2 9Z"/><path d="M2 14L14 20L26 14"/><path d="M2 19L14 25L26 19"/>',
    "shield": '<path d="M14 2L25 6V13C25 20 20 24.5 14 26.5C8 24.5 3 20 3 13V6Z"/><path d="M9 14L12.5 17.5L19 10.5"/>',
    "book": '<path d="M14 7C10 4.5 6 4 2 5V23C6 22 10 22.5 14 25C18 22.5 22 22 26 23V5C22 4 18 4.5 14 7Z"/><path d="M14 7V25"/>',
}


def icon(kind: str, x: float, y: float, color: str, size: float = 28) -> str:
    s = size / 28
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f})" fill="{color}" fill-opacity=".12" '
            f'stroke="{color}" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round">{ICON_PATHS[kind]}</g>')


# --------------------------------------------------------------------------
# What I bring to a team
# --------------------------------------------------------------------------

CAPABILITIES = [
    ("bars", "copper", "Business sense", ("Learns how a business runs", "and earns before writing code"), "Revenue Signal"),
    ("spark", "copper", "Product initiative", ("Finds the product nobody", "has asked for yet"), "QUANTUM"),
    ("nodes", "ice", "Agentic AI", ("The model proposes, then", "code and people decide"), "Verity  /  Recovery Agent"),
    ("layers", "ice", "Full stack", ("From the data model to", "the screen people use"), "Move Relay  /  ShelfTrace"),
    ("shield", "green", "Engineering judgment", ("Questions AI results,", "including my own"), "Backstop"),
    ("book", "green", "Research and teaching", ("Built with faculty, and taught", "200+ learners to build"), "Scrappy AI"),
]


def build_capabilities(theme: str) -> str:
    c = THEMES[theme]
    W, H = 960, 500
    body = [text(32, 40, "SIX STRENGTHS", size=11.5, fill=c['copper'], family='mono', weight=700, spacing=2.4),
            text(W - 32, 40, "EACH ONE PROVEN IN A PRODUCT I BUILT", size=11, fill=c['dim'], family='mono', anchor='end', spacing=1.8)]
    cw, ch = 272, 164
    cols, rows = [32, 344, 656], [62, 304]
    hub_x, hub_y = W / 2, 266
    # Connectors first, so the cards and the hub sit on top of them.
    for i in range(6):
        col, row = i % 3, i // 3
        ax = cols[col] + cw / 2
        ay = rows[0] + ch if row == 0 else rows[1]
        body.append(f'<line x1="{hub_x}" y1="{hub_y}" x2="{ax:.1f}" y2="{ay}" stroke="{c["line"]}" stroke-width="1.4" stroke-dasharray="4 5"/>'
                    f'<circle cx="{ax:.1f}" cy="{ay}" r="3.4" fill="{c[CAPABILITIES[i][1]]}"/>')
    for i, (kind, key, title, phrase, proof) in enumerate(CAPABILITIES):
        x, y = cols[i % 3], rows[i // 3]
        color = c[key]
        body.append(f'<g class="rise" {delay(0.15 + i * 0.12)}>'
                    f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="14" fill="{c["panel"]}" stroke="{c["line"]}"/>'
                    + icon(kind, x + 20, y + 20, color)
                    + text(x + cw - 20, y + 38, f"0{i + 1}", size=11, fill=c['dim'], family='mono', anchor='end', spacing=1)
                    + text(x + 20, y + 78, title, size=18.5, fill=c['text'], weight=700, spacing=-0.2)
                    + text(x + 20, y + 100, phrase[0], size=13.5, fill=c['soft'])
                    + text(x + 20, y + 118, phrase[1], size=13.5, fill=c['soft'])
                    + f'<line x1="{x + 20}" x2="{x + cw - 20}" y1="{y + 133}" y2="{y + 133}" stroke="{c["line"]}"/>'
                    + text(x + 20, y + 152, "PROOF", size=10, fill=c['dim'], family='mono', weight=700, spacing=1.4)
                    + text(x + 72, y + 152.5, proof, size=13.5, fill=color, weight=700)
                    + "</g>")
    body.append(f'<circle cx="{hub_x}" cy="{hub_y}" r="31" fill="{c["bg"]}" stroke="{c["copper"]}" stroke-opacity=".6" stroke-width="1.4"/>'
                + logo_mark(hub_x - 21, hub_y - 21, 42, clip_id="cap-logo"))
    desc = "What I bring to a team, six strengths each with the project that proves it. " + " ".join(
        f"{title}: {' '.join(p)}. Proof: {proof.replace('  /  ', ' and ')}." for _, _, title, p, proof in CAPABILITIES)
    return svg_document(W, H, "What I bring to a team", desc, theme, "\n".join(body))


# --------------------------------------------------------------------------
# QUANTUM: what a member feels, and what I built under it
# --------------------------------------------------------------------------

QUANTUM_PAIRS = [
    ("Miles that show up with no logging", "Wearable sync that never counts a walk twice"),
    ("Coaching they can trust", "A check on every answer, with a safe reply ready"),
    ("A wearable that stays connected", "Account linking that repairs a dropped connection"),
    ("Problems fixed before anyone notices", "An ops console that shows sync problems first"),
    ("A coach that only gets better", "A gate that blocks any update that answers worse"),
]


def build_quantum_map(theme: str) -> str:
    c = THEMES[theme]
    W, H = 960, 410
    body = [text(32, 40, "WHAT A MEMBER FEELS, AND WHAT I BUILT UNDER IT", size=11.5, fill=c['copper'], family='mono', weight=700, spacing=2.2),
            text(W - 32, 40, "100 MILES OF SUMMER APP", size=11, fill=c['dim'], family='mono', anchor='end', spacing=1.8),
            text(32, 80, "ON THE SURFACE", size=10.5, fill=c['copper'], family='mono', weight=700, spacing=1.6),
            text(560, 80, "UNDERNEATH", size=10.5, fill=c['ice'], family='mono', weight=700, spacing=1.6)]
    lx, lw, rx, rw, mid = 32, 344, 560, 368, 468
    body.append(f'<line x1="{mid}" x2="{mid}" y1="88" y2="{H - 34}" stroke="{c["line"]}" stroke-dasharray="3 5"/>')
    cycle = 9.0
    for i, (surface, under) in enumerate(QUANTUM_PAIRS):
        y = 96 + i * 58
        cy = y + 22
        path = f"M{lx + lw},{cy} H{rx}"
        body.append(f'<path d="{path}" stroke="{c["line"]}" stroke-width="1.4"/>'
                    f'<circle cx="{mid}" cy="{cy}" r="4" fill="{c["bg"]}" stroke="{c["copper"]}" stroke-width="1.4"/>')
        body.append(playhead(path, 0.05 + i * 0.12, 0.2 + i * 0.12, cycle, c['ice'], r=3))
        body.append(f'<g class="rise" {delay(0.1 + i * 0.1)}>'
                    f'<rect x="{lx}" y="{y}" width="{lw}" height="44" rx="10" fill="{c["panel"]}" stroke="{c["copper"]}" stroke-opacity=".45"/>'
                    + text(lx + 18, y + 27.5, surface, size=14.5, fill=c['text'], weight=600)
                    + f'<rect x="{rx}" y="{y}" width="{rw}" height="44" rx="10" fill="{c["slate"]}" fill-opacity=".55" stroke="{c["ice"]}" stroke-opacity=".4"/>'
                    + text(rx + 18, y + 27.5, under, size=13.5, fill=c['soft'])
                    + "</g>")
    body.append(text(32, H - 14, "Each line pairs something a member notices with the part of the system that makes it work.",
                     size=11, fill=c['dim'], family='mono'))
    desc = "What a member feels, and what I built under it. " + " ".join(f"{a}: {b}." for a, b in QUANTUM_PAIRS)
    return svg_document(W, H, "What a member feels, and what I built under it", desc, theme, "\n".join(body))


# --------------------------------------------------------------------------
# QUANTUM: the layers underneath, as an exploded view
# --------------------------------------------------------------------------

XRAY_X, XRAY_W, SKEW, FACE, DEPTH = 120, 440, 22, 42, 12
QUANTUM_SOURCES = ["Apple Health", "Garmin", "Other wearables"]
QUANTUM_LAYERS = [  # (y, title, detail, colour key)
    (156, "Activity sync", "every walk counted once, from every source", "ice"),
    (252, "QUANTUM coaching", "personal coaching from the member's own activity", "copper"),
    (348, "Answer check", "every answer, before a member sees it", "text"),
]
QUANTUM_CONTROLS = [  # (centre y it lines up with, title, detail)
    (107, "Account linking", "repairs a dropped wearable connection"),
    (177, "Ops console", "shows the team a sync problem first"),
    (273, "Release test gate", "blocks an update that answers worse"),
]


def _slab(y: float, title: str, detail: str, color: str, c: dict) -> str:
    x, w = XRAY_X, XRAY_W
    top = f"{x + SKEW},{y} {x + w + SKEW},{y} {x + w},{y + FACE} {x},{y + FACE}"
    front = f"{x},{y + FACE} {x + w},{y + FACE} {x + w},{y + FACE + DEPTH} {x},{y + FACE + DEPTH}"
    side = f"{x + w},{y + FACE} {x + w + SKEW},{y} {x + w + SKEW},{y + DEPTH} {x + w},{y + FACE + DEPTH}"
    cx = x + w / 2 + SKEW / 2
    return (f'<polygon points="{front}" fill="{color}" fill-opacity=".16" stroke="{color}" stroke-opacity=".7"/>'
            f'<polygon points="{side}" fill="{color}" fill-opacity=".1" stroke="{color}" stroke-opacity=".7"/>'
            f'<polygon points="{top}" fill="{c["panel"]}" stroke="{color}" stroke-width="1.4"/>'
            + text(cx, y + 19, title, size=15, fill=c['text'], weight=700, anchor='middle')
            + text(cx, y + 35, detail, size=12, fill=c['soft'], anchor='middle'))


def build_quantum_xray(theme: str) -> str:
    c = THEMES[theme]
    W, H = 960, 580
    body = [text(32, 40, "THE ENGINEERING BENEATH THE COACH", size=11.5, fill=c['copper'], family='mono', weight=700, spacing=2.4),
            text(W - 32, 40, "CONCEPTUAL VIEW OF THE LIVE SYSTEM", size=11, fill=c['dim'], family='mono', anchor='end', spacing=1.8)]
    cycle = 9.0
    axis = XRAY_X + XRAY_W / 2 + SKEW / 2
    # Wearable sources, feeding the first layer.
    chip_w, gap = 132, 22
    sx = axis - (3 * chip_w + 2 * gap) / 2
    for i, name in enumerate(QUANTUM_SOURCES):
        x = sx + i * (chip_w + gap)
        mid = x + chip_w / 2
        path = f"M{mid:.1f},124 L{axis + (mid - axis) * 0.35:.1f},{QUANTUM_LAYERS[0][0]}"
        body.append(f'<path d="{path}" stroke="{c["ice"]}" stroke-opacity=".55" stroke-width="1.3"/>')
        body.append(playhead(path, 0.02 + i * 0.03, 0.12 + i * 0.03, cycle, c['ice'], r=2.8))
        body.append(f'<rect x="{x:.1f}" y="90" width="{chip_w}" height="34" rx="9" fill="{c["slate"]}" stroke="{c["line"]}"/>'
                    + text(mid, 112, name, size=13.5, fill=c['text'], weight=600, anchor='middle'))
    # Dashed spine between the layers.
    for (y1, *_), (y2, *_) in zip(QUANTUM_LAYERS, QUANTUM_LAYERS[1:]):
        path = f"M{axis - SKEW / 2:.1f},{y1 + FACE + DEPTH} V{y2}"
        body.append(f'<path d="{path}" stroke="{c["dim"]}" stroke-dasharray="3 4"/>')
    body.append(playhead(f"M{axis - SKEW / 2:.1f},{QUANTUM_LAYERS[0][0] + FACE} V{QUANTUM_LAYERS[-1][0] + FACE}",
                         0.18, 0.5, cycle, c['copper'], r=3.6))
    for y, title, detail, key in QUANTUM_LAYERS:
        body.append(_slab(y, title, detail, c[key], c))
    body.append(flash(f'<polygon points="{XRAY_X + SKEW},{QUANTUM_LAYERS[1][0]} {XRAY_X + XRAY_W + SKEW},{QUANTUM_LAYERS[1][0]} '
                      f'{XRAY_X + XRAY_W},{QUANTUM_LAYERS[1][0] + FACE} {XRAY_X},{QUANTUM_LAYERS[1][0] + FACE}" fill="{c["copper"]}"',
                      0.32, cycle, peak=0.16, width=0.12))
    # The check splits: an approved answer goes out, a rejected one is replaced.
    by = QUANTUM_LAYERS[-1][0] + FACE + DEPTH
    ox = axis - SKEW / 2
    out_y, out_w, out_h = 462, 210, 58
    left_x, right_x = XRAY_X, XRAY_X + XRAY_W - out_w
    for x, key, label, line1, line2, a in [(left_x, "green", "APPROVED", "The answer reaches", "the member", 0.6),
                                            (right_x, "amber", "REJECTED", "The member gets", "a safe reply instead", 0.72)]:
        tx = x + out_w / 2
        path = f"M{ox:.1f},{by} V{by + 30} H{tx:.1f} V{out_y}"
        body.append(f'<path d="{path}" fill="none" stroke="{c[key]}" stroke-opacity=".7" stroke-width="1.4"/>')
        body.append(playhead(path, a, a + 0.1, cycle, c[key], r=3.2))
        body.append(text(tx + (12 if x == left_x else -12), by + 24, label, size=10.5, fill=c[key], family='mono', weight=700,
                         anchor='start' if x == left_x else 'end', spacing=1.2))
        body.append(f'<rect x="{x}" y="{out_y}" width="{out_w}" height="{out_h}" rx="12" fill="{c["panel"]}" stroke="{c[key]}" stroke-width="1.4"/>'
                    + text(tx, out_y + 25, line1, size=14, fill=c['text'], weight=700, anchor='middle')
                    + text(tx, out_y + 43, line2, size=12.5, fill=c['soft'], anchor='middle'))
    # Supporting controls sit beside the request path, not in it.
    px, pw = 652, W - 652 - 32
    body.append(text(px, 76, "SUPPORTING CONTROLS", size=10.5, fill=c['dim'], family='mono', weight=700, spacing=1.6))
    for cy, title, detail in QUANTUM_CONTROLS:
        y = cy - 26
        body.append(f'<path d="M{XRAY_X + XRAY_W + SKEW + 8},{cy} H{px}" stroke="{c["dim"]}" stroke-opacity=".7" stroke-dasharray="2 4"/>'
                    f'<rect x="{px}" y="{y}" width="{pw}" height="52" rx="10" fill="{c["slate"]}" fill-opacity=".5" stroke="{c["line"]}"/>'
                    + text(px + 16, y + 22, title, size=13.5, fill=c['text'], weight=700)
                    + text(px + 16, y + 40, detail, size=12, fill=c['soft']))
    body.append(text(32, H - 16, "Controls sit beside the path a request takes, not inside it. Live in the iOS and Android apps.",
                     size=11, fill=c['dim'], family='mono'))
    desc = ("The engineering beneath the QUANTUM coach, a conceptual view of the live system. Apple Health, Garmin and other "
            "wearables feed an activity sync that counts every walk once. QUANTUM writes personal coaching from the member's "
            "own activity. An answer check reviews every answer before a member sees it. An approved answer reaches the member, "
            "and a rejected one is replaced by a safe reply. Beside the path sit three supporting controls: account linking "
            "that repairs a dropped wearable connection, an ops console that shows the team a sync problem first, and a release "
            "test gate that blocks an update that answers worse.")
    return svg_document(W, H, "The engineering beneath the QUANTUM coach", desc, theme, "\n".join(body))


# --------------------------------------------------------------------------
# Backstop: the real screen and the documented finding as one exhibit
# --------------------------------------------------------------------------

def _result_block(x: float, y: float, w: float, side: dict, calls: int, c: dict) -> str:
    color = c[side["status"]]
    track = w - 32 - 48
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="146" rx="12" fill="{c["panel"]}" stroke="{c["line"]}"/>',
           text(x + 16, y + 27, side["title"], size=10.5, fill=c['soft'], family='mono', weight=700, spacing=1.1)]
    verdict_w = len(side["verdict"]) * 7.4 + 18
    out.append(f'<rect x="{x + 16}" y="{y + 38}" width="{verdict_w:.1f}" height="21" rx="5" fill="{color}" fill-opacity=".14" '
               f'stroke="{color}" stroke-opacity=".55"/>'
               + text(x + 16 + verdict_w / 2, y + 52.5, side["verdict"], size=10.5, fill=color, family='mono', weight=700,
                      anchor='middle', spacing=1))
    for r, (label, count) in enumerate((("Before my fix", side["before"]), ("After my fix", side["after"]))):
        ry = y + 84 + r * 34
        bar = track * count / calls
        out.append(text(x + 16, ry, label, size=12.5, fill=c['text'] if r else c['soft'], weight=600 if r else 400)
                   + f'<rect x="{x + 16}" y="{ry + 7}" width="{track:.1f}" height="8" rx="4" fill="{c["line"]}" opacity=".7"/>'
                   + f'<rect x="{x + 16}" y="{ry + 7}" width="{bar:.1f}" height="8" rx="4" fill="{color if r else c["dim"]}"/>'
                   + text(x + w - 16, ry + 15, str(count), size=21, fill=color if r else c['soft'], weight=800, anchor='end'))
    return "".join(out)


def build_backstop_exhibit(theme: str) -> str:
    c = THEMES[theme]
    ex = next(e for e in EXHIBITS if e.slug == "backstop")
    f = BACKSTOP_FINDING
    W = 960
    body = [text(32, 44, f"EXHIBIT {ex.number}", size=11.5, fill=c['copper'], family='mono', weight=700, spacing=2.4),
            text(132, 44, ex.capability, size=11.5, fill=c['dim'], family='mono', spacing=2.2)]
    tag_w = len(ex.industry) * 8 + 26
    body.append(f'<rect x="{W - 32 - tag_w:.1f}" y="27" width="{tag_w:.1f}" height="24" rx="12" fill="none" stroke="{c["line"]}"/>'
                + text(W - 32 - tag_w / 2, 43.5, ex.industry, size=11, fill=c['soft'], family='mono', anchor='middle', spacing=1.4))
    body.append(text(30, 92, ex.title, size=36, fill=c['text'], weight=800, spacing=-1)
                + text(32, 124, "My best fix looked like a win, until it met calls it had never seen.", size=17, fill=c['soft']))
    uri, ratio = shot_uri(ex.shot, 900)
    frame, frame_h = browser_frame(32, 152, 560, uri, ratio, ex.host, c)
    body.append(f'<g class="rise" {delay(0.1)}>{frame}</g>')
    rx, rw = 616, W - 616 - 32
    body.append(f'<g class="rise" {delay(0.4)}>' + _result_block(rx, 152, rw, f["tuned"], f["calls"], c) + "</g>")
    body.append(f'<g class="rise" {delay(0.8)}>' + _result_block(rx, 310, rw, f["unseen"], f["calls"], c) + "</g>")
    dy = 468
    dh = 152 + frame_h - dy
    body.append(f'<g class="rise" {delay(1.2)}>'
                f'<rect x="{rx}" y="{dy}" width="{rw}" height="{dh:.1f}" rx="12" fill="{c["green"]}" fill-opacity=".08" stroke="{c["green"]}" stroke-opacity=".5"/>'
                f'<circle cx="{rx + 27}" cy="{dy + dh / 2:.1f}" r="10" fill="none" stroke="{c["green"]}" stroke-width="1.6"/>'
                f'<path d="M{rx + 22} {dy + dh / 2:.1f}l3.4 3.4 6 -6.6" fill="none" stroke="{c["green"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
                + text(rx + 48, dy + dh / 2 - 3, "Neither prompt ships.", size=15, fill=c['text'], weight=700)
                + text(rx + 48, dy + dh / 2 + 15, "Kept as a regression test.", size=12.5, fill=c['soft'])
                + "</g>")
    H = 152 + frame_h + 46
    body.append(text(32, H - 18, f"Wrong judgments out of {f['calls']} synthetic insurance calls, from the held out check documented in the repo.",
                     size=11, fill=c['dim'], family='mono'))
    t, u = f["tuned"], f["unseen"]
    desc = (f"Backstop, AI evaluation and change control for insurance. My best fix looked like a win, until it met calls it "
            f"had never seen. A real screenshot of the compare runs screen beside the documented result. On the {f['calls']} "
            f"calls I tuned it on, wrong judgments fell from {t['before']} to {t['after']}, so it looked better. On {f['calls']} "
            f"calls it had never seen, they rose from {u['before']} to {u['after']}, so it got worse. Neither prompt ships, "
            "and the result is kept as a regression test.")
    return svg_document(W, int(H), "Exhibit 01: Backstop", desc, theme, "\n".join(body))


# --------------------------------------------------------------------------
# What I chose not to ship: ideas that looked promising and failed a test
# --------------------------------------------------------------------------

# (project, verdict, verdict colour, the idea, the test it failed, what I did instead)
REJECTED = [
    ("BACKSTOP", "NOT SHIPPED", "red", "My own prompt fix",
     ("Better on the calls I tuned it on,", "worse on 60 calls it had never seen"),
     ("Held both prompts back, and kept", "the fix as a regression test")),
    ("VERITY", "TURNED DOWN", "amber", "Fuzzy quote matching",
     ("One quote that was almost right", "had a changed number in it"),
     ("Every letter and digit of a quote", "still has to match")),
    ("VERITY", "OFF BY DEFAULT", "amber", "Hybrid search",
     ("Found the right section more often,", "but broke an answer that worked"),
     ("Kept it behind a setting,", "off by default")),
    ("REVENUE SIGNAL", "LEFT OUT", "ice", "AI in the product",
     ("Every AI idea failed one test: was", "the product worse without it?"),
     ("Shipped it with no AI at all,", "on purpose")),
]


def build_rejected(theme: str) -> str:
    c = THEMES[theme]
    W = 960
    row_h, gap, top = 78, 12, 98
    H = top + len(REJECTED) * (row_h + gap) + 34
    col_test, col_instead = 334, 640
    body = [text(32, 40, "WHAT I CHOSE NOT TO SHIP", size=11.5, fill=c['copper'], family='mono', weight=700, spacing=2.4),
            text(W - 32, 40, "IDEAS THAT LOOKED PROMISING, THEN FAILED A TEST", size=11, fill=c['dim'], family='mono',
                 anchor='end', spacing=1.8)]
    for x, label in [(48, "THE IDEA"), (col_test, "THE TEST IT FAILED"), (col_instead + 34, "WHAT I DID INSTEAD")]:
        body.append(text(x, 82, label, size=10.5, fill=c['dim'], family='mono', weight=700, spacing=1.4))
    for i, (project, verdict, key, idea, failed, instead) in enumerate(REJECTED):
        y = top + i * (row_h + gap)
        color = c[key]
        mid = y + row_h / 2
        body.append(f'<rect x="32" y="{y}" width="{W - 64}" height="{row_h}" rx="12" fill="{c["panel"]}" stroke="{c["line"]}"/>')
        # The idea, struck through, with its project and verdict above it.
        body.append(text(48, y + 26, project, size=10.5, fill=c['soft'], family='mono', weight=700, spacing=1.2))
        tag_x = 48 + len(project) * 7.6 + 12
        tag_w = len(verdict) * 7 + 16
        body.append(f'<rect x="{tag_x:.1f}" y="{y + 13}" width="{tag_w:.1f}" height="18" rx="4" fill="{color}" fill-opacity=".14" '
                    f'stroke="{color}" stroke-opacity=".55"/>'
                    + text(tag_x + tag_w / 2, y + 26, verdict, size=9.5, fill=color, family='mono', weight=700, anchor='middle', spacing=0.8))
        idea_w = _font(18, bold=True).getlength(idea)  # measured, so the strike ends with the word
        body.append(text(48, y + 56, idea, size=18, fill=c['text'], weight=700)
                    + f'<line x1="46" x2="{50 + idea_w:.1f}" y1="{y + 50}" y2="{y + 50}" stroke="{c["red"]}" stroke-width="2" stroke-opacity=".75"/>')
        # The evidence, then what replaced the idea.
        body.append(text(col_test, mid - 4, failed[0], size=14.5, fill=c['soft'])
                    + text(col_test, mid + 16, failed[1], size=14.5, fill=c['soft']))
        body.append(f'<path d="M{col_instead - 20} {mid}h14m-5 -5l5 5l-5 5" fill="none" stroke="{c["dim"]}" stroke-width="1.5" '
                    f'stroke-linecap="round" stroke-linejoin="round"/>')
        body.append(f'<circle cx="{col_instead + 12}" cy="{mid}" r="9" fill="{c["green"]}" fill-opacity=".12" stroke="{c["green"]}" stroke-width="1.4"/>'
                    f'<path d="M{col_instead + 7.5} {mid}l3 3 5.2 -5.6" fill="none" stroke="{c["green"]}" stroke-width="1.7" '
                    f'stroke-linecap="round" stroke-linejoin="round"/>'
                    + text(col_instead + 34, mid - 4, instead[0], size=14.5, fill=c['text'], weight=600)
                    + text(col_instead + 34, mid + 16, instead[1], size=14.5, fill=c['text'], weight=600))
    body.append(text(32, H - 16, "Each decision is written up in the project's own repo, with the evidence that settled it.",
                     size=11, fill=c['dim'], family='mono'))
    desc = ("What I chose not to ship, four ideas that looked promising and then failed a test. " +
            " ".join(f"{p.title()}, {idea.lower()}: {' '.join(f)} {verdict.capitalize()}. Instead: {' '.join(s)}."
                     for p, verdict, _, idea, f, s in REJECTED))
    return svg_document(W, H, "What I chose not to ship", desc, theme, "\n".join(body))


# --------------------------------------------------------------------------
# Where it started: the route from a library to production AI
# --------------------------------------------------------------------------

# (years, logo in assets/shots, colour key, place, role, what I built there)
ROUTE = [
    ("2023 TO 2025", "unt-logo", "green", "University of North Texas", "Outreach and Research Assistant",
     "Scrappy AI and 20+ workshops"),
    ("2025", "krowd-logo", "ice", "Krowd Guide", "Founding Software Engineer",
     "Live crowd intelligence at real venues"),
    ("2026 TO NOW", "mos-icon", "copper", "100 Miles of Summer", "Software Engineer, Full Stack AI",
     "The apps and the QUANTUM coach"),
]


def build_route(theme: str) -> str:
    c = THEMES[theme]
    W, H = 960, 256
    xs = [172, 480, 788]
    line_y = 104
    body = [text(32, 40, "THE ROUTE SO FAR", size=11.5, fill=c['copper'], family='mono', weight=700, spacing=2.4),
            text(W - 32, 40, "FROM A LIBRARY TO PRODUCTION AI", size=11, fill=c['dim'], family='mono', anchor='end', spacing=1.8)]
    # The road: research to startup is dashed, startup to now is solid and keeps going.
    body.append(f'<path d="M{xs[0]} {line_y}H{xs[1]}" stroke="{c["line"]}" stroke-width="2" stroke-dasharray="5 6"/>')
    body.append(f'<path d="M{xs[1]} {line_y}H{xs[2]}" stroke="{c["line"]}" stroke-width="2"/>')
    body.append(f'<path d="M{xs[2]} {line_y}H{W - 40}" stroke="{c["copper"]}" stroke-width="2" stroke-opacity=".5" stroke-dasharray="2 5"/>')
    body.append(playhead(f"M{xs[0]} {line_y}H{xs[2]}", 0.05, 0.6, 8.0, c['copper'], r=3.4))
    for i, (years, logo, key, place, role, built) in enumerate(ROUTE):
        x, color = xs[i], c[key]
        body.append(text(x, 72, years, size=12, fill=color, family='mono', weight=700, anchor='middle', spacing=1.6))
        if i == len(ROUTE) - 1:
            body.append(f'<circle class="pulse" cx="{x}" cy="{line_y}" r="34" fill="none" stroke="{color}" stroke-opacity=".45"/>')
        body.append(f'<circle cx="{x}" cy="{line_y}" r="25" fill="{c["bg"]}" stroke="{color}" stroke-width="1.6"/>'
                    + logo_tile(logo, x - 16, line_y - 16, 32, c))
        body.append(text(x, 163, place, size=19, fill=c['text'], weight=700, anchor='middle')
                    + text(x, 189, role, size=14, fill=c['soft'], anchor='middle')
                    + text(x, 213, built, size=14, fill=color, weight=600, anchor='middle'))
    desc = ("The route so far, from a library to production AI. " +
            " ".join(f"{years.capitalize()}: {place}, {role}. {built}." for years, _, _, place, role, built in ROUTE))
    return svg_document(W, H, "The route so far", desc, theme, "\n".join(body))


# --------------------------------------------------------------------------
# Industries I explore: all twelve products on one contact sheet
# --------------------------------------------------------------------------

# (screenshot in assets/shots, name, industry, what it does in a few words)
INDUSTRIES = [
    ("proof-layer", "Proof Layer", "SUBSCRIPTIONS", "No double charge after a crash"),
    ("threshold", "Threshold", "COMMERCE", "Guards who sees an offer"),
    ("canopyops", "CanopyOps", "UTILITIES", "Proves the trimming was done"),
    ("value-shift", "Value Shift", "ENGINEERING FIRMS", "Does a faster AI agent pay off"),
    ("isl", "ISL Performance Compiler", "INSURANCE SALES", "Checks coaching on real calls"),
    ("future-vision", "Future Vision", "FITNESS", "Where our app goes next"),
    ("daysheet", "Daysheet", "EQUINE", "A breeding farm's back office"),
    ("savy", "Savy Live Ops", "RESTAURANTS", "Only what the owner must decide"),
    ("first-scene", "First Scene", "DATING", "Declines when nothing fits"),
    ("fanflow", "FanFlow AI", "LIVE EVENTS", "From ticket to arrival plan"),
    ("nexuswatch", "NexusWatch", "SALES TAX", "Flags states close to owing tax"),
    ("move-relay-theater", "Failure Theater", "HOME SERVICES", "Launch the attacks yourself"),
]
TILE_ACCENTS = ["copper", "ice", "green"]


def build_industries(theme: str) -> str:
    c = THEMES[theme]
    W, cols, gap = 960, 4, 16
    tile_w = (W - 64 - gap * (cols - 1)) / cols
    shot_h = round(tile_w * 0.5625)
    tile_h = shot_h + 74
    top = 64
    rows = -(-len(INDUSTRIES) // cols)
    H = top + rows * (tile_h + gap) + 26
    body = [text(32, 40, "12 PRODUCTS, 12 INDUSTRIES I WANTED TO UNDERSTAND", size=11.5, fill=c['copper'], family='mono',
                 weight=700, spacing=2.2),
            text(W - 32, 40, "EVERY ONE LIVE, CHECKED EACH MORNING", size=11, fill=c['dim'], family='mono', anchor='end', spacing=1.6)]
    for i, (stem, name, industry, line) in enumerate(INDUSTRIES):
        col, row = i % cols, i // cols
        x = 32 + col * (tile_w + gap)
        y = top + row * (tile_h + gap)
        accent = c[TILE_ACCENTS[row % len(TILE_ACCENTS)]]
        uri, _ = shot_uri(stem, 440, crop_height_ratio=0.5625)
        clip = f"tile{i}"
        body.append(f'<rect x="{x + 3:.1f}" y="{y + 6}" width="{tile_w:.1f}" height="{tile_h}" rx="12" fill="#000" opacity="{c["shadow"] * 0.6:.2f}"/>'
                    f'<rect x="{x:.1f}" y="{y}" width="{tile_w:.1f}" height="{tile_h}" rx="12" fill="{c["panel"]}"/>'
                    f'<clipPath id="{clip}"><rect x="{x:.1f}" y="{y}" width="{tile_w:.1f}" height="{shot_h}" rx="12"/>'
                    f'<rect x="{x:.1f}" y="{y + 12}" width="{tile_w:.1f}" height="{shot_h - 12}"/></clipPath>'
                    f'<image x="{x:.1f}" y="{y}" width="{tile_w:.1f}" height="{shot_h}" preserveAspectRatio="xMidYMin slice" '
                    f'href="{uri}" xlink:href="{uri}" clip-path="url(#{clip})"/>'
                    f'<line x1="{x:.1f}" x2="{x + tile_w:.1f}" y1="{y + shot_h}" y2="{y + shot_h}" stroke="{accent}" stroke-width="2"/>'
                    f'<rect x="{x:.1f}" y="{y}" width="{tile_w:.1f}" height="{tile_h}" rx="12" fill="none" stroke="{c["line"]}"/>'
                    + text(x + 14, y + shot_h + 22, industry, size=10, fill=accent, family='mono', weight=700, spacing=1.2)
                    + text(x + 14, y + shot_h + 43, name, size=14.5 if len(name) > 18 else 15.5, fill=c['text'], weight=700)
                    + text(x + 14, y + shot_h + 62, line, size=12, fill=c['soft']))
    desc = ("12 products, 12 industries I wanted to understand, each one live and checked every morning. " +
            " ".join(f"{name}, {industry.lower()}: {line.lower()}." for _, name, industry, line in INDUSTRIES))
    return svg_document(W, H, "12 products, 12 industries I wanted to understand", desc, theme, "\n".join(body))


def main() -> None:
    builders = {"capabilities": build_capabilities, "quantum-map": build_quantum_map,
                "quantum-xray": build_quantum_xray, "backstop-exhibit": build_backstop_exhibit,
                "rejected": build_rejected, "route": build_route, "industries": build_industries}
    for name, build in builders.items():
        for theme in THEMES:
            svg = build(theme)
            desc = svg.split("<desc", 1)[1].split("</desc>", 1)[0]
            if ";" in desc:
                raise ValueError(f"{name}-{theme}: description contains a semicolon")
            (ASSETS / f"{name}-{theme}.svg").write_text(svg, encoding="utf-8")
    print(f"Wrote {len(builders) * len(THEMES)} story visuals")


if __name__ == "__main__":
    main()
