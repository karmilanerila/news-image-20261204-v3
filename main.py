#!/usr/bin/env python3
"""The World in One Day -- Friday 4 December 2026.

One-page broadsheet image summing up the world's news of Friday
4 December 2026: 31 verified stories across 6 continents, 4 lead
stories with drawn scenes, a world map with story markers, a UTC
timeline, and sourced briefs. Pure standard library; draws a PNG
with a hand-built 5x7 bitmap font and vector primitives.

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py
       MF_VARIANT=<n> python3 main.py   (design variant, default 1)
Writes <out>/entry.png, byte-identical on every run.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap font, one row per int, bit 4 = leftmost column.
# Only capitals, digits and plain ASCII punctuation are needed:
# the whole page is set in capitals, broadsheet style.
FONT = {
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'D': (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    'E': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    '2': (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ',': (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ':': (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ';': (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    '?': (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    '"': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
    '-': (0, 0, 0, 0x0E, 0, 0, 0),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    '/': (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    '%': (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    '&': (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    '$': (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '#': (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    '+': (0, 0x04, 0x04, 0x0E, 0x04, 0x04, 0),
    '=': (0, 0, 0x1F, 0, 0x1F, 0, 0),
    '*': (0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0),
    '<': (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    '>': (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
}
BLANK = (0, 0, 0, 0, 0, 0, 0)


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap_text(s, max_chars):
    """Greedy word wrap; returns list of lines, each <= max_chars."""
    words = s.split(' ')
    lines, cur = [], ''
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= max_chars:
            cur += ' ' + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.pix = bytearray(bg * (w * h))

    def _clip(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h

    def set(self, x, y, c):
        if self._clip(x, y):
            i = (y * self.w + x) * 3
            self.pix[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c, fill=True):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        if fill:
            for yy in range(y0, y1):
                i = (yy * self.w + x0) * 3
                self.pix[i:i + len(row)] = row
        else:
            for xx in range(x0, x1):
                self.set(xx, y0, c)
                self.set(xx, y1 - 1, c)
            for yy in range(y0, y1):
                self.set(x0, yy, c)
                self.set(x1 - 1, yy, c)

    def hline(self, x0, x1, y, c, thick=1):
        for t in range(thick):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y + t, c)

    def vline(self, x, y0, y1, c, thick=1):
        for t in range(thick):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                self.set(x + t, y, c)

    def line(self, x0, y0, x1, y1, c, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            for t in range(thick):
                self.set(x + t, y, c)
                self.set(x, y + t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c, fill=True):
        if r <= 0:
            return
        if fill:
            for dy in range(-r, r + 1):
                dx = int((r * r - dy * dy) ** 0.5)
                self.hline(cx - dx, cx + dx, cy + dy, c)
        else:
            steps = max(8, r * 6)
            import math as _m
            for i in range(steps):
                a = 2 * _m.pi * i / steps
                self.set(int(cx + r * _m.cos(a)), int(cy + r * _m.sin(a)), c)

    def poly(self, pts, c, fill=True):
        """Fill (or outline) a polygon given as [(x, y), ...]."""
        if fill:
            ys = [p[1] for p in pts]
            for y in range(min(ys), max(ys) + 1):
                xs = []
                n = len(pts)
                for i in range(n):
                    x0, y0 = pts[i]
                    x1, y1 = pts[(i + 1) % n]
                    if (y0 <= y < y1) or (y1 <= y < y0):
                        xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
                xs.sort()
                for i in range(0, len(xs) - 1, 2):
                    self.hline(int(xs[i]), int(xs[i + 1]), y, c)
        else:
            n = len(pts)
            for i in range(n):
                self.line(pts[i][0], pts[i][1],
                          pts[(i + 1) % n][0], pts[(i + 1) % n][1], c)

    def text(self, x, y, s, scale, c):
        """Draw text at top-left (x, y); returns width in pixels."""
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, BLANK)
            for r in range(7):
                bits = g[r]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + r * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx - x - scale

    def text_c(self, cx, y, s, scale, c):
        """Centred text."""
        w = text_width(s, scale)
        return self.text(cx - w // 2, y, s, scale, c)

    def text_block(self, x, y, lines, scale, c, leading=None):
        if leading is None:
            leading = 7 * scale + 2
        for i, ln in enumerate(lines):
            self.text(x, y + i * leading, ln, scale, c)
        return y + len(lines) * leading

    def png_bytes(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.pix[y * stride:(y + 1) * stride]
        comp = zlib.compress(bytes(raw), 9)

        def chunk(tag, data):
            out = struct.pack('>I', len(data)) + tag + data
            out += struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)
            return out
        ihdr = struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0)
        return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
                + chunk(b'IDAT', comp) + chunk(b'IEND', b''))


# ---------------------------------------------------------------- schemes
SCHEMES = {
    'paper': dict(paper=(246, 241, 227), ink=(20, 20, 20),
                  navy=(27, 58, 92), red=(166, 30, 30),
                  ocean=(214, 228, 236), land=(232, 220, 192),
                  landline=(120, 110, 80), panel=(255, 253, 245),
                  faint=(120, 112, 95), gold=(176, 141, 60)),
    'navy': dict(paper=(16, 28, 48), ink=(235, 232, 220),
                 navy=(235, 232, 220), red=(232, 120, 90),
                 ocean=(24, 44, 72), land=(52, 84, 120),
                 landline=(150, 170, 200), panel=(22, 38, 64),
                 faint=(150, 160, 180), gold=(220, 180, 90)),
    'sepia': dict(paper=(238, 228, 200), ink=(60, 42, 20),
                  navy=(90, 60, 30), red=(150, 50, 30),
                  ocean=(220, 205, 170), land=(210, 185, 140),
                  landline=(140, 110, 70), panel=(245, 238, 215),
                  faint=(130, 105, 70), gold=(160, 120, 50)),
    'contrast': dict(paper=(255, 255, 255), ink=(0, 0, 0),
                     navy=(0, 0, 0), red=(200, 0, 0),
                     ocean=(235, 235, 235), land=(210, 210, 210),
                     landline=(0, 0, 0), panel=(255, 255, 255),
                     faint=(100, 100, 100), gold=(0, 0, 0)),
}

# ---------------------------------------------------------------- map data
# Rough continent outlines as (lon, lat) points, drawn from general
# geographic knowledge; schematic, not survey data.
N_AMERICA = [(-168, 66), (-158, 58), (-148, 60), (-137, 58), (-130, 54),
             (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24),
             (-105, 20), (-97, 16), (-94, 17), (-90, 14), (-86, 12),
             (-83, 9), (-80, 8), (-77, 7), (-79, 9), (-83, 10),
             (-87, 13), (-90, 14), (-92, 15), (-97, 16), (-97, 26),
             (-93, 30), (-89, 30), (-84, 30), (-81, 26), (-80, 32),
             (-76, 35), (-74, 39), (-70, 42), (-68, 44), (-65, 45),
             (-60, 47), (-55, 52), (-60, 55), (-65, 58), (-68, 58),
             (-72, 62), (-78, 62), (-85, 66), (-92, 66), (-95, 69),
             (-110, 68), (-125, 70), (-140, 70), (-155, 71), (-165, 68)]
S_AMERICA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12),
             (-72, -18), (-70, -23), (-70, -30), (-72, -37), (-73, -44),
             (-74, -50), (-70, -54), (-66, -55), (-68, -50), (-65, -45),
             (-62, -40), (-58, -34), (-52, -32), (-48, -28), (-41, -23),
             (-39, -17), (-35, -9), (-35, -6), (-40, -3), (-44, -2),
             (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11),
             (-72, 12), (-77, 8)]
AFRICA = [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15),
          (-15, 11), (-12, 8), (-8, 5), (-4, 5), (0, 6), (6, 4),
          (9, 4), (13, 0), (12, -5), (13, -10), (12, -17), (14, -22),
          (16, -28), (20, -35), (26, -34), (32, -29), (35, -24),
          (40, -16), (40, -11), (42, -4), (46, 0), (51, 2), (51, 11),
          (48, 11), (44, 11), (40, 15), (38, 18), (37, 22), (35, 28),
          (33, 31), (30, 32), (25, 32), (20, 32), (15, 32), (11, 34),
          (10, 37), (6, 37)]
EUROPE = [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
          (-2, 49), (0, 51), (3, 53), (5, 53), (8, 57), (10, 59),
          (12, 57), (18, 56), (21, 55), (24, 58), (21, 60), (18, 62),
          (12, 60), (5, 58), (5, 60), (10, 62), (13, 64), (18, 66),
          (25, 70), (30, 70), (32, 68), (35, 66), (40, 64), (45, 66),
          (48, 60), (45, 55), (40, 50), (38, 47), (35, 45), (33, 44),
          (30, 46), (28, 45), (26, 44), (23, 40), (22, 37), (26, 38),
          (28, 41), (27, 42), (23, 40), (20, 40), (19, 42), (15, 44),
          (12, 45), (8, 44), (3, 43), (0, 40), (-2, 37), (-6, 36),
          (-9, 37)]
ASIA = [(30, 41), (35, 36), (36, 36), (40, 38), (44, 39), (48, 38),
        (50, 37), (54, 37), (57, 37), (60, 38), (63, 40), (66, 40),
        (68, 42), (70, 42), (72, 44), (75, 45), (78, 46), (80, 45),
        (82, 46), (85, 48), (88, 48), (90, 50), (95, 52), (100, 53),
        (105, 55), (110, 55), (115, 53), (120, 50), (125, 48),
        (130, 45), (132, 43), (135, 43), (138, 44), (140, 40),
        (141, 45), (142, 50), (145, 55), (150, 59), (155, 60),
        (158, 62), (160, 60), (162, 58), (165, 60), (170, 62),
        (173, 64), (178, 65), (180, 66), (178, 68), (173, 70),
        (170, 70), (165, 68), (160, 69), (155, 70), (150, 70),
        (145, 72), (140, 72), (135, 72), (130, 72), (125, 73),
        (120, 73), (115, 74), (110, 74), (105, 73), (100, 75),
        (95, 76), (90, 75), (85, 75), (80, 73), (75, 72), (70, 72),
        (65, 70), (60, 69), (55, 68), (50, 68), (45, 68), (40, 67),
        (35, 67), (30, 66), (28, 62), (30, 58), (30, 55), (30, 50),
        (28, 46), (30, 41)]
AUSTRALIA = [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
             (146, -19), (142, -15), (142, -11), (141, -13), (136, -12),
             (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
             (118, -20)]
NEW_ZEALAND = [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38),
               (174, -41), (171, -42), (168, -46)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53),
      (1, 51), (-3, 50)]
JAPAN = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 35),
         (140, 38), (141, 41), (143, 42), (145, 44), (141, 45),
         (139, 41), (137, 38), (135, 35), (133, 34)]
BORNEO = [(109, 1), (111, 3), (113, 4), (116, 6), (118, 2), (117, -2),
          (115, -4), (112, -3), (110, -1)]
NEW_GUINEA = [(131, -1), (135, -2), (138, -3), (141, -3), (144, -4),
              (147, -6), (150, -8), (147, -9), (143, -8), (140, -8),
              (136, -6), (132, -4)]
SUMATRA = [(95, 5), (98, 3), (101, 0), (104, -3), (106, -6), (104, -5),
           (101, -2), (98, 2)]
JAVA = [(105, -6), (108, -7), (111, -7), (114, -8), (112, -8),
        (108, -8)]
CONTINENTS = [N_AMERICA, S_AMERICA, AFRICA, EUROPE, ASIA, AUSTRALIA,
              NEW_ZEALAND, UK, JAPAN, BORNEO, NEW_GUINEA, SUMATRA, JAVA]

# ---------------------------------------------------------------- stories
# Every story was first reported on Friday 4 December 2026, verified
# against wire and press reports (AP, BBC, Al Jazeera, Reuters,
# France 24, Yonhap, ING, ASX statements). lat/lon are approximate
# story locations for the map markers.
# fields: n, headline, summary, source, kind, lat, lon
LEADS = [
    dict(n=1, head='KYIV MOURNS 13',
         sub='KYIV KEEPS A DAY OF MOURNING FOR 13 CIVILIANS KILLED IN '
             'RUSSIAN STRIKES ON 2-3 DEC. MISSILES HIT THE CAPITAL AGAIN '
             'ON FRIDAY EVENING.',
         src='AP', kind='mourning', lat=50.45, lon=30.52),
    dict(n=2, head='PAPUA UNREST: 62 DEAD',
         sub='POLICE IN INDONESIA COUNT 62 DEAD IN DAYS OF UNREST ACROSS '
             'PAPUA, 39 OF THEM IN WAMENA. 11,111 PEOPLE DISPLACED.',
         src='AP', kind='unrest', lat=-4.10, lon=138.95),
    dict(n=3, head='SAROV: 5 KILLED IN BLAST',
         sub='A GUNPOWDER CHARGE AT A CONVENTIONAL PLANT KILLS FIVE AT '
             'RUSSIA\'S SAROV NUCLEAR CENTRE. OFFICIALS SAY NO '
             'RADIATION LEAKED.',
         src='AP', kind='blast', lat=54.93, lon=43.32),
    dict(n=4, head='JOBS SHOCK: PAYROLLS -6,000',
         sub='THE US SHED 6,000 JOBS IN NOVEMBER AGAINST 90,000 EXPECTED. '
             'NASDAQ -2.4%, KOSPI -5.1%, NVIDIA -7.8% IN THE AI ROUT.',
         src='BBC', kind='chart', lat=40.71, lon=-74.00),
]
BRIEFS = [
    dict(n=5, head='HORMUZ: 3 MORE TANKERS CLAIMED MINED',
         src='REUTERS', kind='ship', lat=26.50, lon=56.25),
    dict(n=6, head='GAZA FORCE WITHIN 30-60 DAYS',
         src='AP', kind='helmet', lat=31.28, lon=34.25),
    dict(n=7, head='KIM RETURNS HOME FROM CHINA',
         src='AP', kind='plane', lat=39.90, lon=116.40),
    dict(n=8, head='YOON SENTENCE CUT 30 TO 23 YEARS',
         src='AL JAZEERA', kind='court', lat=37.57, lon=126.98),
    dict(n=9, head='DUTERTE TESTIFIES AT IMPEACHMENT TRIAL',
         src='AP', kind='court', lat=14.60, lon=120.98),
    dict(n=10, head='MYANMAR PROTESTS ICJ GENOCIDE RULING',
         src='AL JAZEERA', kind='protest', lat=16.80, lon=96.15),
    dict(n=11, head='REKO DIQ ATTACK IN PAKISTAN',
         src='BARRICK', kind='drill', lat=29.10, lon=62.00),
    dict(n=12, head='RBI HIKES RATE TO 6.00%',
         src='ING', kind='bank', lat=28.60, lon=77.20),
    dict(n=13, head='ITALY HIT BY NATIONWIDE STRIKE',
         src='OPEN CHRONICLE', kind='strike', lat=41.90, lon=12.50),
    dict(n=14, head='EU GIVES UKRAINE 1.79B EURO',
         src='OPEN CHRONICLE', kind='eu', lat=50.85, lon=4.35),
    dict(n=15, head='KREMLIN FAKE TRANSCRIPT DENOUNCED',
         src='AP', kind='doc', lat=51.50, lon=-0.12),
    dict(n=16, head='OSCE MEETING ENDS DIVIDED',
         src='OPEN CHRONICLE', kind='globe', lat=48.20, lon=16.37),
    dict(n=17, head='POLAND SEEKS MORE AIR DEFENCE',
         src='GEOPOL LENS', kind='shield', lat=52.23, lon=21.01),
    dict(n=18, head='FRANCE-LED NUCLEAR PACT SIGNED',
         src='GEOPOL LENS', kind='atom', lat=48.85, lon=2.35),
    dict(n=19, head='DEFENCE BANK CHARTER SIGNED',
         src='GEOPOL LENS', kind='vault', lat=49.61, lon=6.13),
    dict(n=20, head='WOOLWORTHS HACK: 14M RECORDS',
         src='ASX', kind='hack', lat=-33.87, lon=151.21),
    dict(n=21, head='SYDNEY BAKES AT 39C IN HEATWAVE',
         src='THE BRIEF', kind='sun', lat=-35.28, lon=149.13),
    dict(n=22, head='US VOLUNTEERING 31%, 24-YEAR HIGH',
         src='WISDOM GENERAL', kind='hands', lat=41.88, lon=-87.63),
    dict(n=23, head='TRUMP DEFENDS NVIDIA CHIEF HUANG',
         src='OPEN CHRONICLE', kind='podium', lat=38.90, lon=-77.04),
    dict(n=24, head='STATE DEPT TOP LAWYER RESIGNS',
         src='THE BRIEF', kind='door', lat=38.50, lon=-77.30),
    dict(n=25, head='CALIFORNIA STORM KILLS 3',
         src='AP', kind='storm', lat=34.05, lon=-118.25),
    dict(n=26, head='MEXICO SEEKS US TARIFF CUTS',
         src='GEOPOL LENS', kind='tag', lat=19.43, lon=-99.13),
    dict(n=27, head='CANADIAN PILOT LEAFLETS HAVANA',
         src='AP', kind='paperplane', lat=23.11, lon=-82.36),
    dict(n=28, head='GONZALEZ RETURNS TO VENEZUELA',
         src='AP', kind='home', lat=10.48, lon=-66.87),
    dict(n=29, head='LULA: BRAZIL TO NEGOTIATE ALONE',
         src='LEVEL REPORT', kind='shake', lat=-34.90, lon=-56.16),
    dict(n=30, head='CONGO REBEL VIOLENCE RAGES ON',
         src='AP', kind='flame', lat=-1.66, lon=29.22),
    dict(n=31, head='GAMBIA VOTES WITH MARBLES',
         src='WISDOM GENERAL', kind='ballot', lat=13.45, lon=-16.58),
]
# Timeline: (UTC hour as float, short label). Only times the wires
# themselves stamped; the two all-day items are drawn as bands.
TIMELINE = [
    (5.8333, 'WOOLWORTHS'),
    (13.50, 'US JOBS'),
    (18.9167, 'SAROV'),
    (20.8167, 'GAZA'),
]
TIMELINE_NOTE = 'ALL DAY: KYIV MOURNS - PAPUA TOLL 62'

# ---------------------------------------------------------------- icons
def _tri(cv, x, y, s, c):
    cv.poly([(x + s // 2, y), (x, y + s), (x + s, y + s)], c)


def icon(cv, kind, x, y, s, c):
    """Draw a small pictogram of side s at (x, y)."""
    u = max(1, s // 10)
    if kind == 'blast':
        cx, cy, r = x + s // 2, y + s // 2, s // 2 - u
        for k in range(8):
            import math as _m
            a = _m.pi * k / 4
            cv.line(cx, cy, int(cx + r * _m.cos(a)),
                    int(cy + r * _m.sin(a)), c, u)
        cv.circle(cx, cy, max(1, r // 3), c)
    elif kind == 'mourning':
        cv.vline(x + s // 2, y + u, y + s - u * 2, c, u)
        cv.rect(x + s // 2 - 2 * u, y + s - 2 * u, 4 * u, 2 * u, c)
        cv.circle(x + s // 2, y + u, u, c)
        cv.line(x + s // 2 - 3 * u, y + u, x + s // 2 + 3 * u, y + u, c, u)
    elif kind == 'unrest':
        for i in range(3):
            bx = x + i * (s // 3)
            cv.rect(bx + u, y + s // 2, s // 4, s // 2 - u, c)
            _tri(cv, bx, y + s // 4, s // 4, c)
        cv.line(x + s // 4, y + u, x + s // 2, y + s // 4, c, u)
        cv.line(x + s // 2, y + u, x + 3 * s // 4, y + s // 4, c, u)
    elif kind == 'chart':
        cv.vline(x + u, y + u, y + s - u, c, u)
        cv.hline(x + u, x + s - u, y + s - u, c, u)
        pts = [(x + 2 * u, y + 3 * u), (x + 4 * u, y + 5 * u),
               (x + 6 * u, y + 4 * u), (x + 8 * u, y + 8 * u)]
        for a, b in zip(pts, pts[1:]):
            cv.line(a[0], a[1], b[0], b[1], c, u)
    elif kind == 'ship':
        cv.rect(x + u, y + 6 * u, 8 * u, 2 * u, c)
        cv.rect(x + 3 * u, y + 4 * u, 3 * u, 2 * u, c)
        cv.line(x + 4 * u, y + 4 * u, x + 4 * u, y + 2 * u, c, u)
        cv.line(x + 2 * u, y + 9 * u, x + 8 * u, y + 9 * u, c, u)
    elif kind == 'helmet':
        cx, cy = x + s // 2, y + s // 2
        cv.circle(cx, cy, 4 * u, c, fill=False)
        cv.hline(x + u, x + s - u, cy + u, c, u)
        cv.rect(x + 2 * u, cy + 2 * u, 6 * u, u, c)
    elif kind == 'plane':
        cv.line(x + u, y + s // 2, x + s - u, y + s // 2, c, u * 2)
        cv.line(x + 3 * u, y + 2 * u, x + 5 * u, y + s // 2, c, u)
        cv.line(x + 3 * u, y + 8 * u, x + 5 * u, y + s // 2, c, u)
        cv.line(x + 7 * u, y + 3 * u, x + 8 * u, y + s // 2, c, u)
    elif kind == 'court':
        cv.vline(x + s // 2, y + u, y + s - 2 * u, c, u)
        cv.hline(x + 2 * u, x + s - 2 * u, y + u, c, u)
        cv.hline(x + 2 * u, x + s - 2 * u, y + s - 2 * u, c, u)
        cv.rect(x + s // 2 - 2 * u, y + 3 * u, 4 * u, u, c)
    elif kind == 'protest':
        for i in range(3):
            px = x + (1 + i * 3) * u
            cv.circle(px, y + 3 * u, u, c)
            cv.rect(px - u, y + 4 * u, 2 * u, 4 * u, c)
        cv.rect(x + 2 * u, y + u, 6 * u, u, c)
    elif kind == 'drill':
        cv.line(x + 2 * u, y + 2 * u, x + 8 * u, y + 8 * u, c, u * 2)
        cv.line(x + 8 * u, y + 2 * u, x + 2 * u, y + 8 * u, c, u)
        cv.circle(x + s // 2, y + s // 2, 2 * u, c, fill=False)
    elif kind == 'bank':
        cv.hline(x + u, x + s - u, y + 2 * u, c, u)
        cv.hline(x + u, x + s - u, y + 8 * u, c, u)
        for i in range(3):
            cv.vline(x + (2 + i * 3) * u, y + 3 * u, y + 8 * u, c, u)
        _tri(cv, x + u, y + u, s - 2 * u, c)
    elif kind == 'strike':
        cv.vline(x + 3 * u, y + 2 * u, y + s - u, c, u)
        cv.rect(x + 3 * u, y + u, 5 * u, 3 * u, c, fill=False)
        cv.line(x + 3 * u, y + 2 * u, x + 8 * u, y + 2 * u, c, u)
    elif kind == 'eu':
        cv.circle(x + s // 2, y + s // 2, 4 * u, c, fill=False)
        for k in range(6):
            import math as _m
            a = _m.pi * k / 3
            cv.set(int(x + s // 2 + 2 * u * _m.cos(a)),
                   int(y + s // 2 + 2 * u * _m.sin(a)), c)
    elif kind == 'doc':
        cv.rect(x + 2 * u, y + u, 6 * u, 8 * u, c, fill=False)
        for r in range(3):
            cv.hline(x + 3 * u, x + 7 * u, y + (3 + r * 2) * u, c, u)
        cv.line(x + 3 * u, y + 8 * u, x + 7 * u, y + 8 * u, c, u)
    elif kind == 'globe':
        cv.circle(x + s // 2, y + s // 2, 4 * u, c, fill=False)
        cv.vline(x + s // 2, y + u, y + s - u, c, u)
        cv.hline(x + u, x + s - u, y + s // 2, c, u)
    elif kind == 'shield':
        cv.poly([(x + s // 2, y + u), (x + s - u, y + 3 * u),
                 (x + s - u, y + 6 * u), (x + s // 2, y + s - u),
                 (x + u, y + 6 * u), (x + u, y + 3 * u)], c, fill=False)
    elif kind == 'atom':
        cx, cy = x + s // 2, y + s // 2
        cv.circle(cx, cy, u, c)
        for k in range(3):
            import math as _m
            a = _m.pi * k / 3
            dx, dy = int(3 * u * _m.cos(a)), int(3 * u * _m.sin(a))
            cv.circle(cx + dx, cy + dy, u, c, fill=False)
    elif kind == 'vault':
        cv.rect(x + u, y + 2 * u, 8 * u, 7 * u, c, fill=False)
        cv.circle(x + s // 2, y + s // 2 + u, 2 * u, c, fill=False)
        cv.hline(x + 2 * u, x + s - 2 * u, y + 2 * u, c, u)
    elif kind == 'hack':
        cv.rect(x + 2 * u, y + 4 * u, 6 * u, 5 * u, c, fill=False)
        cv.line(x + 3 * u, y + 4 * u, x + 3 * u, y + 2 * u, c, u)
        cv.line(x + 7 * u, y + 4 * u, x + 7 * u, y + 2 * u, c, u)
        cv.line(x + 3 * u, y + 2 * u, x + 7 * u, y + 2 * u, c, u)
        cv.circle(x + s // 2, y + 6 * u, u, c)
    elif kind == 'sun':
        cx, cy = x + s // 2, y + s // 2
        cv.circle(cx, cy, 2 * u, c)
        for k in range(8):
            import math as _m
            a = _m.pi * k / 4
            cv.line(int(cx + 3 * u * _m.cos(a)), int(cy + 3 * u * _m.sin(a)),
                    int(cx + 4 * u * _m.cos(a)), int(cy + 4 * u * _m.sin(a)),
                    c, u)
    elif kind == 'hands':
        cv.circle(x + 3 * u, y + 4 * u, 2 * u, c, fill=False)
        cv.circle(x + 7 * u, y + 4 * u, 2 * u, c, fill=False)
        cv.line(x + 3 * u, y + 6 * u, x + 7 * u, y + 6 * u, c, u)
    elif kind == 'podium':
        cv.rect(x + 3 * u, y + 5 * u, 4 * u, 4 * u, c)
        cv.hline(x + 2 * u, x + 8 * u, y + 5 * u, c, u)
        cv.circle(x + s // 2, y + 3 * u, u, c)
    elif kind == 'door':
        cv.rect(x + 2 * u, y + u, 6 * u, 8 * u, c, fill=False)
        cv.set(x + 6 * u, y + 5 * u, c)
        cv.set(x + 7 * u, y + 5 * u, c)
    elif kind == 'storm':
        cv.circle(x + 4 * u, y + 4 * u, 2 * u, c)
        cv.circle(x + 6 * u, y + 4 * u, 2 * u, c)
        for i in range(3):
            cv.line(x + (3 + i * 2) * u, y + 7 * u,
                    x + (2 + i * 2) * u, y + 9 * u, c, u)
    elif kind == 'tag':
        cv.poly([(x + u, y + 3 * u), (x + 4 * u, y + u), (x + s - u, y + u),
                 (x + s - u, y + 6 * u), (x + 4 * u, y + 6 * u)], c,
                fill=False)
        cv.circle(x + 7 * u, y + 3 * u, u, c)
    elif kind == 'paperplane':
        cv.poly([(x + u, y + 4 * u), (x + s - u, y + u), (x + 5 * u, y + 7 * u),
                 (x + 4 * u, y + 4 * u)], c, fill=False)
        cv.line(x + u, y + 4 * u, x + 5 * u, y + 7 * u, c, u)
    elif kind == 'home':
        _tri(cv, x + u, y + 3 * u, s - 2 * u, c)
        cv.rect(x + 2 * u, y + 5 * u, 6 * u, 4 * u, c, fill=False)
    elif kind == 'shake':
        cv.line(x + 2 * u, y + 5 * u, x + 4 * u, y + 5 * u, c, u)
        cv.line(x + 6 * u, y + 5 * u, x + 8 * u, y + 5 * u, c, u)
        cv.line(x + 4 * u, y + 3 * u, x + 4 * u, y + 7 * u, c, u)
        cv.line(x + 6 * u, y + 3 * u, x + 6 * u, y + 7 * u, c, u)
    elif kind == 'flame':
        cx = x + s // 2
        cv.poly([(cx, y + u), (cx + 3 * u, y + 5 * u),
                 (cx + u, y + 6 * u), (cx + 2 * u, y + s - u),
                 (cx - 2 * u, y + s - u), (cx - u, y + 6 * u),
                 (cx - 3 * u, y + 5 * u)], c)
    elif kind == 'ballot':
        cv.rect(x + u, y + 2 * u, 8 * u, 7 * u, c, fill=False)
        cv.circle(x + s // 2, y + 5 * u, 2 * u, c)
        cv.hline(x + 2 * u, x + s - 2 * u, y + 2 * u, c, u)
    else:
        cv.circle(x + s // 2, y + s // 2, 3 * u, c, fill=False)


# ---------------------------------------------------------------- layout
def _lonlat(lon, lat, box):
    x0, y0, w, h = box
    fx = (lon + 180.0) / 360.0
    fy = (75.0 - lat) / 130.0
    return (int(x0 + fx * w), int(y0 + fy * h))


def draw_map(cv, box, sc, stories, show_numbers=True):
    x0, y0, w, h = box
    cv.rect(x0, y0, w, h, sc['ocean'])
    # graticule
    for lon in range(-150, 181, 30):
        px, _ = _lonlat(lon, 75, box)
        cv.vline(px, y0, y0 + h - 1, sc['landline'])
    for lat in (60, 30, 0, -30):
        _, py = _lonlat(0, lat, box)
        cv.hline(x0, x0 + w - 1, py, sc['landline'])
    for poly in CONTINENTS:
        pts = [_lonlat(lon, lat, box) for lon, lat in poly]
        cv.poly(pts, sc['land'])
        cv.poly(pts, sc['landline'], fill=False)
    # continent labels
    for label, lon, lat in [('NORTH AMERICA', -100, 55),
                            ('SOUTH AMERICA', -60, -15),
                            ('AFRICA', 20, 5),
                            ('EUROPE', 5, 63),
                            ('ASIA', 90, 55),
                            ('OCEANIA', 140, -25)]:
        px, py = _lonlat(lon, lat, box)
        cv.text_c(px, py - 4, label, 1, sc['faint'])
    # markers
    for st in stories:
        px, py = _lonlat(st['lon'], st['lat'], box)
        if st['n'] <= 4 and show_numbers:
            cv.circle(px, py, 11, sc['red'])
            cv.circle(px, py, 9, sc['paper'])
            cv.text_c(px, py - 4, str(st['n']), 1, sc['red'])
        else:
            cv.circle(px, py, 4, sc['navy'])
            cv.circle(px, py, 2, sc['paper'])


def draw_timeline(cv, x, y, w, sc, two_row=False):
    cv.text(x, y, 'THE DAY IN UTC', 1, sc['faint'])
    cv.text(x + w - text_width(TIMELINE_NOTE, 1), y, TIMELINE_NOTE, 1,
            sc['faint'])
    line_y = y + 36
    # event labels in two staggered rows above the line
    for i, (hr, label) in enumerate(TIMELINE):
        px = x + int(hr / 24.0 * w)
        lab = '%02d:%02d %s' % (int(hr), int(round((hr % 1) * 60)), label)
        ly = y + 11 if i % 2 == 0 else y + 21
        cv.text_c(px, ly, lab, 1, sc['ink'])
    cv.hline(x, x + w - 1, line_y, sc['ink'], 2)
    for hr, label in TIMELINE:
        px = x + int(hr / 24.0 * w)
        cv.circle(px, line_y, 5, sc['red'])
        cv.circle(px, line_y, 2, sc['paper'])
    for hr in range(0, 25, 3):
        px = x + int(hr / 24.0 * w)
        cv.vline(px, line_y - 3, line_y + 3, sc['ink'], 1)
        cv.text_c(px, line_y + 6, '%02d' % hr, 1, sc['faint'])
    return line_y + 15


def draw_lead(cv, x, y, w, h, st, sc, lead_scale, icons_on):
    cv.rect(x, y, w, h, sc['panel'])
    cv.rect(x, y, w, h, sc['ink'], fill=False)
    pad = 8
    if icons_on:
        sw = min(150, w // 3)
        isz = min(sw - 2 * pad, h - 2 * pad)
        icon(cv, st['kind'], x + pad, y + pad, isz, sc['navy'])
        tx = x + sw
        tw = w - sw - pad
    else:
        tx = x + pad
        tw = w - 2 * pad
    cv.text(tx, y + 4, '%d' % st['n'], 1, sc['red'])
    max_chars = max(6, tw // (6 * lead_scale))
    lines = wrap_text(st['head'], max_chars)
    yy = y + 6 + 7
    for ln in lines[:2]:
        cv.text(tx, yy, ln, lead_scale, sc['ink'])
        yy += 7 * lead_scale + 2
    max_chars2 = max(10, tw // 12)
    sub = wrap_text(st['sub'], max_chars2)
    room = (y + h - 16 - yy) // 16
    for ln in sub[:max(1, room)]:
        cv.text(tx, yy, ln, 2, sc['ink'])
        yy += 16
    cv.text(tx, y + h - 12, 'SOURCE: ' + st['src'], 1, sc['faint'])


def draw_brief(cv, x, y, w, h, st, sc, icons_on):
    pad = 4
    if icons_on:
        isz = min(20, h - 8)
        icon(cv, st['kind'], x + pad, y + (h - isz) // 2, isz, sc['navy'])
        tx = x + pad + isz + 5
        tw = w - (tx - x) - pad
    else:
        tx = x + pad
        tw = w - 2 * pad
    max_chars = max(8, tw // 12)
    lines = wrap_text(st['head'], max_chars)
    yy = y + 3
    max_lines = 2 if h >= 38 else 1
    for ln in lines[:max_lines]:
        cv.text(tx, yy, ln, 2, sc['ink'])
        yy += 16
    cv.text(x + w - pad - text_width(st['src'], 1), y + h - 9,
            st['src'], 1, sc['faint'])


VARIANTS = {
    1: dict(leads='grid', cols=3, map_h=220, timeline=True, scheme='paper',
            n=31, lead_scale=3, icons=True, mast=6, two_row_tl=False),
    2: dict(leads='grid', cols=4, map_h=200, timeline=True, scheme='paper',
            n=31, lead_scale=3, icons=True, mast=6, two_row_tl=False),
    3: dict(leads='grid', cols=3, map_h=260, timeline=False, scheme='paper',
            n=31, lead_scale=3, icons=True, mast=6, two_row_tl=False),
    4: dict(leads='grid', cols=3, map_h=220, timeline=True, scheme='navy',
            n=31, lead_scale=3, icons=True, mast=6, two_row_tl=False),
    5: dict(leads='hero', cols=3, map_h=200, timeline=True, scheme='paper',
            n=31, lead_scale=3, icons=True, mast=6, two_row_tl=False),
    6: dict(leads='row', cols=3, map_h=200, timeline=True, scheme='paper',
            n=31, lead_scale=3, icons=True, mast=6, two_row_tl=False),
    7: dict(leads='grid', cols=2, map_h=220, timeline=True, scheme='paper',
            n=20, lead_scale=3, icons=True, mast=6, two_row_tl=False),
    8: dict(leads='grid', cols=3, map_h=220, timeline=True, scheme='paper',
            n=29, lead_scale=3, icons=True, mast=6, two_row_tl=False),
    9: dict(leads='grid', cols=3, map_h=220, timeline=True, scheme='paper',
            n=28, lead_scale=3, icons=True, mast=6, two_row_tl=False),
    10: dict(leads='grid', cols=3, map_h=220, timeline=True, scheme='paper',
             n=31, lead_scale=4, icons=True, mast=6, two_row_tl=False),
    11: dict(leads='grid', cols=3, map_h=220, timeline=True, scheme='paper',
             n=31, lead_scale=3, icons=False, mast=6, two_row_tl=False),
    12: dict(leads='grid', cols=3, map_h=220, timeline=True, scheme='sepia',
             n=31, lead_scale=3, icons=True, mast=6, two_row_tl=False),
    13: dict(leads='grid', cols=3, map_h=180, timeline=True, scheme='paper',
             n=31, lead_scale=3, icons=True, mast=6, two_row_tl=True),
    14: dict(leads='grid', cols=4, map_h=180, timeline=True, scheme='paper',
             n=30, lead_scale=3, icons=True, mast=6, two_row_tl=False),
    15: dict(leads='grid', cols=3, map_h=220, timeline=True,
             scheme='contrast', n=31, lead_scale=3, icons=True, mast=6,
             two_row_tl=False),
    16: dict(leads='grid', cols=6, map_h=200, timeline=True, scheme='paper',
             n=31, lead_scale=3, icons=True, mast=6, two_row_tl=False,
             tl_first=True),
    17: dict(leads='row', cols=4, map_h=320, timeline=True, scheme='paper',
             n=31, lead_scale=3, icons=True, mast=5, two_row_tl=False),
    18: dict(leads='row', cols=3, map_h=200, timeline=True, scheme='navy',
             n=31, lead_scale=3, icons=True, mast=6, two_row_tl=False),
}


def render(vid):
    v = VARIANTS[vid]
    sc = SCHEMES[v['scheme']]
    cv = Canvas(W, H, sc['paper'])
    mx = 16
    cw = W - 2 * mx
    n_stories = v['n']
    leads = LEADS
    briefs = BRIEFS[:n_stories - 4]
    stories = leads + briefs
    y = 12
    # ---- masthead
    cv.text_c(W // 2, y, 'THE WORLD IN ONE DAY', v['mast'], sc['ink'])
    y += 7 * v['mast'] + 8
    cv.hline(mx, W - mx - 1, y, sc['ink'], 2)
    y += 5
    cv.text(mx, y, 'FRIDAY 4 DECEMBER 2026', 3, sc['red'])
    right = '%d SOURCED STORIES - 6 CONTINENTS' % n_stories
    cv.text(W - mx - text_width(right, 2), y + 4, right, 2, sc['ink'])
    y += 7 * 3 + 5
    cv.hline(mx, W - mx - 1, y, sc['ink'], 1)
    y += 6
    # ---- timeline first (variant 16) or map first
    if v.get('tl_first') and v['timeline']:
        y = draw_timeline(cv, mx, y, cw, sc, v['two_row_tl'])
        y += 6
    # ---- map
    draw_map(cv, (mx, y, cw, v['map_h']), sc, stories)
    y += v['map_h'] + 6
    # ---- timeline
    if v['timeline'] and not v.get('tl_first'):
        y = draw_timeline(cv, mx, y, cw, sc, v['two_row_tl'])
        y += 6
    # ---- leads
    if v['leads'] == 'grid':
        lead_h = 118
        gap = 8
        lw = (cw - gap) // 2
        for i, st in enumerate(leads):
            lx = mx + (i % 2) * (lw + gap)
            ly = y + (i // 2) * (lead_h + gap)
            draw_lead(cv, lx, ly, lw, lead_h, st, sc, v['lead_scale'],
                      v['icons'])
        y += 2 * lead_h + gap + 6
    elif v['leads'] == 'row':
        lead_h = 185
        gap = 8
        lw = (cw - 3 * gap) // 4
        for i, st in enumerate(leads):
            lx = mx + i * (lw + gap)
            draw_lead_row(cv, lx, y, lw, lead_h, st, sc, v['lead_scale'],
                          v['icons'])
        y += lead_h + 6
    elif v['leads'] == 'hero':
        hero_h = 132
        draw_lead(cv, mx, y, cw, hero_h, leads[0], sc, v['lead_scale'],
                  v['icons'])
        y += hero_h + 8
        lead_h = 110
        gap = 8
        lw = (cw - 2 * gap) // 3
        for i, st in enumerate(leads[1:]):
            lx = mx + i * (lw + gap)
            draw_lead(cv, lx, y, lw, lead_h, st, sc, 2,
                      v['icons'])
        y += lead_h + 6
    # ---- briefs
    cols = v['cols']
    rows = (len(briefs) + cols - 1) // cols
    foot_h = 30
    avail = H - foot_h - y
    cell_h = avail // rows
    col_w = (cw - (cols - 1) * 8) // cols
    for i, st in enumerate(briefs):
        r, c = divmod(i, cols)
        bx = mx + c * (col_w + 8)
        by = y + r * cell_h
        if r > 0:
            cv.hline(mx, W - mx - 1, by - 1, sc['faint'], 1)
        draw_brief(cv, bx, by, col_w, cell_h - 2, st, sc, v['icons'])
    # ---- footer
    fy = H - 26
    cv.hline(mx, W - mx - 1, fy, sc['ink'], 2)
    foot = ('DATE CHECK: EVERY STORY FIRST REPORTED FRIDAY 4 DECEMBER 2026 - '
            'SOURCES: AP, BBC, AL JAZEERA, REUTERS, FRANCE 24, YONHAP, ING, ASX')
    cv.text_c(W // 2, fy + 6, foot, 1, sc['faint'])
    return cv.png_bytes()


def draw_lead_row(cv, x, y, w, h, st, sc, lead_scale, icons_on):
    """Narrow vertical lead card: scene on top, text below."""
    cv.rect(x, y, w, h, sc['panel'])
    cv.rect(x, y, w, h, sc['ink'], fill=False)
    pad = 8
    sh = 64
    if icons_on:
        icon(cv, st['kind'], x + (w - 56) // 2, y + pad, 56, sc['navy'])
    cv.text(x + pad, y + sh, '%d' % st['n'], 1, sc['red'])
    tw = w - 2 * pad
    hs = max(2, lead_scale - 1)
    max_chars = max(6, tw // (6 * hs))
    lines = wrap_text(st['head'], max_chars)
    yy = y + sh + 9
    for ln in lines[:2]:
        cv.text(x + pad, yy, ln, hs, sc['ink'])
        yy += 7 * hs + 2
    max_chars2 = max(10, tw // 12)
    sub = wrap_text(st['sub'], max_chars2)
    room = (y + h - 16 - yy) // 16
    for ln in sub[:max(0, room)]:
        cv.text(x + pad, yy, ln, 2, sc['ink'])
        yy += 16
    cv.text(x + pad, y + h - 12, 'SOURCE: ' + st['src'], 1, sc['faint'])


def main():
    vid = int(os.environ.get('MF_VARIANT', '18'))
    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR', 'out')
    os.makedirs(outdir, exist_ok=True)
    data = render(vid)
    path = os.path.join(outdir, 'entry.png')
    with open(path, 'wb') as f:
        f.write(data)
    os.chmod(path, 0o644)


if __name__ == '__main__':
    main()
