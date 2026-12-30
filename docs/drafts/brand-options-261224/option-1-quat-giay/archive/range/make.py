"""Range picture and one sheet for each new object. Run as draw.py says; names after `make.py` limit what is made."""
import sys
from draw import *

def label(pg, x, y, name, *rest): pg.add(text(x, y, name, 25, face=BOLD, anchor="middle"), *[text(x, y + 21 + i * 18, r, 13, anchor="middle") for i, r in enumerate(rest)])

def range_picture():
    W, H = 1560, 1070; pg = Page()
    pg.defs.append('<radialGradient id="table" cx=".45" cy=".38" r=".85"><stop offset="0" stop-color="#e9e3d6"/><stop offset="1" stop-color="#d3c9b7"/></radialGradient>')
    pg.add(mark("mark/master.svg", 64, 58, 262))
    cards(pg, 196, 436, 5, first=42); label(pg, 196, 500, "Thẻ Xòe", "ở nhà · 10 lá, 170 × 38 đến 54")
    fan(pg, 664, 370); sleeve(pg, 918, 206); label(pg, 736, 500, "Quạt Hôm Nay", "món chính · quạt 210, bao 216")
    bundle(pg, 1310, 448); label(pg, 1310, 500, "Khăn Khép", "ở nhà · 900 × 900, đang gói gối")
    letter_fan(pg, 210, 752); envelope(pg, 64, 790); label(pg, 210, 962, "Thư Gấp Thành Quạt", "quà đầu tiên · 420 × 148,5")
    strap_roll(pg, 494, 832, tail=330); label(pg, 632, 962, "Dây Tới Đây", "trong lớp · 2.440 × 38")
    phone_box(pg, 900, 875); label(pg, 1012, 962, "Hộp Đứng Máy", "trong lớp · 236 × 96 × 48")
    pillow(pg, 1212, 904); label(pg, 1346, 962, "Gối Bốn Lá", "để bán · 300 × 180 × 240")
    pg.add(dim(1396, 1030, 1496, 1030, "100 mm", 13), text(64, 1036, "Mọi vật cùng một tỉ lệ. Số đo tính bằng mm.", 13))
    pg.save("range", W, H, 2400, f'<rect width="{W}" height="{H}" fill="url(#table)"/>')

# ------------------------------------------------------------ object sheets, 2000 x 1250 page units
def floor(pg, x1, x2, y): pg.add(f'<path d="M{x1} {y}H{x2}" stroke="{INK}" stroke-width="1.6"/>')
def cap(pg, x, y, *rows, size=26, anchor="start"): pg.add(text(x, y, rows[0], size + 5, face=BOLD, anchor=anchor), lines(x, y + size * 1.45, rows[1:], size - 3, anchor=anchor) if len(rows) > 1 else "")

def strap_flat(pg, x, y, k, a=0, b=LONG, ring=None, ghost=None):
    """Strap lying flat from a to b mm, scale k; x,y = top left."""
    w, h = (b - a) * k, WIDE * k; c = pg.clip(f'<rect x="{x}" y="{y}" width="{f(w)}" height="{f(h)}"/>')
    pg.add(f'<rect x="{x+2}" y="{y+5}" width="{f(w)}" height="{f(h)}" fill="#40321d" opacity=".3" filter="url(#near)"/><rect x="{x}" y="{y}" width="{f(w)}" height="{f(h)}" fill="#fffdf8" stroke="#cfc6b4" stroke-width=".8"/>',
           f'<g clip-path="{c}"><path d="{strap_art(lambda s, v: (x + (s - a) * k, y + h / 2 + v * k))}" fill="{INK}" fill-rule="evenodd"/></g>')
    if b == LONG: pg.add(f'<path d="M{f(x+w-26*k)} {f(y+1)}v{f(h-2)}M{f(x+w-18*k)} {f(y+1)}v{f(h-2)}" stroke="#b9ad97" stroke-width="1" stroke-dasharray="3 2"/>')
    if ghost: pg.add(f'<rect x="{f(x+(ghost-a-12.5)*k)}" y="{f(y-1.4*k)}" width="{f(25*k)}" height="{f(h+2.8*k)}" rx="3" fill="none" stroke="{SON}" stroke-width="2.4" stroke-dasharray="7 5"/>')
    if ring: pg.add(loop(x + (ring - a) * k, y + h / 2, WIDE, k=k))

