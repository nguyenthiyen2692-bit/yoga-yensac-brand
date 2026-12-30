"""One picture of the paper fan and its sleeve, built from the print artwork itself."""
import math, re, subprocess, sys
from pathlib import Path
Y = Path(__file__).resolve().parents[1]; S = Y / "fan"
body = lambda p: re.search(r"<svg[^>]*>(.*)</svg>", (Y / p).read_text(encoding="utf-8"), re.S).group(1).replace(' id="', ' data-id="')
PX, PY, R0, R1, N, T = 210.76, 220, 90, 200, 29, 5
FIRST = 90 - N * T / 2
SHUT = 4.5                      # one pleat seen from the front, a little narrower than when it lies flat
W, H = 640, 400
at = lambda r, a, x=0, y=0: (x + r * math.cos(math.radians(a)), y - r * math.sin(math.radians(a)))
BAMBOO, DARK, LINE, CORD = "#d3b585", "#b08e5c", "#8f7046", "#b3261e"
defs, out = [], []

def strip(x, y, angle, low, high, near, far, fill, edge=LINE):
    """One rib or guard: narrow at the rivet, wider at the far end, with a round head."""
    a = [(low, -near / 2), (high, -far / 2), (high, far / 2), (low, near / 2)]
    pts = " ".join(f"{p:.2f},{q:.2f}" for p, q in a)
    return f'<g transform="translate({x} {y}) rotate({-angle})"><polygon points="{pts}" fill="{fill}" stroke="{edge}" stroke-width=".25" stroke-linejoin="round"/></g>'

def head(x, y, r=5):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{BAMBOO}" stroke="{LINE}" stroke-width=".25"/>'
            f'<circle cx="{x}" cy="{y}" r="2" fill="#5b4a34"/><circle cx="{x-.5}" cy="{y-.5}" r=".7" fill="#cdbb9a"/>')

def cord(d, end):
    x, y = end
    tail = "".join(f'<path d="M{x+k*.8:.2f} {y+3} q{k*.5:.2f} 9 {k*1.1:.2f} {17+(k%2)*1.4}" stroke="{CORD}" stroke-width=".8" fill="none"/>' for k in range(-3, 4))
    return (f'<path d="{d}" stroke="{CORD}" stroke-width="1.3" fill="none" stroke-linecap="round"/>{tail}'
            f'<rect x="{x-2.6}" y="{y-2.4}" width="5.2" height="6.4" rx="2" fill="{CORD}"/>')

def open_fan(x, y, tilt=0):
    art, parts = body("fan/leaf-artwork.svg"), []
    first = 90 - N * SHUT / 2 + tilt
    under = "".join(strip(x, y, first + SHUT * (2 * k + .5), -4, 100, 3.2, 5.2, BAMBOO if k % 2 else "#cbaa77") for k in range(1, 14))
    for k in range(N):
        a, b = FIRST + T * k, FIRST + T * (k + 1)
        arc = [at(R1, a - .06), at(R1, b + .06), at(R0, b + .06), at(R0, a - .06)]
        defs.append(f'<clipPath id="p{k}"><polygon points="' + " ".join(f"{p+PX:.3f},{q+PY:.3f}" for p, q in arc) + '"/></clipPath>')
        turn = (a + T / 2) - (first + SHUT * (k + .5))
        up = k % 2 == 0
        shade = f'<path d="M{" L".join(f"{p+PX:.3f} {q+PY:.3f}" for p, q in [at(R1, a), at(R1, b), at(R0, b), at(R0, a)])}Z" fill="{"#fff" if up else "#3a2c1a"}" opacity="{.03 if up else .11}"/>'
        cut = [at(r, w) for r, w in ((R1, a), (R1, b))]
        parts.append((k % 2, f'<g transform="translate({x} {y}) rotate({turn:.3f}) translate({-PX} {-PY})"><g clip-path="url(#p{k})">{art}{shade}</g></g>'))
    leaf = "".join(p for _, p in sorted(parts, key=lambda q: -q[0]))
    low, high = first - 1.2, first + N * SHUT + 1.2
    guards = strip(x, y, low, -5, 203, 7, 12, BAMBOO) + strip(x, y, high, -5, 203, 7, 12, BAMBOO)
    ring = [at(203, low + (high - low) * n / 40, x, y) for n in range(41)] + [at(88, high - (high - low) * n / 40, x, y) for n in range(41)]
    soft = f'<polygon points="{" ".join(f"{p+3:.1f},{q+7:.1f}" for p, q in ring)}" fill="#40321d" opacity=".34" filter="url(#soft)"/>'
    c = cord(f"M{x} {y} C{x-14} {y+22} {x-4} {y+34} {x+6} {y+40}", (x + 6, y + 42))
    return soft + under + leaf + guards + c + head(x, y, 5.4)

