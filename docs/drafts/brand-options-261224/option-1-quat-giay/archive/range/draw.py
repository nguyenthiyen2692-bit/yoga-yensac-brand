"""Draws the merchandise range and the four new objects. 1 unit = 1 mm unless a group is scaled.
Run: PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<design-os-brand>/src <design-os-brand>/.venv/bin/python draw.py
Reads the real mark/ and fan/ files of the brand folder. Writes only beside this script."""
import math, re, subprocess, sys
from functools import lru_cache
from pathlib import Path
from design_os_brand import typeface

OUT = Path(__file__).resolve().parent
Y = Path(__file__).resolve().parents[1]
INK, SON, PAPER, MIST = "#1c232b", "#c8402b", "#fbf8f2", "#b9cfc6"
MIST_D, MIST_L, SHADE, INK_L = "#9db8ad", "#d5e2dc", "#e6e0d3", "#2b343e"
BAMBOO, DARK, LINE, CORD = "#d3b585", "#b08e5c", "#8f7046", "#b3261e"      # as in source/picture_fan.py
BOLD, TEXT = Y / "fonts/CrimsonPro-Bold.ttf", Y / "fonts/BeVietnamPro-Medium.ttf"
f = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
P = lambda q: " ".join(f"{f(x)},{f(y)}" for x, y in q)
at = lambda r, a, x=0, y=0: (x + r * math.cos(math.radians(a)), y - r * math.sin(math.radians(a)))
body = lambda p: re.search(r"<svg[^>]*>(.*)</svg>", (Y / p).read_text(encoding="utf-8"), re.S).group(1).replace(' id="', ' data-id="')
box = lambda p: [float(v) for v in re.search(r'viewBox="([^"]+)"', (Y / p).read_text(encoding="utf-8")).group(1).split()]

# ------------------------------------------------------------ page, text, marks
class Page:
    def __init__(s): s.defs, s.out, s.n, s.have = [], [], 0, set()
    def add(s, *t): s.out += t
    def once(s, key, t):
        if key not in s.have: s.have.add(key); s.defs.append(t)
    def clip(s, shape):
        s.n += 1; s.defs.append(f'<clipPath id="c{s.n}">{shape}</clipPath>'); return f'url(#c{s.n})'
    def save(s, name, w, h, px, ground):
        s.defs.append('<filter id="soft" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="6"/></filter>'
                      '<filter id="near" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2"/></filter>')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}">'
               f'<defs>{"".join(s.defs)}</defs>{ground}{"".join(s.out)}</svg>')
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
        subprocess.run(["rsvg-convert", "-w", str(px), str(OUT / f"{name}.svg"), "-o", str(OUT / f"{name}.png")], check=True)

@lru_cache(None)
def line(t, size, face): return typeface.outline(face, t, size)
def text(x, y, t, size, face=TEXT, fill=INK, anchor="start", turn=0, k=1):
    l = line(t, size, face); dx = {"start": 0, "middle": -l.width / 2, "end": -l.width}[anchor]
    return f'<g transform="translate({f(x)} {f(y)}) rotate({turn}) translate({f(dx)} 0)"><path d="{l.d}" fill="{fill}"/></g>'
def lines(x, y, rows, size, lead=1.42, **k): return "".join(text(x, y + i * size * lead, r, size, **k) for i, r in enumerate(rows))
def mark(file, x, y, w, turn=0, recolour=None):
    a, b, bw, bh = box(file); art = body(file)
    for old, new in (recolour or {}).items(): art = art.replace(old, new)
    return f'<g transform="translate({f(x)} {f(y)}) rotate({turn}) scale({w / bw:.5f})">{art}</g>'
def seal(cx, cy, w, turn=0, under=PAPER):
    """The real seal, centred. Its letters are holes, so a light patch lies under them."""
    a, b, bw, bh = box("mark/seal.svg"); k = w / bw
    return (f'<g transform="translate({f(cx)} {f(cy)}) rotate({turn}) scale({k:.5f}) translate({-bw/2} {-bh/2})">'
            f'<rect x="3" y="5.6" width="18.4" height="13.2" fill="{under}"/>{body("mark/seal.svg")}</g>')
def dim(x1, y1, x2, y2, t, size, off=0, side=1, tick=5, w=.8):
    a = math.atan2(y2 - y1, x2 - x1); nx, ny = -math.sin(a) * side, math.cos(a) * side
    x1, y1, x2, y2 = x1 + nx * off, y1 + ny * off, x2 + nx * off, y2 + ny * off
    d = "".join(f"M{f(x - nx * tick)} {f(y - ny * tick)}L{f(x + nx * tick)} {f(y + ny * tick)}" for x, y in ((x1, y1), (x2, y2)))
    turn = math.degrees(a); turn = turn - 180 if turn > 90 else turn + 180 if turn < -90 else turn
    gap = size * (1.35 if side > 0 else .55)
    return (f'<path d="M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}{d}" stroke="{INK}" stroke-width="{w}" fill="none"/>'
            + text((x1 + x2) / 2 + nx * gap, (y1 + y2) / 2 + ny * gap, t, size, anchor="middle", turn=f(turn)))
