"""One page for a maker: a measured drawing of 280 x 183 mm, so that it prints on A4 and stays readable in the brand book.

Used by day.py, goi.py, kep.py and tag.py. All words are outlines; `data-text` keeps each line for check_words.py. Lengths are millimetres of the page; `put` scales a view.
"""
from html import escape

import common as c

WIDE, HIGH, EDGE, TYPE = 280.0, 183.0, 9.0, 4.0
LINE, STEEL, BLANK = "#000000", "#c9ced1", "______ mm"


def mm(value, digits=1):
    """A number the Vietnamese way, without empty decimals."""
    return f"{round(value, digits):g}".replace(".", ",")


class Sheet:
    def __init__(self, title):
        self.out = [f'<rect width="{WIDE:g}" height="{HIGH:g}" fill="#ffffff"/>']
        self.say(title, EDGE, 11, 6, face=c.DISPLAY)

    def say(self, words, x, y, size=TYPE, anchor="start", face=c.TEXT):
        if not words:
            return 0
        line = c.typeface.outline(face, words, size)
        x -= {"start": 0, "middle": .5, "end": 1}[anchor] * line.width
        self.out.append(f'<path data-text="{escape(words, quote=True)}" transform="translate({x:.3f} {y:.3f})" d="{line.d}" fill="{LINE}"/>')
        return line.width

    def tell(self, words, x, y, room, size=TYPE, step=5.4):
        """Words over as many lines as they need. Returns the height of the next line."""
        row = ""
        for word in [*words.split(" "), None]:
            if word is None or (row and c.width_of(f"{row} {word}", size) > room):
                self.say(row, x, y, size)
                row, y = "", y + step
            row = f"{row} {word}".strip()
        return y

    def draw(self, path, wide=.25, dash="", fill="none"):
        self.out.append(f'<path d="{path}" fill="{fill}" stroke="{LINE}" stroke-width="{wide}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")

    def put(self, body, x, y, k=1.0, clip=None):
        """A view drawn in its own millimetres, its origin at (x, y). `clip` is the part shown: left, top, wide, high."""
        if clip:
            left, top, wide, high = clip
            self.out.append(f'<svg x="{x:.3f}" y="{y:.3f}" width="{wide * k:.3f}" height="{high * k:.3f}" viewBox="{left:g} {top:g} {wide:g} {high:g}">{body}</svg>')
        else:
            self.out.append(f'<g transform="translate({x:.3f} {y:.3f}) scale({k:.5f})">{body}</g>')

    def across(self, a, b, y, words, size=TYPE, below=False):
        """A size between x = a and x = b, its words in the middle, above the line or below it."""
        self.draw(f"M{a:.3f} {y:.3f}H{b:.3f}M{a:.3f} {y - 1.6:.3f}v3.2M{b:.3f} {y - 1.6:.3f}v3.2")
        self.say(words, (a + b) / 2, y + (size + .8 if below else -1.6), size, "middle")

    def down(self, a, b, x, words, size=TYPE, left=False):
        """A size between y = a and y = b, its words beside the line."""
        self.draw(f"M{x:.3f} {a:.3f}V{b:.3f}M{x - 1.6:.3f} {a:.3f}h3.2M{x - 1.6:.3f} {b:.3f}h3.2")
        self.say(words, x - 2.4 if left else x + 2.4, (a + b) / 2 + size * .35, size, "end" if left else "start")

    def tick(self, x, y, words, size=TYPE, long=3.0, anchor="middle", drop=0.0):
        """A place along a piece: a short line down from it, and what is there."""
        self.draw(f"M{x:.3f} {y:.3f}v{long + drop:.3f}")
        self.say(words, x, y + long + drop + size, size, anchor)

    def notes(self, title, rows, x, y, room):
        """A heading and its lines in one column. Stops when it does not fit."""
        self.say(title, x, y, 4.8, face=c.DISPLAY)
        y += 6.6
        for row in rows:
            y = self.tell(row, x, y, room) + 1
        if y - 6.4 > HIGH - 3:
            raise SystemExit(f"the words under '{title}' end {y - 6.4 - HIGH + 3:.0f} mm too low")
        return y

    def save(self, file):
        file.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDE:g}mm" height="{HIGH:g}mm" viewBox="0 0 {WIDE:g} {HIGH:g}">'
                        f'{"".join(self.out)}</svg>\n', encoding="utf-8")