def panel(name, x0, w, x, y, tilt=0, top=""):
    """One face of the sleeve, cut from the artwork. The notch at the mouth shows the fan inside."""
    defs.append(f'<clipPath id="{name}"><rect x="{x0}" y="20" width="{w}" height="216"/></clipPath>')
    return (f'<g transform="rotate({tilt} {x+w/2} {y+108})"><rect x="{x+3}" y="{y+5}" width="{w}" height="216" fill="#40321d" opacity=".38" filter="url(#soft)"/>{top}'
            f'<g transform="translate({x-x0} {y-20})"><g clip-path="url(#{name})">{body("fan/sleeve-artwork.svg")}</g></g>'
            f'<rect x="{x}" y="{y}" width="{w}" height="216" fill="url(#round)"/></g>')

def shut_fan(x, y, out_by):
    """The shut fan, drawn out by its rivet end."""
    edge = "".join(f'<line x1="{x-8.2+n*1.02:.2f}" y1="{y-out_by+34}" x2="{x-9.6+n*1.2:.2f}" y2="{y+14}" stroke="#a99b84" stroke-width=".3"/>' for n in range(17))
    blades = f'<polygon points="{x-6.4},{y-out_by} {x+6.4},{y-out_by} {x+9.8},{y+14} {x-9.8},{y+14}" fill="{DARK}" stroke="{LINE}" stroke-width=".25"/>'
    guard = f'<polygon points="{x-3.8},{y-out_by-3} {x+3.8},{y-out_by-3} {x+6.4},{y+14} {x-6.4},{y+14}" fill="{BAMBOO}" stroke="{LINE}" stroke-width=".25"/>'
    c = cord(f"M{x} {y-out_by+1} C{x+16} {y-out_by-14} {x+24} {y-out_by+6} {x+23} {y-out_by+20}", (x + 23, y - out_by + 22))
    return blades + edge + guard + c + head(x, y - out_by, 6.4)

# sleeve faces in the artwork: left 30..52.5, front 52.5..79, right 79..101.5, back 101.5..128
out.append(open_fan(222, 280, 0))
out.append(panel("fr", 52.5, 26.5, 470, 132, 0, shut_fan(470 + 13.25, 132, 62)))
out.append(panel("bk", 101.5, 26.5, 556, 132))
defs.append('<filter id="soft" filterUnits="userSpaceOnUse" x="-100" y="-100" width="900" height="700"><feGaussianBlur stdDeviation="6"/></filter>'
            '<linearGradient id="round"><stop offset="0" stop-color="#fff" stop-opacity=".10"/><stop offset=".12" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset=".9" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".22"/></linearGradient>'
            '<radialGradient id="table" cx=".42" cy=".4" r=".8"><stop offset="0" stop-color="#e4ddcf"/><stop offset="1" stop-color="#cfc5b2"/></radialGradient>')
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><defs>{"".join(defs)}</defs><rect width="{W}" height="{H}" fill="url(#table)"/>{"".join(out)}</svg>'
(S / "picture.svg").write_text(svg, encoding="utf-8")
subprocess.run(["rsvg-convert", "-w", "2560", str(S / "picture.svg"), "-o", sys.argv[1]], check=True)