def shadow(q, dx=3, dy=7, o=.30, key="soft"):
    return f'<polygon points="{P([(x + dx, y + dy) for x, y in q])}" fill="#40321d" opacity="{o}" filter="url(#{key})"/>'

# ------------------------------------------------------------ the brush: real sweeps, bent to each object
def rings(file):
    d = " ".join(re.findall(r'd="([^"]*)"', (Y / file).read_text(encoding="utf-8")))
    return [[(float(a), float(b)) for a, b in re.findall(r"(-?[\d.]+) (-?[\d.]+)", r)] for r in d.split("M")[1:]]
def bend(rs, place, step=6):
    out = []
    for r in rs:
        q = []
        for (x, y), (u, v) in zip(r, r[1:] + r[:1]):
            n = max(1, int(math.hypot(u - x, v - y) / step))
            q += [place(x + (u - x) * k / n, y + (v - y) * k / n) for k in range(n)]
        out.append("M" + "L".join(f"{f(a)} {f(b)}" for a, b in q) + "Z")
    return "".join(out)
LEAF = rings("fan/leaf.svg")                                    # pivot 210.76,220; radius 100..190; 22..144 degrees
SLEEVE = [max(rings("fan/sleeve.svg"), key=len)]                # 98 wide; ink at y 220, dry at y 7..100; the seal windows left out
def polar(place):                                              # leaf sweep as (radius share 0..1, degrees)
    def go(x, y):
        x, y = x - 210.76, 220 - y
        return place((math.hypot(x, y) - 100) / 90, math.degrees(math.atan2(y, x)))
    return bend(LEAF, go, 3)
def straight(place, step=4):                                   # sleeve sweep as (across 0..1, dryness 0 = wet .. 1 = stop)
    return bend(SLEEVE, lambda x, y: place(x / 98, (220 - y) / 213.3), step)

# ------------------------------------------------------------ 1 fan and sleeve, from the print artwork (after source/picture_fan.py)
PX, PY, R0, R1, N, T = 210.76, 220, 90, 200, 29, 5
FIRST, SHUT = 90 - N * T / 2, 4.5
def strip(x, y, angle, low, high, near, far, fill, edge=LINE):
    q = [(low, -near / 2), (high, -far / 2), (high, far / 2), (low, near / 2)]
    return f'<g transform="translate({x} {y}) rotate({f(-angle)})"><polygon points="{P(q)}" fill="{fill}" stroke="{edge}" stroke-width=".25"/></g>'
def head(x, y, r=5): return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{BAMBOO}" stroke="{LINE}" stroke-width=".25"/>'
                             f'<circle cx="{x}" cy="{y}" r="2" fill="#5b4a34"/>')
def cord(d, end):
    x, y = end; tail = "".join(f'<path d="M{x+k*.8:.2f} {y+3} q{k*.5:.2f} 9 {k*1.1:.2f} {17+(k%2)*1.4}" stroke="{CORD}" stroke-width=".8" fill="none"/>' for k in range(-3, 4))
    return f'<path d="{d}" stroke="{CORD}" stroke-width="1.3" fill="none" stroke-linecap="round"/>{tail}<rect x="{x-2.6}" y="{y-2.4}" width="5.2" height="6.4" rx="2" fill="{CORD}"/>'
def fan(pg, x, y):
    pg.once("leafart", f'<g id="leafart">{body("fan/leaf-artwork.svg")}</g>'); first, parts = 90 - N * SHUT / 2, []
    under = "".join(strip(x, y, first + SHUT * (2 * k + .5), -4, 100, 3.2, 5.2, BAMBOO if k % 2 else "#cbaa77") for k in range(1, 14))
    for k in range(N):
        a, b = FIRST + T * k, FIRST + T * (k + 1); arc = [at(R1, a - .06, PX, PY), at(R1, b + .06, PX, PY), at(R0, b + .06, PX, PY), at(R0, a - .06, PX, PY)]
        c, turn = pg.clip(f'<polygon points="{P(arc)}"/>'), (a + T / 2) - (first + SHUT * (k + .5))
        shade = f'<polygon points="{P(arc)}" fill="{"#3a2c1a" if k % 2 else "#fff"}" opacity="{.11 if k % 2 else .03}"/>'
        parts.append((k % 2, f'<g transform="translate({x} {y}) rotate({turn:.3f}) translate({-PX} {-PY})"><g clip-path="{c}"><use xlink:href="#leafart"/>{shade}</g></g>'))
    low, high = first - 1.2, first + N * SHUT + 1.2
    ring = [at(203, low + (high - low) * n / 40, x, y) for n in range(41)] + [at(88, high - (high - low) * n / 40, x, y) for n in range(41)]
    pg.add(shadow(ring), under, "".join(p for _, p in sorted(parts, key=lambda q: -q[0])),
           strip(x, y, low, -5, 203, 7, 12, BAMBOO), strip(x, y, high, -5, 203, 7, 12, BAMBOO),
           cord(f"M{x} {y} C{x-14} {y+22} {x-4} {y+34} {x+6} {y+40}", (x + 6, y + 42)), head(x, y, 5.4))
