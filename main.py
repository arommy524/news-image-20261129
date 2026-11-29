#!/usr/bin/env python3
"""News image: the world's news of Sunday 29 November 2026, in one image.

Draws a 1024x1024 PNG with the Python standard library only (zlib + struct
for the PNG encoder, math for circles, a hand-built 5x7 bitmap font for
text). No third-party libraries, no network, no randomness, no clock:
two runs write identical bytes.

Layout (top to bottom):
  masthead  - "THE WORLD IN ONE IMAGE" + "SUNDAY, 29 NOVEMBER 2026"
  lead      - Spain's snap general election (voting TODAY)
  grid 2x2  - Taiwan, Myanmar, Afghanistan, US Air Force Cloud One hack
  strip     - Kamchatka M6.7 quake
  footer    - sources

Stories, all reported on 29 November 2026 (sources: Reuters, AP, BBC,
The Guardian, USGS, via the morning news roundups of 29 Nov 2026):
  - Spain votes in a snap general election; polls 09:00-20:00 CET,
    38.7m eligible, 350 Congress seats; conservatives lead, far right
    could join government for the first time since Franco.
  - Taiwan local elections: KMT wins 11 of 22 mayor/county posts
    (DPP 10, 1 independent); nuclear referendum passes, 62% yes
    (7,434,677 yes vs 4,557,768 no) - restart approved.
  - Myanmar military airstrikes hit a wedding in Moe Bye (at least 21
    killed, incl. children), plus a school and a market; dozens dead.
  - Blast at a mining-explosives depot beside a school in Asadabad,
    Kunar, Afghanistan: 10 killed, 110 wounded, mostly children.
  - Hackers breach Cloud One, the US Air Force's flagship cloud
    platform (Reuters, Friday).
  - M6.7 earthquake strikes Kamchatka (01:15 local, 29 Nov), deep
    at ~188 km; no casualties reported (USGS, green alert).
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
NAVY = (13, 22, 43)        # page background
NAVY2 = (18, 32, 58)       # panel background
PANEL = (26, 44, 74)       # story panel
PANEL2 = (31, 52, 86)      # story panel alt
INK = (242, 247, 255)      # main text
SUB = (199, 210, 224)      # secondary text
MUTE = (140, 158, 182)     # small labels
RED = (229, 72, 77)        # lead accent
GOLD = (245, 185, 66)      # masthead rule / tag
TEAL = (45, 212, 191)      # accent 2
BLUE = (96, 165, 250)      # accent 3
ORANGE = (251, 146, 60)    # accent 4
PURPLE = (196, 141, 255)   # accent 5
WHITE = (255, 255, 255)
LINE = (58, 82, 122)       # hairlines

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '1' = ink. Uppercase + digits + punctuation.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '·': ("00000", "00000", "01100", "01100", "00000", "00000", "00000"),
}


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        for i in range(w * h):
            self.px[i * 3] = bg[0]
            self.px[i * 3 + 1] = bg[1]
            self.px[i * 3 + 2] = bg[2]

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = c[0]
                self.px[i + 1] = c[1]
                self.px[i + 2] = c[2]

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x0 + a, y0 + b, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        if fill:
            for yy in range(cy - r, cy + r + 1):
                d2 = r * r - (yy - cy) ** 2
                if d2 < 0:
                    continue
                dx = int(d2 ** 0.5)
                self.rect(cx - dx, yy, dx * 2 + 1, 1, c)
        else:
            steps = max(8, int(2 * math.pi * r))
            for k in range(steps):
                a = 2 * math.pi * k / steps
                self.set(cx + int(r * math.cos(a)),
                         cy + int(r * math.sin(a)), c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts

        def edge(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)

        for y in range(ay, cy + 1):
            if y < by:
                xa = edge(ax, ay, bx, by, y)
                xb = edge(ax, ay, cx, cy, y)
            else:
                xa = edge(bx, by, cx, cy, y)
                xb = edge(ax, ay, cx, cy, y)
            x0i, x1i = int(min(xa, xb)), int(max(xa, xb))
            self.rect(x0i, y, x1i - x0i + 1, 1, c)

    # ---- text ----
    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def draw_text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            g = FONT.get(ch.upper(), FONT['?'])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def draw_text_center(self, y, s, scale, c, cx0=0, cx1=None):
        if cx1 is None:
            cx1 = self.w
        w = self.text_width(s, scale)
        self.draw_text(cx0 + (cx1 - cx0 - w) // 2, y, s, scale, c)

    def wrap(self, s, scale, maxw):
        """Word-wrap s into lines fitting maxw pixels."""
        words = s.split(' ')
        lines = []
        cur = ''
        for wd in words:
            trial = (cur + ' ' + wd).strip()
            if self.text_width(trial, scale) <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


# ---------------------------------------------------------------- icons
def icon_ballot(cv, x, y, s, c):
    cv.rect(x, y + s // 3, s, s * 2 // 3, c)
    cv.rect(x + s // 6, y, s * 2 // 3, s // 3, c)
    cv.rect(x + s // 4, y + s // 6, s // 2, s // 8, NAVY2)
    cv.line(x + s // 5, y + s * 3 // 5, x + s * 2 // 5, y + s * 4 // 5,
            WHITE, 4)
    cv.line(x + s * 2 // 5, y + s * 4 // 5, x + s * 4 // 5, y + s // 3,
            WHITE, 4)


def icon_globe(cv, x, y, s, c):
    cv.circle(x + s // 2, y + s // 2, s // 2, c)
    cv.circle(x + s // 2, y + s // 2, s // 2 - 4, NAVY2, fill=False)
    cv.vline(x + s // 2, y + 2, s - 4, NAVY2, 3)
    cv.hline(x + 2, y + s // 2, s - 4, NAVY2, 3)


def icon_burst(cv, x, y, s, c):
    cx, cy = x + s // 2, y + s // 2
    cv.circle(cx, cy, s // 5, c)
    for k in range(8):
        a = math.pi * k / 4
        x1 = cx + int(0.28 * s * math.cos(a))
        y1 = cy + int(0.28 * s * math.sin(a))
        x2 = cx + int(0.5 * s * math.cos(a))
        y2 = cy + int(0.5 * s * math.sin(a))
        cv.line(x1, y1, x2, y2, c, 5)


def icon_school(cv, x, y, s, c):
    cv.rect(x + s // 6, y + s // 2, s * 2 // 3, s // 2, c)
    cv.triangle(x, y + s // 2, x + s // 2, y, x + s, y + s // 2, c)
    cv.rect(x + s * 5 // 12, y + s * 2 // 3, s // 6, s // 3, NAVY2)


def icon_cloud(cv, x, y, s, c):
    cv.circle(x + s // 3, y + s // 2, s // 4, c)
    cv.circle(x + s * 2 // 3, y + s // 2, s // 4, c)
    cv.circle(x + s // 2, y + s // 3, s // 4, c)
    cv.rect(x + s // 6, y + s // 2, s * 2 // 3, s // 4, c)
    cv.rect(x + s // 4, y + s * 3 // 4, s // 2, 4, RED)


def icon_quake(cv, x, y, s, c):
    pts = [(0, 60), (15, 60), (25, 30), (35, 80), (45, 45), (55, 70),
           (65, 20), (75, 65), (85, 60), (100, 60)]
    for (px0, py0), (px1, py1) in zip(pts, pts[1:]):
        cv.line(x + px0 * s // 100, y + py0 * s // 100,
                x + px1 * s // 100, y + py1 * s // 100, c, 4)


# ---------------------------------------------------------------- layout
def draw(cv):
    # page background with a subtle top glow
    for y in range(0, 150):
        t = y / 150.0
        c = (int(NAVY[0] + (NAVY2[0] - NAVY[0]) * (1 - t)),
             int(NAVY[1] + (NAVY2[1] - NAVY[1]) * (1 - t)),
             int(NAVY[2] + (NAVY2[2] - NAVY[2]) * (1 - t)))
        cv.hline(0, y, W, c)

    # ---- masthead ----
    cv.draw_text_center(26, "THE WORLD IN ONE IMAGE", 3, GOLD)
    cv.draw_text_center(62, "SUNDAY, 29 NOVEMBER 2026", 7, INK)
    cv.hline(72, 128, 880, RED, 5)
    cv.hline(72, 137, 880, LINE, 2)

    # ---- lead: Spain ----
    lx, ly, lw, lh = 32, 158, 960, 330
    cv.rect(lx, ly, lw, lh, PANEL)
    cv.rect(lx, ly, 10, lh, RED)
    cv.rect(lx + 28, ly + 28, 130, 130, NAVY2)
    icon_ballot(cv, lx + 28 + 16, ly + 28 + 16, 98, RED)
    cv.draw_text(lx + 188, ly + 30, "LEAD  ·  EUROPE", 3, RED)
    cv.draw_text(lx + 188, ly + 66, "SPAIN VOTES IN", 6, INK)
    cv.draw_text(lx + 188, ly + 114, "SNAP ELECTION", 6, INK)
    sub = cv.wrap("38.7m voters choose 350 seats - conservatives lead, "
                  "far right could join government for the first time "
                  "since Franco", 3, lw - 56)
    yy = ly + 176
    for ln in sub:
        cv.draw_text(lx + 28, yy, ln, 3, SUB)
        yy += 30
    cv.draw_text(lx + 28, ly + 288,
                 "POLLS OPEN 09:00 - 20:00 CET  ·  RESULTS TONIGHT", 3, GOLD)

    # ---- grid 2x2 ----
    gx, gy = 32, 512
    cw, chh = 472, 182
    gap = 16
    stories = [
        ("TAIWAN", "ASIA", GOLD, icon_globe,
         "KMT WINS LOCAL POLLS",
         "Nuclear restart wins 62% yes vote"),
        ("MYANMAR", "ASIA", ORANGE, icon_burst,
         "AIRSTRIKES HIT WEDDING",
         "21 killed at wedding, dozens dead"),
        ("AFGHANISTAN", "ASIA", TEAL, icon_school,
         "BLAST BESIDE SCHOOL",
         "10 killed, 110 hurt, mostly children"),
        ("UNITED STATES", "TECH", BLUE, icon_cloud,
         "AIR FORCE CLOUD HACKED",
         "Hackers breach Cloud One: Reuters"),
    ]
    for i, (place, tag, acc, icon, head, sub) in enumerate(stories):
        cx = gx + (i % 2) * (cw + gap)
        cy = gy + (i // 2) * (chh + gap)
        cv.rect(cx, cy, cw, chh, PANEL2 if i % 2 else PANEL)
        cv.rect(cx, cy, cw, 6, acc)
        cv.draw_text(cx + 18, cy + 16, place + "  ·  " + tag, 2, acc)
        cv.draw_text(cx + 18, cy + 44, head, 3, INK)
        cv.rect(cx + 18, cy + 92, 72, 72, NAVY2)
        icon(cv, cx + 18 + 9, cy + 92 + 9, 54, acc)
        subs = cv.wrap(sub, 3, cw - 18 - 72 - 18 - 18)
        yy = cy + 96
        for ln in subs:
            cv.draw_text(cx + 18 + 72 + 18, yy, ln, 3, SUB)
            yy += 28

    # ---- quake strip ----
    qy = 512 + 2 * 182 + 16
    cv.rect(32, qy, 960, 78, NAVY2)
    cv.rect(32, qy, 10, 78, PURPLE)
    icon_quake(cv, 32 + 24, qy + 12, 54, PURPLE)
    cv.draw_text(32 + 100, qy + 16, "ALSO  ·  M6.7 QUAKE RATTLES KAMCHATKA",
                 3, INK)
    cv.draw_text(32 + 100, qy + 46,
                 "Deep quake, 188 km down - no casualties", 3, SUB)

    # ---- footer ----
    cv.draw_text_center(986,
                        "SOURCES: REUTERS  ·  AP  ·  BBC  ·  THE GUARDIAN  ·  USGS",
                        2, MUTE)


# ---------------------------------------------------------------- PNG
def png_bytes(cv):
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    idat = zlib.compress(bytes(raw), 9)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", idat) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = Canvas(W, H, NAVY)
    draw(cv)
    data = png_bytes(cv)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
