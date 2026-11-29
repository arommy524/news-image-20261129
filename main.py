#!/usr/bin/env python3
"""News image: the world's news of Sunday 29 November 2026, in one image.
RESULTS EDITION - built overnight into Monday 30 November, with the
results of the day's three big set-pieces: Spain's snap election (PP
wins 133 seats, right bloc 187, Sanchez concedes), the OPEC+ decision
(Q1 2027 output held flat) and the Qatar Grand Prix (Antonelli wins),
plus Italy's fourth straight Davis Cup (2-1 over Spain).

Draws a 1024x1024 PNG with the Python standard library only (zlib + struct
for the PNG encoder, math for circles, a hand-built 5x7 bitmap font for
text). No third-party libraries, no network, no randomness, no clock:
two runs write identical bytes.

Layout (top to bottom):
  top bar   - "THE WORLD IN ONE DAY - RESULTS EDITION" + "33 DATED STORIES - 10 REGIONS"
  title     - "SUNDAY 29 NOVEMBER 2026" + subhead
  numbers   - 6 big exact numbers (PP 133, PSOE 115, Vox 52, right bloc
              187, Brent 95.44, Antonelli's +31.476s gap)
  tabs      - 10 regions with story counts
  timeline  - the day in time (LOCAL times, verified)
  rows      - 14 numbered picture stories: 3 large, 4 + 4 medium,
              3 small + world map with pins
  also      - 19 more dated stories, dense 3-column list (33 total)
  date check- what CONFIRMED / REPORTED / CLAIM mean, what is excluded
              as other days' news, what came in overnight
  footer    - sources

Every story was verified against a live news source on 29-30 Nov 2026
(Interior Ministry via The Spain Times, EFE, Reuters, Bloomberg, AP,
AFP, BBC, El Pais, ABC, CEC, USGS, NASA, SWI, ATP, FIA, Autosport,
Chess.com, UN News). Numbers are exact; where a figure could not be
verified it was dropped or marked CLAIM. Times in the timeline are
LOCAL times at the place of the event (verified: Spain polls 09:00
CET, Davis Cup final 15:00 CET, Qatar GP 19:00 Lusail, LA quake
09:30 PT, Kamchatka quake 01:15 local, Taiwan final count 00:14
Taipei, Spain count 97.4% at 22:27 UTC). Spain's count is provisional
(97.4% counted, seats can still move by one or two); the win itself
is confirmed - Sanchez conceded. OPEC+ is REPORTED, not CONFIRMED:
Reuters and Bloomberg report agreement in principle to hold Q1 2027
targets; no official OPEC statement had been published at build time.
Excluded as other days' news: USAF Cloud One breach (Fri 27 Nov),
Thursday Hormuz blast (26 Nov), Benghazi sea-drone strike (22 Nov),
DRC Ebola (Thu 26), COP31 (Sun 22), Kenya Mackenzie verdict (Fri 27).
The two Hormuz tankers are unnamed; the mine story is the IRGC's word
alone (US CENTCOM calls it a fabrication). Results that came in
overnight: Spain PP 133, Davis Cup Italy 2-1, Qatar GP Antonelli.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (245, 238, 220)    # page background (cream)
PANEL = (255, 252, 245)    # story card
PANEL2 = (238, 228, 205)   # alt card / strip
TABBG = (230, 220, 195)    # region tab
INK = (24, 24, 22)         # main text
SUB = (74, 68, 58)         # secondary text
MUTE = (128, 118, 100)     # small labels
RED = (178, 34, 34)        # brick red accent
GOLD = (176, 124, 24)      # gold accent
TEAL = (0, 122, 110)       # accent 2
BLUE = (36, 90, 160)       # accent 3
ORANGE = (214, 96, 24)     # accent 4
PURPLE = (110, 70, 150)    # accent 5
GREEN = (46, 125, 50)      # accent 6
WHITE = (255, 255, 255)
LINE = (190, 175, 150)     # hairlines
SKY = (198, 224, 238)      # scene sky
SEA = (120, 170, 205)      # scene sea
LAND = (198, 180, 130)     # map land
MAPBG = (210, 222, 228)    # map sea background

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

    def ellipse(self, cx, cy, rx, ry, c):
        if rx <= 0 or ry <= 0:
            return
        for yy in range(cy - ry, cy + ry + 1):
            t = (yy - cy) / float(ry)
            if abs(t) > 1:
                continue
            dx = int(rx * math.sqrt(1 - t * t))
            self.rect(cx - dx, yy, dx * 2 + 1, 1, c)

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


# ---------------------------------------------------------------- scenes
# Simple flat scenes: a few rectangles/circles/triangles, no detail.
def scene(cv, x, y, w, h, kind, acc):
    cv.rect(x, y, w, h, SKY)
    if kind == 'ballot':
        cv.rect(x, y, w, h // 4, RED)
        cv.rect(x, y + h // 4, w, h // 8, (245, 200, 60))
        cv.rect(x, y + 3 * h // 8, w, h // 4, RED)
        bw, bh = w // 3, h // 2
        bx, by = x + w // 2 - bw // 2, y + h - bh - 2
        cv.rect(bx, by, bw, bh, INK)
        cv.rect(bx + bw // 4, by - 4, bw // 2, 5, INK)
        cv.line(bx + 4, by + bh // 2, bx + bw // 3, by + bh - 5, WHITE, 3)
        cv.line(bx + bw // 3, by + bh - 5, bx + bw - 4, by + 5, WHITE, 3)
    elif kind == 'tanker':
        cv.rect(x, y + 3 * h // 5, w, 2 * h // 5, SEA)
        cv.rect(x + w // 6, y + h // 3, w * 2 // 3, h // 4, INK)
        cv.rect(x + w * 2 // 3, y + h // 6, w // 8, h // 4, INK)
        cv.circle(x + w // 3, y + h // 5, h // 8, (120, 120, 120))
        cv.circle(x + w // 2, y + h // 8, h // 7, (150, 150, 150))
        cv.circle(x + w * 2 // 3, y + h // 5, h // 8, (120, 120, 120))
    elif kind == 'chart':
        cv.rect(x, y, w, h, PANEL2)
        bw = w // 4
        cv.rect(x + w // 6, y + h // 4, bw, 3 * h // 4 - 4, TEAL)
        cv.rect(x + w // 2, y + h // 2, bw, h // 2 - 4, (150, 140, 120))
        cv.hline(x + 4, y + h - 4, w - 8, INK, 2)
        cv.draw_text(x + w // 6 + 2, y + 2, "YES", 1, TEAL)
        cv.draw_text(x + w // 2 + 2, y + 2, "NO", 1, SUB)
    elif kind == 'bars':
        cv.rect(x, y, w, h, PANEL2)
        bw = w // 5
        cv.rect(x + w // 8, y + h // 5, bw, 4 * h // 5 - 4, BLUE)
        cv.rect(x + w // 8 + bw + 6, y + h // 2, bw, h // 2 - 4,
                (150, 140, 120))
        cv.rect(x + w // 8 + 2 * (bw + 6), y + 3 * h // 5, bw,
                2 * h // 5 - 4, ORANGE)
        cv.hline(x + 4, y + h - 4, w - 8, INK, 2)
    elif kind == 'rotate':
        cx, cy = x + w // 2, y + h // 2
        r = min(w, h) // 2 - 4
        cv.circle(cx, cy, r, acc, fill=False)
        cv.triangle(cx + r - 2, cy - 8, cx + r + 8, cy, cx + r - 2, cy + 8,
                    acc)
        cv.triangle(cx - r + 2, cy - 8, cx - r - 8, cy, cx - r + 2, cy + 8,
                    acc)
    elif kind == 'school':
        cv.rect(x, y + h // 2, w, h // 2, (200, 180, 140))
        cv.triangle(x, y + h // 2, x + w // 2, y + h // 8, x + w,
                    y + h // 2, RED)
        cv.rect(x + w // 2 - 4, y + 2 * h // 3, 8, h // 3, INK)
        cv.circle(x + w // 4, y + h // 4, h // 8, ORANGE)
        cv.circle(x + 3 * w // 4, y + h // 5, h // 7, ORANGE)
    elif kind == 'burst':
        cx, cy = x + w // 2, y + h // 2
        cv.circle(cx, cy, h // 6, ORANGE)
        for k in range(8):
            a = math.pi * k / 4
            x1 = cx + int(0.22 * h * math.cos(a))
            y1 = cy + int(0.22 * h * math.sin(a))
            x2 = cx + int(0.48 * h * math.cos(a))
            y2 = cy + int(0.48 * h * math.sin(a))
            cv.line(x1, y1, x2, y2, ORANGE, 4)
        cv.circle(cx, cy, h // 10, RED)
    elif kind == 'clinic':
        cv.rect(x + w // 6, y + h // 4, w * 2 // 3, 3 * h // 4, WHITE)
        cv.rect(x + w // 2 - 3, y + h // 3, 6, h // 3, RED)
        cv.rect(x + w // 2 - h // 8, y + h // 3 + h // 9, h // 4, 6, RED)
        cv.rect(x, y + h - 6, w, 6, GREEN)
    elif kind == 'missile':
        cv.line(x + w // 6, y + 4 * h // 5, x + 3 * w // 4, y + h // 5,
                INK, 4)
        cv.triangle(x + 3 * w // 4, y + h // 5 - 6, x + 3 * w // 4 + 10,
                    y + h // 5, x + 3 * w // 4, y + h // 5 + 6, RED)
        cx, cy = x + w // 5, y + h // 4
        cv.circle(cx, cy, h // 8, ORANGE)
        for k in range(6):
            a = math.pi * k / 3
            cv.line(cx + int(0.15 * h * math.cos(a)),
                    cy + int(0.15 * h * math.sin(a)),
                    cx + int(0.35 * h * math.cos(a)),
                    cy + int(0.35 * h * math.sin(a)), ORANGE, 3)
        cv.hline(x, y + h - 4, w, INK, 2)
    elif kind == 'drones':
        for i, (dx, dy) in enumerate([(0.2, 0.3), (0.5, 0.55), (0.8, 0.25)]):
            px, py = x + int(w * dx), y + int(h * dy)
            cv.circle(px, py, 4, INK)
            cv.hline(px - 8, py - 6, 16, INK, 2)
            cv.hline(px - 8, py + 6, 16, INK, 2)
        cv.rect(x, y + 4 * h // 5, w, h // 5, (180, 165, 130))
    elif kind == 'quake':
        cv.rect(x, y + 3 * h // 5, w, 2 * h // 5, (180, 165, 130))
        cv.rect(x + w // 8, y + h // 4, w // 6, 2 * h // 5, INK)
        cv.rect(x + w // 2, y + h // 3, w // 6, h // 3, INK)
        cv.rect(x + 3 * w // 4, y + h // 5, w // 8, 2 * h // 5, INK)
        pts = [(0, 50), (20, 50), (30, 20), (40, 80), (50, 45), (60, 70),
               (70, 15), (80, 65), (90, 50), (100, 50)]
        for (px0, py0), (px1, py1) in zip(pts, pts[1:]):
            cv.line(x + px0 * w // 100, y + py0 * h // 100,
                    x + px1 * w // 100, y + py1 * h // 100, PURPLE, 3)
    elif kind == 'vote':
        cv.rect(x, y, w, h, PANEL2)
        for i in range(4):
            bx = x + 6 + i * (w - 12) // 4
            cv.rect(bx, y + h // 3, (w - 12) // 4 - 6, h // 3, WHITE)
            cv.rect(bx, y + h // 3, (w - 12) // 4 - 6, 3, acc)
        cv.hline(x + 4, y + 4 * h // 5, w - 8, INK, 2)
    elif kind == 'crowd':
        for i in range(6):
            px = x + 8 + i * (w - 16) // 6
            cv.circle(px, y + 3 * h // 5, h // 8, INK)
            cv.rect(px - h // 8, y + 3 * h // 5 + h // 8, h // 4, h // 4,
                    INK)
        cv.circle(x + w // 2, y + h // 4, h // 5, (160, 160, 160))
        cv.circle(x + w // 3, y + h // 3, h // 6, (180, 180, 180))
        cv.circle(x + 2 * w // 3, y + h // 3, h // 6, (180, 180, 180))
    elif kind == 'tennis':
        cv.rect(x, y, w, h, (90, 160, 90))
        cv.hline(x, y + h // 2, w, WHITE, 2)
        cv.vline(x + w // 2, y, h, WHITE, 2)
        cv.circle(x + w // 4, y + h // 4, h // 5, (240, 230, 60))
        cv.circle(x + 3 * w // 4, y + 3 * h // 4, h // 6, (240, 230, 60))
    elif kind == 'flag':
        sq = max(6, min(w // 8, h // 2))
        for r in range((h + sq - 1) // sq):
            for c in range((w + sq - 1) // sq):
                col = INK if (r + c) % 2 == 0 else WHITE
                cv.rect(x + c * sq, y + r * sq,
                        min(sq, w - c * sq), min(sq, h - r * sq), col)


# ---------------------------------------------------------------- data
# Picture stories: num, place, region, accent, scene, headline lines,
# body, why-it-matters, source, status tag.
ROW_A = [
    dict(num=1, place="SPAIN", region="EUROPE", acc=RED, scene="ballot",
         head=["PP WINS SPAIN:", "133 SEATS"],
         body="PP 133, PSOE 115, VOX 52. BLOC 187 BEATS 176. "
              "SANCHEZ CONCEDES.",
         why="PP 32.6%, PSOE 28.9%, VOX 16.1%. 97.4% COUNTED.",
         source="INTERIOR MINISTRY · EFE", tag="CONFIRMED"),
    dict(num=2, place="THE GULF", region="MIDDLE EAST", acc=ORANGE,
         scene="tanker",
         head=["OPEC+ HOLDS OIL", "OUTPUT FLAT"],
         body="Q1 2027 OUTPUT HELD FLAT. BRENT 95.44. "
              "CAPACITY ROW DELAYS.",
         why="IRAN WAR KEEPS 4M BPD OFF THE MARKET.",
         source="REUTERS · BLOOMBERG", tag="REPORTED"),
    dict(num=3, place="TAIWAN", region="ASIA-PACIFIC", acc=TEAL,
         scene="chart",
         head=["TAIWAN VOTES YES", "TO NUCLEAR"],
         body="YES 7,434,677 (62%). KMT 11 OF 22, DPP 10. "
              "FINAL COUNT 00:14 SUN.",
         why="A REBUKE FOR THE DPP AND A NUCLEAR RESTART.",
         source="CEC · TAIPEI TIMES", tag="CONFIRMED"),
]

ROW_B = [
    dict(num=4, place="MELBOURNE", region="ASIA-PACIFIC", acc=BLUE,
         scene="bars",
         head=["COALITION SWEEPS", "VICTORIA"],
         body="COALITION WINS, ENDING 12 YEARS OF LABOR. 50 SEATS.",
         why="WILSON, 36, TO BE PREMIER.",
         source="ABC · AAP", tag="CONFIRMED"),
    dict(num=5, place="JERUSALEM", region="MIDDLE EAST", acc=PURPLE,
         scene="rotate",
         head=["NETANYAHU OFFERS", "RIVAL FIRST TURN"],
         body="NETANYAHU OFFERS RIVAL FIRST TURN AS PM.",
         why="ISRAEL'S LONGEST-SERVING PM MAY FALL.",
         source="REUTERS · CNN", tag="REPORTED"),
    dict(num=6, place="KUNAR", region="ASIA-PACIFIC", acc=RED,
         scene="school",
         head=["SCHOOL BLAST KILLS", "10, HURTS 110"],
         body="10 DEAD, 110 HURT IN SCHOOL BLAST. MOSTLY CHILDREN.",
         why="NEGLIGENCE AT A MINING DEPOT BLAMED.",
         source="AP · BBC", tag="CONFIRMED"),
    dict(num=7, place="MYANMAR", region="ASIA-PACIFIC", acc=ORANGE,
         scene="burst",
         head=["WEDDING BOMBED:", "21 KILLED"],
         body="WEDDING BOMBED. 21 KILLED, 5 CHILDREN.",
         why="60 DEAD IN THREE DAYS OF STRIKES.",
         source="AFP · BBC", tag="REPORTED"),
]

ROW_C = [
    dict(num=8, place="GAZA CITY", region="MIDDLE EAST", acc=RED,
         scene="clinic",
         head=["FUNERALS FOR TWO", "MSF WATCHMEN"],
         body="TWO MSF WATCHMEN KILLED. MSF TOLL NOW 17.",
         why="IDF SAYS HAMAS; MSF SAYS STAFF.",
         source="MSF · REUTERS", tag="REPORTED"),
    dict(num=9, place="RIYADH", region="MIDDLE EAST", acc=TEAL,
         scene="missile",
         head=["SAUDI DEFENCES", "STOP HOUTHI ATTACK"],
         body="MISSILE AT RIYADH DOWN. COALITION HITS BACK.",
         why="THE YEMEN WAR REACHES THE CAPITAL.",
         source="REUTERS · AL JAZEERA", tag="REPORTED"),
    dict(num=10, place="KYIV", region="EUROPE", acc=BLUE, scene="drones",
         head=["162 DRONES IN", "ONE NIGHT"],
         body="162 DRONES FIRED; 141 DOWNED. HITS AT 13 SITES.",
         why="THE BIGGEST BARRAGE OF THE AUTUMN.",
         source="AP · UKRAINE AF", tag="OFFICIAL"),
    dict(num=11, place="LOS ANGELES", region="AMERICAS", acc=PURPLE,
         scene="quake",
         head=["M5.0 QUAKE", "SHAKES LOS ANGELES"],
         body="M5.0 QUAKE, 40+ AFTERSHOCKS. NO MAJOR DAMAGE.",
         why="BIGGEST LA QUAKE SINCE 2014.",
         source="USGS · CNN", tag="CONFIRMED"),
]

ROW_D = [
    dict(num=12, place="BERN", region="EUROPE", acc=RED, scene="vote",
         head=["SWISS VOTE ON", "FOUR QUESTIONS"],
         body="PENSIONS, FIREWORKS, TAXES, ARMS EXPORTS. POLLS TO 12:00 CET.",
         why="", source="SWI · REUTERS", tag="CONFIRMED"),
    dict(num=13, place="TIRANA", region="EUROPE", acc=ORANGE,
         scene="crowd",
         head=["TEAR GAS AT", "TIRANA PROTEST"],
         body="THOUSANDS DEMAND RAMA QUIT. 30 HURT. PROTESTS SINCE MAY.",
         why="", source="REUTERS · AFP", tag="REPORTED"),
    dict(num=14, place="LUSAIL", region="SPORT", acc=TEAL, scene="flag",
         head=["ANTONELLI WINS", "QATAR GP"],
         body="10TH WIN OF 2026. RUSSELL +31.476, PIASTRI 3RD. "
              "VERSTAPPEN SEALS P2.",
         why="", source="FIA · AUTOSPORT", tag="CONFIRMED"),
]

# Dense list: 19 more dated stories (numbers 15-33). Each one line.
ALSO = [
    "15 EL NINO: PIURA 143MM RAIN, 400 RESCUED - AP",
    "16 PALMEIRAS WIN 4TH LIBERTADORES 1-0 - REUTERS",
    "17 BRENTFORD THRASH MAN UTD 4-0 - REUTERS",
    "18 EL HIERRO: 14 DEAD ON MIGRANT BOAT - EFE",
    "19 KARACHI COLLAPSE TOLL REACHES 11 - XINHUA",
    "20 CHESS: GUKESH-SINDAROV DRAW, 2-2 - CHESS.COM",
    "21 HONDURAS BUS PLUNGE: 9 KILLED, 28 HURT - REUTERS",
    "22 QUEENSLAND: 4 TEENS KILLED IN CRASH - AAP",
    "23 FALCON 9 TO LAUNCH CYGNUS TO ISS TODAY - NASA",
    "24 NIZHYN RESCUE ENDS: 7 DEAD, 1 SURVIVOR - AP",
    "25 HORMUZ: IRGC SAYS 2 TANKERS HIT MINES - CLAIM",
    "26 TAIPEI MAYOR CHIANG RE-ELECTED - CEC",
    "27 ECUADOR VOTES TODAY; FLOODS MOVE POLLS - EURONEWS",
    "28 BLACK FRIDAY ONLINE SALES 13.1BN USD - ADOBE",
    "29 PIRATES BOARD SHIP OFF BALHAF; 19 SAFE - UKMTO",
    "30 SEA TRIBUNAL LETS FALKLANDS OIL GO AHEAD - UN",
    "31 DAVIS CUP: ITALY BEAT SPAIN 2-1, 4TH IN A ROW - ATP",
    "32 VICTORIA: EX-PREMIER CARROLL LOSES SEAT - ABC",
    "33 UN MARKS DAY OF SOLIDARITY WITH PALESTINE - UN",
]

REGIONS = [
    ("WORLD", 1), ("EUROPE", 6), ("ASIA-PACIFIC", 8), ("MIDDLE EAST", 5),
    ("AMERICAS", 3), ("AFRICA", 1), ("BUSINESS", 2), ("SPORT", 5),
    ("SCIENCE", 1), ("WEATHER", 1),
]

NUMBERS = [
    ("133", "PP SEATS"),
    ("115", "PSOE SEATS"),
    ("52", "VOX SEATS"),
    ("187", "RIGHT BLOC"),
    ("95.44", "BRENT USD/BBL"),
    ("+31.476S", "ANTONELLI GAP"),
]

# Timeline: (time, place, event) - LOCAL times, verified.
TIMELINE = [
    ("00:14", "TAIPEI", "COUNT"),
    ("01:15", "KAMCHATKA", "QUAKE"),
    ("09:00", "MADRID", "POLLS OPEN"),
    ("09:30", "LA", "M5.0 QUAKE"),
    ("15:00", "BOLOGNA", "DAVIS CUP"),
    ("19:00", "LUSAIL", "QATAR GP"),
    ("22:27", "MADRID", "SPAIN RESULT"),
]

# Map pins: (lon, lat, number) - schematic, small offsets so close
# places (Gaza/Jerusalem, Bern/Bologna/Tirana, Kyiv, and the Gulf
# cluster Riyadh/Lusail) stay readable.
PINS = [
    (-118.2, 34.0, 11), (-3.7, 40.4, 1), (5.0, 48.5, 12),
    (51.5, 25.3, 14), (22.0, 39.0, 13), (33.0, 53.0, 10),
    (34.0, 33.0, 5), (31.0, 28.0, 8), (42.0, 20.0, 9),
    (60.0, 30.0, 2), (71.1, 34.9, 6), (97.0, 19.8, 7),
    (121.5, 25.0, 3), (145.0, -37.8, 4),
]


# ---------------------------------------------------------------- layout
def tag_row(cv, x, y, s, w):
    """Number badge + place/region label."""
    cv.rect(x, y, 16, 16, s['acc'])
    cv.draw_text_center(y + 5, str(s['num']), 1, WHITE, x, x + 16)
    cv.draw_text(x + 20, y + 5,
                 s['place'] + " · " + s['region'], 1, s['acc'])


def source_row(cv, x, y, w, s):
    cv.draw_text(x, y, s['source'], 1, MUTE)
    tw = cv.text_width(s['tag'], 1)
    cv.rect(x + w - tw - 8, y - 2, tw + 8, 11, s['acc'])
    cv.draw_text(x + w - tw - 4, y, s['tag'], 1, WHITE)


def story_card(cv, x, y, w, h, s, head_scale, scene_h, body_lines,
               body_scale=2):
    cv.rect(x, y, w, h, PANEL)
    cv.rect(x, y, w, 5, s['acc'])
    cy = y + 8
    tag_row(cv, x + 10, cy, s, w)
    cy += 16 + 4
    scene(cv, x + 10, cy, w - 20, scene_h, s['scene'], s['acc'])
    cy += scene_h + 4
    for ln in s['head']:
        cv.draw_text(x + 10, cy, ln, head_scale, INK)
        cy += 7 * head_scale + 2
    blines = cv.wrap(s['body'], body_scale, w - 20)[:body_lines]
    for ln in blines:
        cv.draw_text(x + 10, cy, ln, body_scale, SUB)
        cy += 7 * body_scale + 2
    if s.get('why'):
        why = cv.wrap(s['why'], 1, w - 20)
        if why:
            cv.draw_text(x + 10, cy, why[0], 1, s['acc'])
            cy += 9
    source_row(cv, x + 10, y + h - 13, w - 20, s)


def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, PANEL)
    cv.rect(x, y, w, 5, RED)
    cv.draw_text(x + 10, y + 9, "WHERE IT HAPPENED", 2, INK)
    mx, my = x + 8, y + 28
    mw, mh = w - 16, h - 36
    cv.rect(mx, my, mw, mh, MAPBG)

    def px(lon, lat):
        return (mx + int((lon + 180.0) / 360.0 * mw),
                my + int((75.0 - lat) / 130.0 * mh))

    def ex(lon_deg):
        return int(mw * lon_deg / 360.0)

    def ey(lat_deg):
        return int(mh * lat_deg / 130.0)

    # continents (schematic ellipses)
    for (clon, clat, rlon, rlat) in [
            (-100, 45, 34, 18), (-42, 74, 8, 6), (-60, -15, 15, 22),
            (15, 52, 13, 9), (20, 5, 17, 20), (90, 50, 38, 17),
            (105, 10, 10, 8), (134, -25, 13, 9)]:
        cx, cy = px(clon, clat)
        cv.ellipse(cx, cy, ex(rlon), ey(rlat), LAND)
    for (lon, lat, n) in PINS:
        px_, py_ = px(lon, lat)
        cv.circle(px_, py_, 6, RED)
        ns = str(n)
        cv.draw_text(px_ - cv.text_width(ns, 1) // 2, py_ - 3, ns, 1,
                     WHITE)


def draw(cv):
    M = 16
    CW = W - 2 * M
    y = 0

    # ---- top bar ----
    cv.rect(0, y, W, 22, RED)
    cv.draw_text(M, y + 7, "THE WORLD IN ONE DAY - RESULTS EDITION", 2, WHITE)
    rb = "33 DATED STORIES · 10 REGIONS"
    cv.draw_text(W - M - cv.text_width(rb, 2), y + 7, rb, 2, WHITE)
    y = 22

    # ---- title + subhead ----
    cv.draw_text_center(y + 5, "SUNDAY 29 NOVEMBER 2026", 5, INK)
    y += 5 + 35 + 3
    cv.draw_text_center(
        y, "EVERY STORY DATED TO THIS DAY · EVERY NUMBER SOURCED · "
           "NOTHING GUESSED", 2, SUB)
    y += 13 + 4

    # ---- numbers strip ----
    ny = y
    cv.rect(M, ny, CW, 40, PANEL)
    cv.rect(M, ny, CW, 2, RED)
    colw = CW // 6
    for i, (num, lab) in enumerate(NUMBERS):
        cx0 = M + i * colw
        cv.draw_text_center(ny + 6, num, 3, RED, cx0, cx0 + colw)
        cv.draw_text_center(ny + 29, lab, 1, SUB, cx0, cx0 + colw)
        if i:
            cv.vline(cx0, ny + 5, 30, LINE, 1)
    y = ny + 40 + 5

    # ---- region tabs ----
    pills = []
    for name, n in REGIONS:
        t = "%s %d" % (name, n)
        pills.append((t, cv.text_width(t, 1) + 12))
    total = sum(w for _, w in pills) + 6 * (len(pills) - 1)
    tx = M + (CW - total) // 2
    for t, pw in pills:
        cv.rect(tx, y, pw, 18, TABBG)
        cv.draw_text(tx + 6, y + 6, t, 1, INK)
        tx += pw + 6
    y += 18 + 4

    # ---- timeline ----
    ty = y
    cv.rect(M, ty, CW, 28, PANEL2)
    cv.draw_text(M + 8, ty + 4, "THE DAY IN TIME - LOCAL TIMES", 1, RED)
    ex = M + 8
    ey = ty + 16
    for i, (tm, pl, ev) in enumerate(TIMELINE):
        cv.draw_text(ex, ey, tm, 1, RED)
        ex += cv.text_width(tm + " ", 1)
        cv.draw_text(ex, ey, pl + " " + ev, 1, INK)
        ex += cv.text_width(pl + " " + ev + " ", 1)
    y = ty + 28 + 5

    # ---- picture rows ----
    # row A: 3 large
    aw = (CW - 16) // 3
    xs_a = [M, M + aw + 8, M + 2 * (aw + 8)]
    for x, s in zip(xs_a, ROW_A):
        story_card(cv, x, y, aw, 182, s, 3, 32, 3)
    y += 182 + 5

    # row B: 4 medium
    bw = (CW - 24) // 4
    xs_b = [M + i * (bw + 8) for i in range(4)]
    for x, s in zip(xs_b, ROW_B):
        story_card(cv, x, y, bw, 162, s, 2, 26, 3)
    y += 162 + 5

    # row C: 4 medium
    for x, s in zip(xs_b, ROW_C):
        story_card(cv, x, y, bw, 162, s, 2, 26, 3)
    y += 162 + 5

    # row D: 3 small + map
    for x, s in zip(xs_b[:3], ROW_D):
        story_card(cv, x, y, bw, 122, s, 2, 20, 2, body_scale=1)
    draw_map(cv, xs_b[3], y, bw, 122)
    y += 122 + 5

    # ---- also list ----
    ay = y
    cv.draw_text(M, ay, "ALSO ON SUNDAY 29 NOVEMBER - 19 MORE DATED "
                 "STORIES", 2, RED)
    ay += 18
    colw2 = CW // 3
    for i, item in enumerate(ALSO):
        col = i // 7
        r = i % 7
        cv.draw_text(M + col * colw2, ay + r * 11, item, 1, INK)
    y = ay + 7 * 11 + 4

    # ---- date check ----
    dy = y
    cv.rect(M, dy, CW, 70, PANEL2)
    cv.rect(M, dy, 5, 70, RED)
    cv.draw_text(M + 12, dy + 6, "DATE CHECK - HOW WE KNOW IT IS SUNDAY",
                 2, RED)
    dlines = [
        "CONFIRMED: OFFICIAL COUNT OR SEVERAL OUTLETS. REPORTED: ONE "
        "OUTLET. CLAIM: ONE SIDE'S WORD.",
        "LEFT OUT (NOT SUNDAY): USAF CLOUD BREACH (FRI 27) - HORMUZ "
        "BLAST (THU 26) - BENGHAZI STRIKE (22 NOV) - DRC EBOLA "
        "(THU 26) - COP31 (22 NOV) - KENYA VERDICT (FRI 27).",
        "RESULTS IN OVERNIGHT: SPAIN PP 133, DAVIS CUP ITALY 2-1, "
        "QATAR GP ANTONELLI. OPEC+ IN PRINCIPLE ONLY.",
        "EVERY STORY HAPPENED OR WAS FIRST REPORTED ON SUNDAY 29 NOV "
        "2026 (LOCAL TIME), OR CONFIRMED OVERNIGHT INTO MONDAY 30 NOV.",
    ]
    yy = dy + 24
    for ln in dlines:
        for sub in cv.wrap(ln, 1, CW - 24):
            cv.draw_text(M + 12, yy, sub, 1, SUB)
            yy += 10
    y = dy + 70 + 5

    # ---- footer ----
    cv.draw_text_center(
        y, "SOURCES: REUTERS · AP · AFP · BBC · EL PAIS · ABC · CEC · "
           "USGS · NASA · SWI · ATP · DAVIS CUP · CHESS.COM · UN · "
           "FIA · EFE · AUTOSPORT",
        1, MUTE)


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
    cv = Canvas(W, H, PAPER)
    draw(cv)
    data = png_bytes(cv)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
