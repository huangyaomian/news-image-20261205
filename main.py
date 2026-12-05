#!/usr/bin/env python3
"""Sum up Saturday 5 December 2026's world news in one image.

A hand-drawn newspaper front page, 1024x1024, built with Python 3.13
standard library only (zlib / struct / binascii / os). No network, no
clock, no randomness: two runs write byte-identical PNGs.

Every story below was checked against a real report before it was used.
All six happened, or were first reported, on 4-5 December 2026:

  1. Bitcoin crashes below $50,000, first time since August 2024;
     fear index at a record low of 4; the slide follows a Dec 2 US
     warning about AI and quantum threats to encryption -- Decrypt,
     4 Dec 2026 (US session, evening UTC).
  2. John Bolton, ex-Trump national security adviser, sentenced to
     six months in prison for mishandling classified material, with
     a $2.25m fine in his plea deal -- BBC, 5 Dec 2026 (sentenced
     4 Dec in Greenbelt, Maryland).
  3. Russian ballistic missiles hit Kyiv on the evening of 4 Dec:
     2 killed, 12 wounded; Kyiv strikes back at the Sverdlov
     explosives plant and Temryuk port -- Reuters, 4 Dec 2026.
  4. EU Commission President von der Leyen warns Russian attacks
     on Black Sea shipping put world hunger at risk -- EU
     Commission / The Gaze, 4 Dec 2026.
  5. Hezbollah's "Friday of Rage" grips Beirut on 4 Dec; a grenade
     wounds 3 soldiers on the airport road -- Al Jazeera, 4 Dec 2026
     (attack Thu night 3 Dec, army confirmed Fri 4 Dec).
  6. US Supreme Court refuses to halt the firing-squad execution
     of Fort Hood shooter Nidal Hasan, set for Saturday 5 Dec --
     Reuters, 4 Dec 2026; first US military execution since 1961.

Layout: paper masthead naming the day, one full-width lead story with
a drawn price chart, then three panels and two wide panels. Text is
drawn with a small built-in 5x7 bitmap font; every pictogram is drawn
from lines, circles and triangles. The picture is encoded as a plain
RGB PNG with a fixed zlib level, so the bytes are deterministic.
"""

import binascii
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font --
# A 5x7 bitmap font, written for this entry. Each glyph is a list of 7
# rows of 5 cells; "#" is ink, "." is empty. Text is upper-cased before
# drawing, so only these glyphs are needed.
GLYPHS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": [".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "####.", "#...#", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    ";": [".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    "%": ["##..#", "##.#.", "...#.", "..#..", ".#...", "#..##", "#..##"],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    '"': [".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "=": [".....", ".....", "#####", ".....", "#####", ".....", "....."],
    "_": [".....", ".....", ".....", ".....", ".....", ".....", "#####"],
    "[": [".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."],
    "]": [".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."],
    "*": [".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."],
}

BLANK = ["....."] * 7


def glyph_rows(ch):
    """Bitmap rows for one character; unknown characters draw blank."""
    return GLYPHS.get(ch, BLANK)


def text_px(text, scale):
    """Pixel width of text at the given scale (6 units per character)."""
    return len(text) * 6 * scale