def seated(pg, ox, oy, k):
    """Side view on a chair without arms, one heel on the floor, strap round the sole. mm, origin on the floor."""
    p = lambda *q: [(ox + a * k, oy + b * k) for a, b in q]; w = lambda v: v * k
    pg.add(limb(p((165, -455), (560, -455)), w(26), DARK), limb(p((185, -455), (150, 0)), w(24), DARK), limb(p((540, -455), (560, 0)), w(24), DARK), limb(p((178, -455), (120, -900)), w(24), DARK))
    pg.add(limb(p((330, -545), (725, -520), (700, -75)), w(128), MIST), limb(p((700, -48), (830, -38)), w(74), MIST))                    # far leg
    pg.add(limb(p((325, -560), (318, -940)), w(215), MIST_D), limb(p((318, -1040), (330, -1130)), w(82), MIST_D))                            # trunk, neck
    hx, hy = p((350, -1222))[0]; pg.add(f'<ellipse cx="{f(hx)}" cy="{f(hy)}" rx="{w(88)}" ry="{w(108)}" fill="{MIST_D}"/><circle cx="{f(hx-w(78))}" cy="{f(hy-w(62))}" r="{w(46)}" fill="{INK}"/><path d="M{f(hx-w(92))} {f(hy+w(6))}Q{f(hx-w(96))} {f(hy-w(114))} {f(hx+w(6))} {f(hy-w(114))}Q{f(hx+w(76))} {f(hy-w(108))} {f(hx+w(80))} {f(hy-w(44))}Q{f(hx-w(10))} {f(hy-w(66))} {f(hx-w(36))} {f(hy+w(4))}Z" fill="{INK}"/>')
    pg.add(limb(p((330, -545), (745, -490), (1040, -150)), w(136), MIST_D))                                                                 # near leg
    pg.add(limb(p((1062, -98), (1150, -232)), w(92), MIST_D), limb(p((1040, -84), (1072, -72)), w(100), MIST_D))
    hand = p((690, -790))[0]
    pg.add(f'<path d="M{P([hand])}L{P([p((1178, -300))[0]])}Q{P([p((1232, -262))[0]])} {P([p((1190, -168))[0]])}" fill="none" stroke="{INK}" stroke-width="{w(18)}" stroke-linejoin="round" stroke-linecap="round"/>')
    tail = lambda s, v: p((684 - (s - 1960) * .05 + v, -770 + (s - 1960)))[0]                                                             # loose end, 480 mm, falls flat over the knee side
    q = [tail(1960, -19), tail(LONG, -19), tail(LONG, 19), tail(1960, 19)]; c = pg.clip(f'<polygon points="{P(q)}"/>')
    pg.add(f'<polygon points="{P(q)}" fill="#fffdf8" stroke="#8d8069" stroke-width="1.4"/><g clip-path="{c}"><path d="{strap_art(lambda s, v: tail(max(s, 1950), v))}" fill="{INK}" fill-rule="evenodd"/></g>')
    pg.add(limb(p((322, -915), (452, -716), (690, -790)), w(92), "#8faea1"))
    q = p((690 + .145 * 488, -790 + .145 * 490))[0]; pg.add(f'<g transform="translate({f(q[0])} {f(q[1])}) rotate(45)"><rect x="{w(-26)}" y="{w(-30)}" width="{w(52)}" height="{w(60)}" rx="4" fill="{INK_L}"/><rect x="{w(-19)}" y="{w(-20)}" width="{w(38)}" height="{w(40)}" fill="{SON}"/></g>')
    return q