def sleeve(pg, x, y, out_by=62):
    c = pg.clip('<rect x="52.5" y="20" width="26.5" height="216"/>'); m = x + 13.25
    pg.add(shadow([(x, y), (x + 26.5, y), (x + 26.5, y + 216), (x, y + 216)], 3, 6),
           f'<polygon points="{P([(m-6.4, y-out_by), (m+6.4, y-out_by), (m+9.8, y+14), (m-9.8, y+14)])}" fill="{DARK}" stroke="{LINE}" stroke-width=".25"/>',
           f'<polygon points="{P([(m-3.8, y-out_by-3), (m+3.8, y-out_by-3), (m+6.4, y+14), (m-6.4, y+14)])}" fill="{BAMBOO}" stroke="{LINE}" stroke-width=".25"/>',
           cord(f"M{m} {y-out_by+1} C{m+16} {y-out_by-14} {m+24} {y-out_by+6} {m+23} {y-out_by+20}", (m + 23, y - out_by + 22)), head(m, y - out_by, 6.4),
           f'<g transform="translate({x-52.5} {y-20})"><g clip-path="{c}">{body("fan/sleeve-artwork.svg")}</g></g>')

# ------------------------------------------------------------ 2 letter that folds into a fan
def letter_fan(pg, cx, cy, spread=172, ro=126.5):
    n, st, h = 28, spread / 28, 90 - spread / 2
    ang = lambda i: h + st * i
    o = [at(ro, ang(i), cx, cy) for i in range(n + 1)]
    foot = [(cx - 9, cy + 23), (cx + 9, cy + 23), (cx + 2.5, cy), (cx - 2.5, cy)]
    pg.add(shadow(o + [(cx, cy)], 2, 5), f'<polygon points="{P(foot)}" fill="{SHADE}"/>' + "".join(f'<path d="M{f(cx+k*.5)} {cy} L{f(cx+k*2.4)} {cy+23}" stroke="#b9ad97" stroke-width=".4"/>' for k in range(-3, 4)),
           f'<polygon points="{P(o + [(cx, cy)])}" fill="{PAPER}"/>')
    pg.add("".join(f'<polygon points="{P([(cx, cy), o[i], o[i+1]])}" fill="#3a2c1a" opacity=".10"/>' for i in range(1, n, 2)))
    d = polar(lambda r, a: at(48 + 62 * r, ang((a - FIRST) / T), cx, cy))
    pg.add(f'<path d="{d}" fill="{INK}"/>')
    pg.add("".join(f'<path d="M{cx} {cy}L{f(o[i][0])} {f(o[i][1])}" stroke="#a99b84" stroke-width=".25"/>' for i in range(1, n)))
    pg.add(f'<path d="M{cx-4} {cy+1} h8 M{cx-4} {cy+3} h8 M{cx-4} {cy+5} h8" stroke="{CORD}" stroke-width="1.5" stroke-linecap="round"/><path d="M{cx+4} {cy+3} q14 4 12 20" stroke="{CORD}" stroke-width="1.2" fill="none" stroke-linecap="round"/>')
def envelope(pg, x, y, w=162, h=114):
    pg.add(shadow([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], 2, 5), f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1" fill="{MIST}"/>',
           f'<polygon points="{P([(x, y), (x + w, y), (x + w / 2, y + 66)])}" fill="#a9c2b7"/><path d="M{x} {y}L{x+w/2} {y+66}L{x+w} {y}" fill="none" stroke="#8aa69a" stroke-width=".6"/>', seal(x + w / 2, y + 62, 18))