# -------------------------------------------------------------- canvas --
class Page:
    """A plain RGB raster with drawing primitives and bitmap text."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(bg * (w * h))

    def dot(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = colour

    def fill(self, x, y, w, h, colour):
        for yy in range(y, y + h):
            if 0 <= yy < self.h:
                xa = max(x, 0)
                xb = min(x + w, self.w)
                if xb > xa:
                    i = (yy * self.w + xa) * 3
                    self.buf[i:i + (xb - xa) * 3] = colour * (xb - xa)

    def hbar(self, x, y, w, colour):
        self.fill(x, y, w, 1, colour)

    def vbar(self, x, y, h, colour):
        self.fill(x, y, 1, h, colour)

    def segment(self, x0, y0, x1, y1, colour):
        """Bresenham line, 1 pixel wide."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.dot(x0, y0, colour)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def thick_segment(self, x0, y0, x1, y1, colour, thick):
        for k in range(-(thick // 2), thick // 2 + 1):
            self.segment(x0, y0 + k, x1, y1 + k, colour)

    def blob(self, cx, cy, r, colour):
        """Filled circle."""
        for yy in range(cy - r, cy + r + 1):
            if abs(yy - cy) <= r:
                dx = int((r * r - (yy - cy) ** 2) ** 0.5)
                self.hbar(cx - dx, yy, 2 * dx + 1, colour)

    def hoop(self, cx, cy, r, colour, thick=2):
        for k in range(thick):
            rr = r - k
            for yy in range(cy - rr, cy + rr + 1):
                if abs(yy - cy) <= rr:
                    dx = int((rr * rr - (yy - cy) ** 2) ** 0.5)
                    self.dot(cx - dx, yy, colour)
                    self.dot(cx + dx, yy, colour)

    def wedge(self, pts, colour):
        """Filled triangle, scanline fill."""
        (x0, y0), (x1, y1), (x2, y2) = sorted(pts, key=lambda p: p[1])
        if y2 == y0:
            return
        for yy in range(y0, y2 + 1):
            if yy < y1:
                t = (yy - y0) / (y1 - y0) if y1 != y0 else 0
                xa = int(x0 + (x1 - x0) * t)
                xb = int(x0 + (x2 - x0) * (yy - y0) / (y2 - y0))
            else:
                t = (yy - y1) / (y2 - y1) if y2 != y1 else 0
                xa = int(x1 + (x2 - x1) * t)
                xb = int(x0 + (x2 - x0) * (yy - y0) / (y2 - y0))
            if xa > xb:
                xa, xb = xb, xa
            self.hbar(xa, yy, xb - xa + 1, colour)

    def put_text(self, x, y, s, scale, colour):
        """Draw upper-cased text with the bitmap font."""
        cx = x
        for ch in s.upper():
            rows = glyph_rows(ch)
            for ry in range(7):
                row = rows[ry]
                for rx in range(5):
                    if row[rx] == "#":
                        self.fill(cx + rx * scale, y + ry * scale,
                                  scale, scale, colour)
            cx += 6 * scale
        return cx

    def centred(self, y, s, scale, colour):
        """Draw text centred on the page at height y."""
        self.put_text((W - text_px(s, scale)) // 2, y, s, scale, colour)

    def wrap_text(self, s, max_w, scale):
        """Greedy word wrap; returns lines fitting max_w pixels."""
        words = s.split(" ")
        lines = []
        cur = ""
        for word in words:
            trial = (cur + " " + word).strip()
            if text_px(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


# ------------------------------------------------------------------ png --
def png_encode(w, h, rgb):
    """Minimal deterministic PNG encoder: 8-bit RGB, filter 0 rows."""
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# ------------------------------------------------------------- stories --
PAPER = bytes((245, 240, 225))
CARD = bytes((251, 248, 240))
INK = bytes((26, 26, 26))
MUTED = bytes((90, 82, 72))
RED = bytes((169, 40, 32))
BLUE = bytes((31, 78, 121))
TEAL = bytes((15, 106, 104))
PLUM = bytes((96, 64, 140))
GREEN = bytes((39, 96, 58))
GOLD = bytes((150, 105, 12))

LEAD = {
    "kicker": "MARKETS - LEAD STORY",
    "colour": RED,
    "headline": "Bitcoin crashes below $50,000",
    "deck": "First time since August 2024. Fear index hits a record "
            "low of 4 as quantum-security worries spread after a US warning.",
    "source": "DECRYPT - 4 DEC",
    "icon": "chart",
}

STORIES = [
    {
        "kicker": "UNITED STATES",
        "colour": BLUE,
        "headline": "Bolton gets six months",
        "deck": "Ex-Trump adviser jailed for mishandling secrets; "
                "$2.25m fine in plea deal.",
        "source": "BBC - 5 DEC",
        "icon": "bars",
    },
    {
        "kicker": "UKRAINE",
        "colour": RED,
        "headline": "Missiles hit Kyiv again",
        "deck": "2 killed, 12 hurt in evening strikes. Kyiv hits the "
                "Sverdlov plant and Temryuk port.",
        "source": "REUTERS - 4 DEC",
        "icon": "burst",
    },
    {
        "kicker": "EUROPE",
        "colour": TEAL,
        "headline": "EU warns on Black Sea grain",
        "deck": "Von der Leyen: Russian attacks on shipping put "
                "world hunger at risk.",
        "source": "EU COMMISSION - 4 DEC",
        "icon": "ship",
    },
    {
        "kicker": "LEBANON",
        "colour": PLUM,
        "headline": "Beirut's Friday of Rage",
        "deck": "Grenade wounds 3 soldiers on the airport road as "
                "Hezbollah's Friday of Rage grips Beirut.",
        "source": "AL JAZEERA - 4 DEC",
        "icon": "horn",
    },
    {
        "kicker": "UNITED STATES",
        "colour": GREEN,
        "headline": "Court clears firing squad",
        "deck": "Supreme Court refuses to halt Nidal Hasan's execution, "
                "set for Saturday by firing squad.",
        "source": "REUTERS - 4 DEC",
        "icon": "court",
    },
]


# --------------------------------------------------------------- icons --
def icon_chart(p, x, y, s, colour):
    """A falling price chart: axes, a dashed $50k line, a plunging line."""
    p.vbar(x, y, 44 * s, colour)
    p.hbar(x, y + 44 * s, 52 * s, colour)
    for xx in range(x + 4 * s, x + 52 * s, 6 * s):
        p.hbar(xx, y + 26 * s, 3 * s, colour)
    pts = [(x + 2 * s, y + 6 * s), (x + 12 * s, y + 10 * s),
           (x + 22 * s, y + 8 * s), (x + 32 * s, y + 18 * s),
           (x + 42 * s, y + 30 * s), (x + 50 * s, y + 42 * s)]
    for a, b in zip(pts, pts[1:]):
        p.thick_segment(a[0], a[1], b[0], b[1], colour, 2)
    for px, py in pts:
        p.blob(px, py, 2 * s, colour)
    p.put_text(x + 2 * s, y + 46 * s, "$50K", 1, colour)


def icon_bars(p, x, y, s, colour):
    """Prison bars: three uprights held by two crossbars."""
    for cx in (8, 20, 32):
        p.fill(x + cx * s, y + 4 * s, 4 * s, 36 * s, colour)
    p.fill(x + 2 * s, y + 8 * s, 40 * s, 3 * s, colour)
    p.fill(x + 2 * s, y + 34 * s, 40 * s, 3 * s, colour)


def icon_burst(p, x, y, s, colour):
    """An explosion burst: centre disc with radiating spikes."""
    cx, cy = x + 24 * s, y + 24 * s
    p.blob(cx, cy, 7 * s, colour)
    spikes = [(0, -22), (14, -16), (22, 0), (14, 16), (0, 22),
              (-14, 16), (-22, 0), (-14, -16)]
    for dx, dy in spikes:
        p.thick_segment(cx, cy, cx + dx * s, cy + dy * s, colour, 2)
    p.blob(cx, cy, 3 * s, PAPER)


def icon_ship(p, x, y, s, colour):
    """A cargo ship: hull, mast, container boxes, waves below."""
    p.fill(x + 2 * s, y + 30 * s, 44 * s, 10 * s, colour)
    p.wedge([(x + 2 * s, y + 30 * s), (x + 46 * s, y + 30 * s),
             (x + 40 * s, y + 40 * s)], colour)
    p.vbar(x + 24 * s, y + 8 * s, 22 * s, colour)
    p.fill(x + 8 * s, y + 20 * s, 8 * s, 8 * s, colour)
    p.fill(x + 18 * s, y + 20 * s, 8 * s, 8 * s, colour)
    p.fill(x + 28 * s, y + 20 * s, 8 * s, 8 * s, colour)
    p.hbar(x, y + 44 * s, 48 * s, colour)
    p.hbar(x + 6 * s, y + 47 * s, 36 * s, colour)


def icon_horn(p, x, y, s, colour):
    """A megaphone: cone, mouthpiece, handle, sound lines."""
    p.wedge([(x + 6 * s, y + 14 * s), (x + 6 * s, y + 34 * s),
             (x + 34 * s, y + 42 * s)], colour)
    p.wedge([(x + 6 * s, y + 14 * s), (x + 34 * s, y + 42 * s),
             (x + 34 * s, y + 6 * s)], colour)
    p.fill(x, y + 18 * s, 6 * s, 12 * s, colour)
    p.fill(x + 14 * s, y + 34 * s, 6 * s, 10 * s, colour)
    for k, yy in enumerate((10, 24, 38)):
        p.vbar(x + 40 * s + k * 3 * s, y + yy * s - 4 * s, 8 * s, colour)


def icon_court(p, x, y, s, colour):
    """A courthouse: pediment, three columns, steps."""
    p.wedge([(x + 2 * s, y + 6 * s), (x + 46 * s, y + 6 * s),
             (x + 24 * s, y + 16 * s)], colour)
    for cx in (10, 24, 38):
        p.fill(x + (cx - 1) * s, y + 18 * s, 3 * s, 18 * s, colour)
    p.hbar(x + 2 * s, y + 38 * s, 44 * s, colour)
    p.hbar(x + 6 * s, y + 42 * s, 36 * s, colour)


ICONS = {
    "chart": icon_chart,
    "bars": icon_bars,
    "burst": icon_burst,
    "ship": icon_ship,
    "horn": icon_horn,
    "court": icon_court,
}


# -------------------------------------------------------------- render --
def frame(p, x, y, w, h, colour):
    """A card: paper fill, ink border, coloured top bar."""
    p.fill(x, y, w, h, CARD)
    p.fill(x, y, w, 2, INK)
    p.fill(x, y + h - 2, w, 2, INK)
    p.fill(x, y, 2, h, INK)
    p.fill(x + w - 2, y, 2, h, INK)
    p.fill(x + 2, y + 2, w - 4, 6, colour)


def draw_lead(p, x, y, w, h):
    """The lead story: full width, headline, deck, price chart."""
    frame(p, x, y, w, h, LEAD["colour"])
    p.put_text(x + 16, y + 20, LEAD["kicker"], 2, LEAD["colour"])
    lines = p.wrap_text(LEAD["headline"], 600, 3)
    ty = y + 52
    for line in lines:
        p.put_text(x + 16, ty, line, 3, INK)
        ty += 26
    lines = p.wrap_text(LEAD["deck"], 600, 2)
    ty = y + 112
    for line in lines[:3]:
        p.put_text(x + 16, ty, line, 2, MUTED)
        ty += 20
    p.put_text(x + 16, y + h - 30, LEAD["source"], 2, LEAD["colour"])
    ICONS[LEAD["icon"]](p, x + w - 300, y + 66, 3, LEAD["colour"])
    p.put_text(x + w - 300, y + 30, "BITCOIN, $ - FALLING", 2, MUTED)


def draw_panel(p, x, y, w, h, story):
    """One story card: kicker, icon, headline, deck, source."""
    frame(p, x, y, w, h, story["colour"])
    p.put_text(x + 14, y + 18, story["kicker"], 2, story["colour"])
    ICONS[story["icon"]](p, x + w - 66, y + 10, 1, story["colour"])
    lines = p.wrap_text(story["headline"], w - 28, 3)
    ty = y + 56
    for line in lines[:3]:
        p.put_text(x + 14, ty, line, 3, INK)
        ty += 26
    deck_y = ty + 10
    lines = p.wrap_text(story["deck"], w - 28, 2)
    ty = deck_y
    for line in lines[:4]:
        p.put_text(x + 14, ty, line, 2, MUTED)
        ty += 20
    p.put_text(x + 14, y + h - 30, story["source"], 2, story["colour"])


def build():
    """Build the front page and return PNG bytes."""
    p = Page(W, H, PAPER)
    # Masthead: paper name, the day in big type, a red rule, a strapline.
    p.centred(20, "THE FRONT PAGE", 2, INK)
    p.centred(48, "SATURDAY 5 DECEMBER 2026", 5, INK)
    p.fill(28, 106, W - 56, 4, RED)
    p.centred(120, "SIX STORIES THAT DEFINED THE DAY - FROM KYIV TO BEIRUT",
              2, MUTED)
    # Lead story, then three panels, then two wide panels.
    draw_lead(p, 28, 148, W - 56, 216)
    for i, story in enumerate(STORIES[:3]):
        draw_panel(p, 28 + i * 328, 380, 312, 264, story)
    for i, story in enumerate(STORIES[3:]):
        draw_panel(p, 28 + i * 492, 660, 476, 264, story)
    # Footer: the sources, so the picture can be checked.
    p.fill(28, 940, W - 56, 2, INK)
    p.centred(954, "SOURCES: DECRYPT - BBC - REUTERS - EU COMMISSION - AL JAZEERA",
              2, MUTED)
    p.centred(978, "ALL SIX STORIES HAPPENED OR WERE FIRST REPORTED ON 4-5 DECEMBER 2026.",
              2, MUTED)
    return png_encode(W, H, p.buf)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    png = build()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s: %d bytes" % (path, len(png)))


if __name__ == "__main__":
    main()