def strap_sheet():
    pg = Page(); sheet(pg, "Dây Tới Đây", "Dải cotton, không khóa, không vạch. Vòng son đứng ở chỗ tay dừng hôm nay.")
    strap_flat(pg, 90, 262, 1820 / LONG, ring=2110); pg.add(dim(90, 262, 1910, 262, "2.440", 24, off=22, side=-1, tick=8, w=1.4))
    cap(pg, 90, 408, "Lúc nghỉ"); scaled(pg, 110, 514, 1.25, lambda: strap_roll(pg, 52, 52, tail=330)); pg.add(dim(116, 500, 234, 500, "khoảng 97", 23, off=16, side=-1, tick=8, w=1.4))
    cap(pg, 90, 760, "Chỗ dừng dời được", "Hôm nay vòng ở đây. Mai khác thì dời.")
    strap_flat(pg, 90, 880, 2.6, a=2010, b=2330, ring=2205, ghost=2085)
    pg.add(dim(922, 880, 922, 880 + 38 * 2.6, "38", 24, off=26, side=-1, tick=8, w=1.4), dim(90 + (2205 - 2010 - 12.5) * 2.6, 880 + 98.8, 90 + (2205 - 2010 + 12.5) * 2.6, 880 + 98.8, "25", 24, off=24, tick=8, w=1.4))
    pg.add(lines(90, 1176, ["Vòng thun chỉ đánh dấu, không chịu lực."], 23))
    cap(pg, 1080, 408, "Lúc dùng", "Tay đi dần tới. Dừng khi còn dễ chịu.", "Kéo vòng son tới sát tay.")
    floor(pg, 1080, 1900, 1180); q = seated(pg, 1150, 1180, .485)
    pg.add(f'<path d="M{f(q[0]+22)} {f(q[1]-20)}L1640 746" stroke="{INK}" stroke-width="1.6"/>', text(1652, 746, "tới đây là đủ", 29, face=BOLD))
    pg.save("object-day-toi-day", 2000, 1250, 2400, FLAT)

def card_face(pg, x, y, k):
    """Front of one card, upright, rivet end down; x,y = rivet."""
    pg.add(f'<g transform="translate({x} {y}) scale({k}) rotate(-90)"><path d="{card_shape()}" transform="translate(-2 2)" fill="#40321d" opacity=".3" filter="url(#near)"/><path d="{card_shape()}" fill="#fffdf8" stroke="#c9bfac" stroke-width=".5"/></g>')
    def i(a, b): return x + a * k, y + b * k
    s = lambda q, w=2.2: f'<polyline points="{P([i(a, b) for a, b in q])}" fill="none" stroke="{INK}" stroke-width="{w*k}" stroke-linecap="round" stroke-linejoin="round"/>'
    pg.add(s([(-11, -140), (-9, -118), (10, -118)]), s([(-9, -118), (-11, -97)]), s([(10, -118), (12, -97)]), text(*i(0, -76), "Ngồi ghế.", 7.6 * k, face=BOLD, anchor="middle"), text(*i(0, -65), "Thở ra, rồi mở.", 5 * k, anchor="middle"))
    pg.add(f'<circle cx="{x}" cy="{y}" r="{4.6*k}" fill="{INK}"/><path d="M{x-2.6*k} {y}h{5.2*k}" stroke="#8a949d" stroke-width="{.9*k}"/>')

def cards_sheet():
    pg = Page(); sheet(pg, "Thẻ Xòe", "Mười lá thẻ chung một đinh, như nan quạt. Xòe đủ dùng hôm nay, vòng son giữ phần còn lại.")
    cap(pg, 90, 300, "Lúc nghỉ")
    scaled(pg, 262, 1010, 3.3, lambda: cards(pg, 0, 0, 0, first=90))
    k = 3.3; pg.add(dim(262 - FAR / 2 * k, 1010 - 159 * k, 262 + FAR / 2 * k, 1010 - 159 * k, "54", 24, off=26, side=-1, tick=8, w=1.4),
        dim(262 - NEAR / 2 * k, 1010 + 11 * k, 262 + NEAR / 2 * k, 1010 + 11 * k, "38", 24, off=26, tick=8, w=1.4), dim(262 + FAR / 2 * k, 1010 - 159 * k, 262 + FAR / 2 * k, 1010 + 11 * k, "170", 24, off=36, side=-1, tick=8, w=1.4))
    cap(pg, 620, 300, "Lúc dùng", "Hôm nay tới đây là đủ.")
    scaled(pg, 900, 1010, 3.3, lambda: cards(pg, 0, 0, 4, first=36))
    cap(pg, 1530, 300, "Mặt trong (mẫu)", "Người dạy viết nội dung.")
    card_face(pg, 1690, 1010, 3.3)
    pg.add(text(90, 1170, "Giấy 300 đến 350 g/m², cán mờ, góc bo. Một đinh ốc tháo được để đổi lá.", 24))
    pg.save("object-the-xoe", 2000, 1250, 2400, FLAT)