# ------------------------------------------------------------ 3 box that stands the phone
D = (.42, -.30)                                                # one mm of depth on the page
def dp(x, y, z=0): return x + D[0] * z, y + D[1] * z
def phone_box(pg, x, y, w=236, h=96, z=48, screen=True):
    """x,y: front bottom left corner of the standing box. The lid lies in front, towards us."""
    lid = [dp(x, y), dp(x + w, y), dp(x + w, y, -96), dp(x, y, -96)]
    pg.add(shadow([lid[3], lid[2], lid[1], dp(x + w, y, z), dp(x, y, z)], 4, 8, .34))
    pg.add(f'<polygon points="{P([(x, y-h), (x+w, y-h), dp(x+w, y-h, z), dp(x, y-h, z)])}" fill="{MIST_L}"/>',
           f'<polygon points="{P([(x+w, y), (x+w, y-h), dp(x+w, y-h, z), dp(x+w, y, z)])}" fill="{MIST_D}"/>',
           f'<rect x="{x}" y="{y-h}" width="{w}" height="{h}" fill="{MIST}"/>', f'<polygon points="{P(lid)}" fill="{PAPER}"/>',
           f'<path d="M{x} {y}h{w}" stroke="#8aa69a" stroke-width=".8"/>')
    for d in (8, 22, 36):                                      # three rows of tabs; the middle row stands
        for t in (14, 128):
            a, b = dp(x + t, y, -d), dp(x + t + 58, y, -d)
            if d != 22: pg.add(f'<polygon points="{P([a, b, dp(x+t+58, y, -d-10), dp(x+t, y, -d-10)])}" fill="none" stroke="#a99b84" stroke-width=".5" stroke-dasharray="2.4 1.6"/>')
    pg.add(lines(x + 13, y - 62, ["Lùi lại tới khi", "thấy trọn người"], 10.5))
    q0, lean = dp(x + 121, y, -20), 17                         # phone 72 x 150, leaning on the box edge
    ph = [(q0[0], q0[1]), (q0[0] + 72, q0[1]), (q0[0] + 72 + lean, q0[1] - 147), (q0[0] + lean, q0[1] - 147)]
    m = f'matrix(1 0 {-lean/147:.4f} 1 {q0[0]+lean:.2f} {q0[1]-147:.2f})'
    pg.add(shadow(ph, 4, 3, .30, "near"), f'<g transform="{m}"><rect width="72" height="147" rx="8.5" fill="{INK}"/><rect x="3" y="3" width="66" height="141" rx="6" fill="{PAPER}"/>')
    for i in range(6):
        a, b = 6 + (i % 2) * 31, 17 + (i // 2) * 37
        pg.add(f'<rect x="{a}" y="{b}" width="29" height="35" rx="2" fill="{MIST_L}"/><circle cx="{a+14.5}" cy="{b+14}" r="5" fill="{INK if i == 0 else MIST_D}"/><path d="M{a+4.5} {b+35}c0-10 4-14 10-14s10 4 10 14z" fill="{INK if i == 0 else MIST_D}"/>')
    pg.add('</g>')
    for t in (14, 128):
        a, b = dp(x + t, y, -22), dp(x + t + 58, y, -22)
        pg.add(f'<polygon points="{P([a, b, (b[0], b[1]-10), (a[0], a[1]-10)])}" fill="{SHADE}" stroke="{INK}" stroke-width=".6"/>')

# ------------------------------------------------------------ the shared red part: an ink elastic loop that carries the seal
def loop(cx, cy, across, turn=0, band=25, label=22, k=1, up=0):
    """Loop seen from the front. `across` is the width of what it holds; the band runs across it."""
    a = across / 2 + 1.4
    return (f'<g transform="translate({f(cx)} {f(cy)}) rotate({f(turn)}) scale({k})"><rect x="{-band/2}" y="{f(-a+1.2)}" width="{band}" height="{f(2*a)}" rx="1.6" fill="#40321d" opacity=".35" filter="url(#near)"/>'
            f'<rect x="{-band/2}" y="{f(-a)}" width="{band}" height="{f(2*a)}" rx="1.6" fill="{INK_L}"/>'
            + "".join(f'<path d="M{f(-band/2+2.5*j)} {f(-a+.6)}V{f(a-.6)}" stroke="#fff" stroke-opacity=".07" stroke-width=".7"/>' for j in range(1, 10)) + seal(0, 0, label, up) + '</g>')

# ------------------------------------------------------------ 4 strap
LONG, WIDE = 2440, 38
WET, STOP = 1900, 2345                                         # the stroke is full to 1900 mm and stops at 2345 mm
def wet(v): return v / .56 * WET if v < .56 else WET + (v - .56) / .44 * (STOP - WET)
@lru_cache(None)
def strap_stroke(crop=(14, 58), ink=.4, gap=.8):
    """The sweep in strap millimetres, cut to fewer hairs and cleaned until ink >= .4 mm and gaps >= .8 mm (a cotton printer's limit is .35 and .70)."""
    from shapely.geometry import Polygon, box as rect
    from shapely.ops import unary_union
    a, b = crop; g = Polygon()
    for r in SLEEVE:
        q = [((wet((220 - y) / 213.3)), ((x - a) / (b - a) - .5) * (WIDE - 3)) for x, y in r]; g = g.symmetric_difference(Polygon(q).buffer(0))
    g = g.intersection(rect(-5, -(WIDE - 3) / 2, STOP, (WIDE - 3) / 2))
    g = g.buffer(gap / 2, join_style=2).buffer(-gap / 2, join_style=2); g = g.buffer(-ink / 2, join_style=2).buffer(ink / 2, join_style=2)
    out = []
    for p in getattr(g, "geoms", [g]):
        if p.area > 3: out += [list(p.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in p.interiors if Polygon(i).area > 3]
    return out
def strap_art(place): return bend(strap_stroke(), place, 6)
def weave(q, edge="#cfc6b4"): return f'<polygon points="{P(q)}" fill="{PAPER}" stroke="{edge}" stroke-width=".5"/>'
def strap_roll(pg, cx, cy, tail=330, at_ring=2352):
    """Rolled strap seen from above; its end makes a quarter turn and lies face up."""
    ro, ri, turns = 47, 9, 12; q0 = (cx, cy + ro)
    curve = lambda s: (q0[0] + s, q0[1] + 16 * math.sin(s / tail * 2.4) - 2)     # s from the roll outwards
    def frame(s):
        (x, y), (u, v) = curve(s - 1), curve(s + 1); d = math.hypot(u - x, v - y); return curve(s), (-(v - y) / d, (u - x) / d)
    def half(s): t = min(1, max(0, (s - 8) / 62)); return (3.2 + (WIDE - 3.2) * t * t * (3 - 2 * t)) / 2
    ss = [tail * k / 90 for k in range(91)]
    up = [(p[0] - n[0] * half(s), p[1] - n[1] * half(s)) for s in ss for p, n in [frame(s)]]
    dn = [(p[0] + n[0] * half(s), p[1] + n[1] * half(s)) for s in ss for p, n in [frame(s)]]
    pg.add(shadow(up + dn[::-1], 2, 4), f'<circle cx="{cx+3}" cy="{cy+7}" r="{ro}" fill="#40321d" opacity=".34" filter="url(#soft)"/>')
    pg.add(weave(up + dn[::-1])); c = pg.clip(f'<polygon points="{P(up + dn[::-1])}"/>')
    def place(s, v):
        z = s - (LONG - tail)
        if z < 0: z = max(z, -5) * .0
        p, n = frame(min(z, tail)); w = half(min(z, tail)) * 2 / WIDE; return p[0] + n[0] * v * w, p[1] + n[1] * v * w
    pg.add(f'<g clip-path="{c}"><path d="{strap_art(place)}" fill="{INK}" fill-rule="evenodd"/><polygon points="{P([(q0[0]+20, q0[1]-8), (q0[0]+52, q0[1]-24), (q0[0]+58, q0[1]+30), (q0[0]+30, q0[1]+16)])}" fill="#000" opacity=".10" filter="url(#near)"/></g>')
    pg.add(f'<circle cx="{cx}" cy="{cy}" r="{ro+1.6}" fill="{PAPER}"/><circle cx="{cx}" cy="{cy}" r="{ro+.4}" fill="{INK}"/><circle cx="{cx}" cy="{cy}" r="{ri-1}" fill="#cfc5b2"/>')
    pts = [at(ri + (ro - ri) * k / 700, 90 - 360 * turns * k / 700 - 180, cx, cy) for k in range(701)]
    pg.add(f'<polyline points="{P(pts)}" fill="none" stroke="#5d6873" stroke-width=".7"/>')
    p, n = frame(at_ring - (LONG - tail)); pg.add(loop(p[0], p[1], WIDE, math.degrees(math.atan2(-n[0], n[1]))))

# ------------------------------------------------------------ 5 cards on one rivet
CARDS, CL, NEAR, FAR, STEP = 10, 170, 38, 54, 13
def card_shape(r=3):
    a, b = NEAR / 2, FAR / 2                                   # along x from the rivet; rivet 11 mm from the near end
    return (f'M{-11+8} {-a}L{CL-11-r} {-b}Q{CL-11} {-b} {CL-11} {-b+r}L{CL-11} {b-r}Q{CL-11} {b} {CL-11-r} {b}L{-11+8} {a}Q{-11} {a} -11 {a-8}L-11 {-a+8}Q-11 {-a} -3 {-a}Z')
def cards(pg, x, y, open_n, first=62, ring=True, face=None):
    """Rivet at x,y. The shut pack lies on top at the left; `open_n` cards show behind it to the right."""
    cl = pg.clip(f'<path d="{card_shape()}"/>'); n_shut = CARDS - open_n; total = CARDS
    lay = [(i, first + STEP * i) for i in range(open_n)]       # i = 0 is the wet end
    pack = first + STEP * open_n if open_n else first
    def art(i, a):
        def place(u, v):                                       # the stroke runs over the open deck; card i keeps its own part
            ang = -STEP * .55 + (v / .56 * 2.2 if v < .56 else 2.2 + (v - .56) / .44 * 5.2) * STEP - i * STEP; r = 78 + 66 * u
            return at(r, ang)
        return f'<path d="{straight(place, 2)}" fill="{INK}"/>'
    def one(i, a, lift=0, plain=False):
        g = f'<g transform="translate({x} {y}) rotate({f(-a)})">'
        s = f'<path d="{card_shape()}" transform="translate(1.2 1.6)" fill="#40321d" opacity=".30" filter="url(#near)"/>'
        return g + s + f'<path d="{card_shape()}" fill="{PAPER}" stroke="#c9bfac" stroke-width=".4"/><g clip-path="{cl}">{art(i, a)}</g></g>'
    pg.add("".join(one(i, a) for i, a in lay))
    for k in range(4, 0, -1): pg.add(f'<g transform="translate({f(x-.5*k)} {f(y+.7*k)}) rotate({f(-pack)})"><path d="{card_shape()}" fill="{SHADE}" stroke="#b9ad97" stroke-width=".35"/></g>')
    pg.add(one(CARDS - 1, pack))
    if ring:
        w = NEAR + (FAR - NEAR) * 62 / CL; cx, cy = at(52, pack, x, y); pg.add(loop(cx, cy, w, -pack, up=90))
    pg.add(f'<circle cx="{x}" cy="{y}" r="4.6" fill="{INK}"/><circle cx="{x}" cy="{y}" r="4.6" fill="none" stroke="#56616c" stroke-width=".5"/><path d="M{x-2.6} {y}h5.2" stroke="#8a949d" stroke-width=".9"/>')
    return pack

# ------------------------------------------------------------ 6 pillow of four leaves, spine at the left, front = short end
LW, LH, LD = 180, 60, 300
DS = (.34, -.235)
def ds(x, y, z=LD): return x + DS[0] * z, y + DS[1] * z
def puff(pg):
    pg.once("puff", '<linearGradient id="puff" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".26"/><stop offset=".3" stop-color="#fff" stop-opacity=".04"/><stop offset=".62" stop-color="#2a1d08" stop-opacity=".03"/><stop offset="1" stop-color="#2a1d08" stop-opacity=".34"/></linearGradient>'
            '<linearGradient id="topl" x1="0" y1="1" x2=".5" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".5"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#2a1d08" stop-opacity=".12"/></linearGradient>')
def leaf_front(x, y, w=LW, h=LH):
    """Short end of one leaf: a stuffed box cushion, fuller in the middle than at its seams."""
    return (f'M{x+5} {y-3}Q{x+w/2} {y+2.5} {x+w-5} {y-3}Q{x+w-1} {y-4} {x+w-1} {y-9}Q{x+w+4.5} {y-h/2} {x+w-1} {y-h+9}Q{x+w-1} {y-h+4} {x+w-5} {y-h+3}'
            f'Q{x+w/2} {y-h-2.5} {x+5} {y-h+3}Q{x+1} {y-h+4} {x+1} {y-h+9}Q{x-4.5} {y-h/2} {x+1} {y-9}Q{x+1} {y-4} {x+5} {y-3}Z')
def leaf_block(pg, x, y, art="", top=True, flip=False):
    """One leaf; x,y = front bottom left."""
    w, h = LW, LH; a, b, c, d = (x + w - 3, y - h + 4), (x + w - 3, y - 4), ds(x + w - 3, y - h + 4), ds(x + w - 3, y - 4)
    m = ds(x + w + 5, y - h / 2)
    side = f'M{f(a[0])} {f(a[1])}L{f(c[0])} {f(c[1])}Q{f(m[0]+3)} {f(m[1])} {f(d[0])} {f(d[1])}L{f(b[0])} {f(b[1])}Z'
    pg.add(f'<path d="{side}" fill="#efe9dc"/><path d="{side}" fill="url(#puff)"/><path d="{side}" fill="none" stroke="#a99b84" stroke-width=".7"/>')
    if top:
        p, q = ds(x + 5, y - h + 3), ds(x + w - 5, y - h + 3); n = ds(x + w / 2, y - h - 5); g = ds(x + w + 2, y - h - 1, LD / 2)
        t = f'M{x+5} {y-h+3}Q{x+w/2} {y-h-2.5} {x+w-5} {y-h+3}Q{f(g[0])} {f(g[1])} {f(q[0])} {f(q[1])}Q{f(n[0])} {f(n[1])} {f(p[0])} {f(p[1])}Q{f(ds(x+3, y-h-1, LD/2)[0])} {f(ds(x, y-h-3, LD/2)[1])} {x+5} {y-h+3}Z'
        pg.add(f'<path d="{t}" fill="{PAPER}"/><path d="{t}" fill="url(#topl)"/><path d="{t}" fill="none" stroke="#b9ad97" stroke-width=".7"/>')
    fr = leaf_front(x, y); pg.add(f'<path d="{fr}" fill="{PAPER}"/>')
    if art: k = pg.clip(f'<path d="{fr}"/>'); pg.add(f'<g clip-path="{k}">{art}</g>')
    pg.add(f'<path d="{fr}" fill="url(#puff)"/><path d="{fr}" fill="none" stroke="#a99b84" stroke-width=".8"/>')
def pillow_art(x, y, w=LW):                                    # the stroke climbs the four leaf ends and dries on the way
    return f'<path d="{straight(lambda u, v: (x - 6 + (w + 12) * u, y - 226 * (max(0, v - .3) / .7) ** 1.05), 4)}" fill="{INK}"/><rect x="{x-6}" y="{y-3}" width="{w+12}" height="8" fill="{INK}"/>'
def band(pg, x, y, n, w=38, tag=True):                         # cotton tape round the leaves in use, along their length; ends in the seal
    m, h = x + LW / 2 - w / 2, LH * n; a, b = ds(m, y - h - 1), ds(m + w, y - h - 1)
    pg.add(f'<path d="M{m} {y-h+2}L{m} {f(y-h-.5)}L{f(a[0])} {f(a[1])}L{f(b[0])} {f(b[1])}L{m+w} {f(y-h-.5)}V{y+.5}H{m}Z" fill="{INK_L}"/>',
           f'<path d="M{m} {y-h}h{w}" stroke="#56616c" stroke-width=".8"/>', "".join(f'<path d="M{f(m+w*j/9)} {y-h+1}V{y}" stroke="#fff" stroke-opacity=".07" stroke-width=".8"/>' for j in range(1, 9)))
    if tag: pg.add(f'<rect x="{m-.5}" y="{y-h+10}" width="{w+1}" height="44" fill="#000" opacity=".3" filter="url(#near)"/>', f'<rect x="{m-.6}" y="{y-h+8}" width="{w+1.2}" height="43" fill="{INK_L}" stroke="#5d6873" stroke-width=".6"/>', seal(m + w / 2, y - h + 29.5, 26))
def hinge(pg, x, y, i, right):
    """Cloth hinge over the joint above leaf i. Hinges alternate, so every pile opens like a paper fan and lands on the floor."""
    j = y - LH * i
    if right:
        q = [(x + LW - 1, j - 13), ds(x + LW - 1, j - 13), ds(x + LW - 1, j + 13), (x + LW - 1, j + 13)]; e = ds(x + LW + 5, j)
        pg.add(f'<path d="M{P([q[0]])}L{P([q[1]])}Q{P([e])} {P([q[2]])}L{P([q[3]])}Q{f(x+LW+6)} {j} {P([q[0]])}Z" fill="{MIST}" stroke="#8aa69a" stroke-width=".7"/>')
    else: pg.add(f'<path d="M{x+4} {j-13}Q{x-10} {j} {x+4} {j+13}Q{x-1} {j} {x+4} {j-13}Z" fill="{MIST}" stroke="#8aa69a" stroke-width=".7"/>')
def pillow(pg, x, y, n=4, tag=True, sh=True):
    puff(pg)
    if sh: pg.add(shadow([(x + 4, y), (x + LW, y), ds(x + LW + 8, y), ds(x + 60, y)], 7, 8, .42))
    art = pillow_art(x, y)
    pg.add(f'<polygon points="{P([(x + LW - 6, y - LH * n + 12), ds(x + LW - 6, y - LH * n + 12), ds(x + LW - 6, y - 8), (x + LW - 6, y - 8)])}" fill="#8d8069"/><rect x="{x+4}" y="{y-LH*n+12}" width="{LW-8}" height="{LH*n-18}" fill="#5b5243"/>')
    for i in range(n): leaf_block(pg, x, y - LH * i, art=art, top=i == n - 1)
    for i in range(1, n): hinge(pg, x, y, i, i % 2 == 1)
    if tag: band(pg, x, y, n)

# ------------------------------------------------------------ 7 cloth
SIDE = 900
def cloth_print(place, ink=MIST):
    """Quarter fan from one corner: ribs, then the stroke. `place(radius mm, degrees 0..90)`."""
    o = [f'<path d="{polar(lambda r, a: place(350 + 290 * r, 4 + (a - FIRST) / (N * T) * 82))}" fill="{ink}"/>']
    for k in range(15):
        a = 4 + 82 * (k * 2 + .5) / N; rr = [42 + 5.8 * j for j in range(51)]; q = [place(r, a - .62) for r in rr] + [place(r, a + .62) for r in rr[::-1]]
        o.append(f'<polygon points="{P(q)}" fill="{ink}"/>')
    q = [place(18, 90 * t / 12) for t in range(13)]; o.append(f'<polygon points="{P([place(0, 0)] + q)}" fill="{ink}"/>')
    return "".join(o)
def cloth_flat(pg, x, y, k):                                   # pivot corner bottom right, stroke dries towards the left
    s = SIDE * k; pg.add(shadow([(x, y), (x + s, y), (x + s, y + s), (x, y + s)], 3, 6), f'<rect x="{x}" y="{y}" width="{f(s)}" height="{f(s)}" fill="{PAPER}" stroke="#c9bfac" stroke-width=".8"/>')
    cx, cy = x + s, y + s
    c = pg.clip(f'<rect x="{x}" y="{y}" width="{f(s)}" height="{f(s)}"/>')
    pg.add(f'<g clip-path="{c}">{cloth_print(lambda r, a: at(r * k, 90 + a, cx, cy))}</g>', f'<rect x="{f(x+7*k)}" y="{f(y+7*k)}" width="{f(s-14*k)}" height="{f(s-14*k)}" fill="none" stroke="#c9bfac" stroke-width=".7" stroke-dasharray="3 2"/>')
def bundle(pg, x, y, w=318, h=250):
    """The cloth round the pillow, four corners through the loop. x,y = bottom centre."""
    nx, ny = x, y - h - 34; L, R = x - w / 2, x + w / 2
    form = (f'M{L+16} {y}Q{L-4} {y-4} {L-3} {y-40}L{L+3} {y-h+34}Q{L+8} {y-h-2} {L+62} {y-h-10}Q{nx-34} {ny+20} {nx-14} {ny}'
            f'L{nx+14} {ny}Q{nx+34} {ny+20} {R-62} {y-h-10}Q{R-8} {y-h-2} {R-3} {y-h+34}L{R+3} {y-40}Q{R+4} {y-4} {R-16} {y}Z')
    pg.add(shadow([(L + 4, y - 6), (R + 6, y - 6), (R + 34, y - 26), (R, y + 3), (L, y + 3)], 8, 8, .42))
    def tied(r, a):                                            # the ring sits 150 mm in from the corner; 120 mm more lies on the top, the rest hangs down the front
        t = math.radians(a - 45); al, ac = r * math.cos(t), r * math.sin(t); g = min(1, max(0, (al - 140) / 190)); g = .09 + .91 * g * g * (3 - 2 * g)
        return nx + ac * g, ny + ((al - 150) * .42 if al < 270 else 50 + al - 270)
    pg.add(f'<path d="{form}" fill="{PAPER}"/>'); c = pg.clip(f'<path d="{form}"/>')
    pg.add(f'<g clip-path="{c}">' + cloth_print(tied))
    pg.once("fold", '<linearGradient id="fold" x1="0" x2="1"><stop offset="0" stop-color="#3a2c1a" stop-opacity=".30"/><stop offset=".16" stop-color="#3a2c1a" stop-opacity=".04"/><stop offset=".84" stop-color="#3a2c1a" stop-opacity=".06"/><stop offset="1" stop-color="#3a2c1a" stop-opacity=".38"/></linearGradient>')
    for a, b, o in ((-66, 300, .22), (-52, 330, .16), (58, 320, .2), (70, 290, .24), (-18, 150, .12), (22, 170, .12)):
        p = at(b, -90 + a, nx, ny); q = at(b, -90 + a + 7, nx, ny); pg.add(f'<polygon points="{P([(nx, ny), p, q])}" fill="#3a2c1a" opacity="{o}" filter="url(#near)"/>')
    pg.add(f'<path d="{form}" fill="url(#fold)"/></g><path d="{form}" fill="none" stroke="#b9ad97" stroke-width=".8"/>')
    ty, n = ny - 20, 12                                        # pleats above the loop: the four corners, opened like a fan
    e = [at((112 if i % 2 else 104) + 9 * math.sin(i * 1.9), 90 + 64 - 128 * i / n, nx, ty) for i in range(n + 1)]
    pg.add(shadow([(nx - 8, ty)] + e + [(nx + 8, ty)], 3, 5, .28, "near"), f'<polygon points="{P([(nx-11, ty+4)] + e + [(nx+11, ty+4)])}" fill="{PAPER}" stroke="#b9ad97" stroke-width=".8" stroke-linejoin="round"/>')
    for i in range(n):
        pg.add(f'<polygon points="{P([(nx-10+20*i/n, ty+3), e[i], e[i+1], (nx-10+20*(i+1)/n, ty+3)])}" fill="#3a2c1a" opacity="{.17 if i % 2 else .02}"/>')
    for i in range(3, 10): a = 90 + 64 - 128 * (i + .5) / n; p, q = at(16, a, nx, ty + 4), at(78, a, nx, ty); pg.add(f'<path d="M{P([p])}L{P([q])}" stroke="{MIST}" stroke-width="3.2"/>')   # the front corner shows its ribs above the ring too
    pg.add(loop(nx, ny - 8, 33))

# ------------------------------------------------------------ people, plain and calm
def limb(q, w, fill): return f'<polyline points="{P(q)}" fill="none" stroke="{fill}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def step(n, x, y, rows, size=29):
    return (f'<circle cx="{x+21}" cy="{y-10}" r="21" fill="{INK}"/>' + text(x + 21, y, str(n), 27, fill=PAPER, anchor="middle")
            + text(x + 58, y, rows[0], size, face=BOLD) + lines(x + 58, y + size * 1.3, rows[1:], size * .83))
def sheet(pg, title, sub): pg.add(text(90, 128, title, 74, face=BOLD), text(92, 180, sub, 29))
FLAT = f'<rect width="2000" height="1250" fill="{PAPER}"/>'
def scaled(pg, x, y, k, go):
    pg.add(f'<g transform="translate({x} {y}) scale({k})">'); go(); pg.add('</g>')