def pile(pg, x, y, k, leaves):
    """Front view of the pillow, one scale. leaves: (left mm, bottom mm, turned over, leaf number 0 = lowest)."""
    puff(pg); pg.add(f'<g transform="translate({x} {y}) scale({k})">')
    for a, b, over, i in leaves:
        fr = leaf_front(0, 0); c = pg.clip(f'<path d="{fr}"/>'); turn = f' rotate(180 {LW/2} {-LH/2})' if over else ''
        pg.add(f'<g transform="translate({a} {-b})"><g transform="{turn.strip()}"><path d="{fr}" fill="{PAPER}"/><g clip-path="{c}">{pillow_art(0, LH * i)}</g></g><path d="{fr}" fill="url(#puff)"/><path d="{fr}" fill="none" stroke="#8d8069" stroke-width="1.2"/></g>')
    pg.add('</g>')
TWO = [(0, 0, 1, 3), (0, LH, 1, 2), (LW, 0, 0, 0), (LW, LH, 0, 1)]; ONE = [(0, 0, 1, 3), (LW, 0, 0, 2), (LW * 2, 0, 1, 1), (LW * 3, 0, 0, 0)]
def lying(pg, ox, oy, k):
    p = lambda *q: [(ox + a * k, oy + b * k) for a, b in q]; w = lambda v: v * k
    pg.add(f'<rect x="{ox-60*k}" y="{oy-10*k}" width="{1900*k}" height="{10*k}" fill="{MIST_L}" stroke="{MIST_D}" stroke-width="1"/>')
    pile(pg, ox + 1075 * k, oy - 10 * k, k, TWO)
    hx, hy = p((105, -118))[0]
    pg.add(limb(p((330, -122), (880, -118)), w(205), MIST_D), limb(p((215, -112), (300, -116)), w(80), MIST_D), f'<ellipse cx="{f(hx)}" cy="{f(hy)}" rx="{w(110)}" ry="{w(90)}" fill="{MIST_D}"/>',
           f'<path d="M{f(hx+w(16))} {f(hy+w(92))}Q{f(hx-w(120))} {f(hy+w(100))} {f(hx-w(116))} {f(hy-w(10))}Q{f(hx-w(108))} {f(hy-w(80))} {f(hx-w(48))} {f(hy-w(84))}Q{f(hx-w(66))} {f(hy+w(6))} {f(hx+w(16))} {f(hy+w(34))}Z" fill="{INK}"/>')
    pg.add(limb(p((880, -118), (1262, -200), (1650, -78)), w(132), MIST_D), limb(p((1662, -80), (1698, -186)), w(74), MIST_D), limb(p((345, -92), (560, -62), (770, -66)), w(82), "#8faea1"))

def draped(pg, x, y, k):
    """Two leaves with the cloth folded to a quarter (450 x 450) laid over them; the pivot corner hangs at the front right."""
    pg.add(f'<g transform="translate({x} {y}) scale({k})">'); pillow(pg, 0, 0, n=2, tag=False); h = 2 * LH; yt = -h - 1; A, B = 112, 96
    xl, xr = -7, LW + 7; flat = cloth_print(lambda r, a: at(r, a))
    b0, b1 = ds(xr, yt), ds(xl, yt); mid = ds((xl + xr) / 2, yt - 6); sm = ds(xr, yt + A + 5, LD / 2); sb = ds(xr - 2, yt + A)
    top = f'M{xr} {yt}Q{(xl+xr)/2} {yt-4} {xl} {yt}L{P([b1])}Q{P([mid])} {P([b0])}Z'
    front = f'M{xr} {yt}Q{(xl+xr)/2} {yt-4} {xl} {yt}Q{xl-4} {yt+B/2} {xl+2} {yt+B-3}Q{xl+50} {yt+B+6} {xl+96} {yt+B}T{xr-3} {yt+B+2}Q{xr+3} {yt+B/2} {xr} {yt}Z'
    side = f'M{xr} {yt}L{P([b0])}Q{f(b0[0]+4)} {f(b0[1]+A/2)} {P([sb])}Q{P([sm])} {xr-3} {yt+A}Q{xr+3} {yt+B/2} {xr} {yt}Z'
    m1 = f'matrix(-1 0 {-DS[0]} {-DS[1]} {xr+A-DS[0]*B:.2f} {yt-DS[1]*B:.2f})'; m2 = f'matrix(-1 0 0 1 {xr+A} {yt+B})'; m3 = f'matrix(0 -1 {-DS[0]} {-DS[1]} {xr-DS[0]*B:.2f} {yt+A-DS[1]*B:.2f})'
    for q, t, sh in ((side, m3, .17), (top, m1, 0), (front, m2, .07)):
        c = pg.clip(f'<path d="{q}"/>'); pg.add(f'<path d="{q}" fill="#fffdf8"/><g clip-path="{c}"><g transform="{t}">{flat}</g></g><path d="{q}" fill="#3a2c1a" fill-opacity="{sh}" stroke="#b9ad97" stroke-width=".8" stroke-linejoin="round"/>')
    pg.add(f'<path d="M{xr} {yt}Q{xr-10} {yt+B*.6} {xr-34} {yt+B+3}L{xr-3} {yt+B+2}Q{xr+3} {yt+B/2} {xr} {yt}Z" fill="#3a2c1a" opacity=".13"/>', '</g>')

def cloth_sheet():
    pg = Page(); sheet(pg, "Khăn Khép", "Khăn vuông có một góc làm chốt. Gói tới đâu, vòng son khép tới đó.")
    cap(pg, 90, 300, "Trải ra", "Bốn góc chụm lại, luồn qua vòng."); k = .6; cloth_flat(pg, 130, 460, k); s = SIDE * k
    pg.add(dim(130, 460 + s, 130 + s, 460 + s, "900", 24, off=22, tick=8, w=1.4), dim(130, 460, 130, 460 + s, "900", 24, off=18, side=1, tick=8, w=1.4))
    cap(pg, 790, 300, "Khép lại", "Nếp khăn xòe ra như quạt."); scaled(pg, 1010, 1000, 1.38, lambda: bundle(pg, 0, 0))
    cap(pg, 1390, 300, "Ở nhà", "Gấp tư, trải lên gối khi nằm nghỉ."); draped(pg, 1420, 1000, 1.72)
    pg.add(text(90, 1170, "Cotton dệt trơn, viền cuốn, in một màu hồ thủy. Giặt riêng với gối.", 24))
    pg.save("object-khan-khep", 2000, 1250, 2400, FLAT)

def pillow_sheet():
    pg = Page(); sheet(pg, "Gối Bốn Lá", "Gối gấp Huế, may bằng vải mộc. Mở lá để sàn lên gần người, tới chỗ vừa thì dừng.")
    cap(pg, 90, 300, "Lúc nghỉ", "Bốn lá chồng lại, dải vải khép quanh."); k = 1.75; X, Yb = 170, 1050
    pg.add(f'<g transform="translate({X} {Yb}) scale({k})">'); pillow(pg, 0, 0); pg.add('</g>')
    g = lambda a, b: (X + a * k, Yb + b * k)
    pg.add(dim(*g(0, 6), *g(LW, 6), "180", 24, off=22, tick=8, w=1.4), dim(*g(-6, -240), *g(-6, 0), "240", 24, off=22, side=1, tick=8, w=1.4), dim(*g(LW + 6, 4), *g(*ds(LW + 6, 4)), "300", 24, off=20, side=1, tick=8, w=1.4))
    cap(pg, 850, 300, "Lúc mở", "Mở đôi, hoặc trải dài. Bản lề so le nên lá luôn nằm trên sàn."); y, q = 560, .82
    floor(pg, 850, 1910, y); pile(pg, 900, y, q, TWO); pile(pg, 1290, y, q, ONE)
    pg.add(dim(900, y - 120 * q, 900, y, "120", 24, off=18, side=1, tick=8, w=1.4), dim(1290 + 720 * q, y - 60 * q, 1290 + 720 * q, y, "60", 24, off=16, side=-1, tick=8, w=1.4))
    cap(pg, 850, 740, "Lúc dùng", "Kê dưới khoeo chân khi nằm nghỉ. Thấy vừa thì thôi."); lying(pg, 886, 1070, .555)
    pg.add(text(90, 1190, "Vỏ tháo ra giặt được. Cỡ lá lấy theo gối Huế năm lá 290 × 180 × 300.", 24))
    pg.save("object-goi-bon-la", 2000, 1250, 2400, FLAT)

if __name__ == "__main__":
    want = sys.argv[1:] or ["range_picture", "strap_sheet", "cards_sheet", "cloth_sheet", "pillow_sheet"]
    for w in want: globals()[w]()
