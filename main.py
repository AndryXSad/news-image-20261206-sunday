#!/usr/bin/env python3
"""The Sunday World -- one-page newspaper front page for Sunday 6 December 2026.

Pure Python standard library only (struct, zlib, os, sys). No network, no
external files, no randomness: the same input always produces the same PNG.

Writes one image to $MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png),
at most 1024x1024 pixels and at most 1 MiB.

Every story on the page is a real event of Sunday 6 December 2026 (UTC),
verified against the named source before the page was drawn. Events that
happened on another day are labelled with their own date inside the story.
"""

import os
import struct
import sys
import zlib

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 pixels, '#' = ink, '.' = paper.
FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    'a': (".....", ".....", ".####", "....#", ".####", "#...#", ".####"),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
    'g': (".....", ".###.", "#...#", "#...#", "#....", ".###.", "..#.."),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    'j': ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", ".##.."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    'q': (".....", ".####", "#...#", "#...#", ".##..", "....#", "...##"),
    'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "####.", ".#...", ".#...", ".#..#", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", "#...#", "#...#", "#...#", ".####", "...#.", ".##.."),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", ".###.", "....."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", "#...."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "#...."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
}

# All glyphs are exactly 7 rows of 5 pixels.
assert all(len(g) == 7 and all(len(r) == 5 for r in g) for g in FONT.values())

# ------------------------------------------------------------------ palette
PAPER = (247, 242, 231)   # newsprint cream
INK = (18, 18, 18)        # near-black
RED = (178, 34, 34)       # masthead / kicker red
NAVY = (16, 42, 90)       # lead illustration sky
GREEN = (27, 94, 32)      # pitch green
GOLD = (201, 162, 39)     # accent gold
GREY = (110, 108, 100)    # rules / small print
LIGHT = (233, 226, 210)   # card tint
SKY = (168, 208, 230)     # pale sky
SAND = (222, 196, 138)    # desert sand


class Canvas:
    """A plain RGB pixel buffer with tiny drawing helpers."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            if yy < 0 or yy >= self.h:
                continue
            base = (yy * self.w + max(x, 0)) * 3
            for xx in range(max(x, 0), min(x + w, self.w)):
                self.px[base], self.px[base + 1], self.px[base + 2] = c
                base += 3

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
            self.rect(x0 - t // 2, y0 - t // 2, t, t, c)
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
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill and d <= r * r:
                    self.set(xx, yy, c)
                elif not fill and abs(d - r * r) <= r:
                    self.set(xx, yy, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        # Filled triangle via scanline interpolation.
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        for y in range(ay, cy + 1):
            if by == ay:
                xa = ax
            else:
                xa = ax + (bx - ax) * (y - ay) / max(by - ay, 1)
            if cy == ay:
                xb = ax
            else:
                xb = ax + (cx - ax) * (y - ay) / max(cy - ay, 1)
            if y < by:
                x1s, x2s = xa, xb
            else:
                if cy == by:
                    xc = bx
                else:
                    xc = bx + (cx - bx) * (y - by) / max(cy - by, 1)
                x1s, x2s = xc, xb
            lo, hi = sorted([int(round(x1s)), int(round(x2s))])
            for x in range(lo, hi + 1):
                self.set(x, y, c)


# --------------------------------------------------------------------- text
def text_width(s, scale):
    return len(s) * (5 * scale + scale) - scale


def draw_text(cv, x, y, s, scale, color):
    """Draw text at scale; returns the x just past the last glyph."""
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[' '])
        for r, row in enumerate(glyph):
            for col, bit in enumerate(row):
                if bit == '#':
                    cv.rect(cx + col * scale, y + r * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def draw_text_centred(cv, cx, y, s, scale, color):
    draw_text(cv, cx - text_width(s, scale) // 2, y, s, scale, color)


def wrap(s, width, scale):
    """Greedy word wrap; returns a list of lines that fit `width` pixels."""
    max_chars = max(1, width // (6 * scale))
    lines = []
    for para in s.split('\n'):
        words = para.split(' ')
        cur = ''
        for w in words:
            trial = (cur + ' ' + w).strip()
            if len(trial) <= max_chars:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def draw_wrapped(cv, x, y, s, width, scale, color, leading=None):
    lh = leading if leading is not None else 7 * scale + 4
    lines = wrap(s, width, scale)
    for i, ln in enumerate(lines):
        draw_text(cv, x, y + i * lh, ln, scale, color)
    return y + len(lines) * lh

# ---------------------------------------------------------------------- PNG
def encode_png(cv):
    """Encode the canvas as a deterministic PNG (filter 0, fixed level)."""
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw.extend(cv.px[y * cv.w * 3:(y + 1) * cv.w * 3])
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        c = struct.pack('>I', len(data)) + typ + data
        return c + struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', comp)
    png += chunk(b'IEND', b'')
    return png


# -------------------------------------------------------------- illustrations
def scene_nasdaq(cv, x, y, w, h):
    """Night-trading chart: dark sky, rising candles, a gold arrow."""
    cv.rect(x, y, w, h, NAVY)
    for gx in range(x + 8, x + w - 8, 22):
        cv.vline(gx, y + 6, h - 12, (28, 62, 120))
    for gy in range(y + 10, y + h - 8, 18):
        cv.hline(x + 6, gy, w - 12, (28, 62, 120))
    # candlesticks rising left to right (leave room for the label below)
    base = y + h - 26
    tops = [0.42, 0.36, 0.44, 0.30, 0.34, 0.22, 0.26, 0.12]
    for i, t in enumerate(tops):
        cx = x + 12 + i * (w - 24) // 8
        top = y + 12 + int(t * (h - 30))
        cv.vline(cx + 4, top - 6, base - top + 6, (220, 225, 235), 2)
        cv.rect(cx, top, 9, base - top, (74, 222, 128) if i % 2 == 0 else (240, 240, 240))
    # gold arrow over the top
    cv.line(x + 14, base - 34, x + w - 26, y + 16, GOLD, 4)
    cv.line(x + w - 26, y + 16, x + w - 44, y + 16, GOLD, 4)
    cv.line(x + w - 26, y + 16, x + w - 26, y + 34, GOLD, 4)
    draw_text(cv, x + 10, y + h - 22, "9PM - 3.55AM ET", 2, (220, 225, 235))


def scene_derby(cv, x, y, w, h):
    """Football pitch, seen from above: lines, centre spot, two goals."""
    cv.rect(x, y, w, h, GREEN)
    cv.rect(x + 4, y + 4, w - 8, h - 8, (255, 255, 255))
    cv.rect(x + 6, y + 6, w - 12, h - 12, GREEN)
    cv.vline(x + w // 2, y + 6, h - 12, (255, 255, 255), 2)
    cv.circle(x + w // 2, y + h // 2, 16, (255, 255, 255), fill=False)
    cv.circle(x + w // 2, y + h // 2, 3, (255, 255, 255))
    cv.rect(x + 6, y + h // 2 - 16, 14, 32, (255, 255, 255))
    cv.rect(x + w - 20, y + h // 2 - 16, 14, 32, (255, 255, 255))
    cv.circle(x + w // 4, y + h // 3, 7, (255, 255, 255))
    cv.circle(x + 3 * w // 4, y + 2 * h // 3, 7, (255, 255, 255))
    # labels sit in the top corners, clear of the white goal boxes
    draw_text(cv, x + 24, y + 6, "ARS", 2, (255, 255, 255))
    draw_text(cv, x + w - 60, y + 6, "TOT", 2, (255, 255, 255))


def scene_f1(cv, x, y, w, h):
    """Chequered flag, a race car on the track, and the Yas Marina dusk."""
    cv.rect(x, y, w, h, (24, 24, 32))
    # chequered strip at the top
    for i in range(0, w, 12):
        for j in range(0, 12, 6):
            col = (255, 255, 255) if (i // 12 + j // 6) % 2 == 0 else (10, 10, 10)
            cv.rect(x + i, y + j, 6, 6, col)
            cv.rect(x + i + 6, y + j + 6, 6, 6, col)
    # track
    cv.rect(x, y + h - 26, w, 26, (60, 60, 66))
    cv.hline(x, y + h - 14, w, (255, 255, 255), 2)
    # car body
    cx, cy = x + w // 2 - 46, y + h - 52
    cv.rect(cx, cy + 8, 92, 12, (200, 30, 30))
    cv.rect(cx + 26, cy, 34, 10, (200, 30, 30))
    cv.rect(cx + 88, cy + 4, 12, 8, (200, 30, 30))
    cv.circle(cx + 18, cy + 22, 9, (12, 12, 12))
    cv.circle(cx + 74, cy + 22, 9, (12, 12, 12))
    cv.circle(cx + 18, cy + 22, 4, (180, 180, 180))
    cv.circle(cx + 74, cy + 22, 4, (180, 180, 180))
    draw_text(cv, x + w - 74, y + 18, "POLE", 2, GOLD)


def scene_temple(cv, x, y, w, h):
    """Stepped temple tower (gopuram) against a saffron dawn.

    All heights are fractions of h so the tower never pokes out of its card.
    """
    cv.rect(x, y, w, h, (250, 196, 90))
    cv.circle(x + w - 26, y + 14, 9, (255, 244, 200))
    base = y + h - 10
    # five stepped tiers, total tower height about 0.62 * h
    th = int(0.62 * h)
    for i, frac in enumerate([1.0, 0.86, 0.72, 0.58, 0.44]):
        ww = int(44 * frac)
        sh = th // 5
        cv.rect(x + w // 2 - ww // 2, base - (i + 1) * sh, ww, sh,
                (146, 64, 14))
    cv.triangle(x + w // 2 - 5, base - th, x + w // 2 + 5, base - th,
                x + w // 2, base - th - 8, (120, 50, 10))
    cv.rect(x, base, w, 10, (120, 50, 10))


def scene_palace(cv, x, y, w, h):
    """Omani palace: white walls, golden dome, minaret, desert sand.

    All heights are fractions of h so the dome never pokes out of its card.
    """
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 8, w, 8, SAND)
    cx = x + w // 2
    wall_top = y + h - 8
    # dome: radius about a quarter of h, sitting on the wall top
    r = max(6, h // 4)
    cv.rect(cx - 28, wall_top - 10, 56, 10, (250, 250, 245))
    cv.circle(cx, wall_top - 10, r, GOLD)
    cv.rect(cx - 1, wall_top - 10 - r - 4, 3, 4, GOLD)
    # minaret, height half of h so its tip stays inside the scene
    mh = h // 2
    cv.rect(x + 12, wall_top - mh, 8, mh, (250, 250, 245))
    cv.triangle(x + 10, wall_top - mh, x + 22, wall_top - mh,
                x + 16, wall_top - mh - 6, GOLD)
    # side wings
    cv.rect(x + w - 36, wall_top - 6, 24, 6, (250, 250, 245))
    cv.rect(cx - 48, wall_top - 6, 18, 6, (250, 250, 245))


def scene_draw(cv, x, y, w, h):
    """Football and a ring of twelve gold stars for the twelve groups."""
    cv.rect(x, y, w, h, (16, 42, 90))
    import math
    cx, cy = x + w // 2, y + h // 2
    br = max(10, h // 2 - 2)
    for i in range(12):
        a = math.pi * 2 * i / 12 - math.pi / 2
        sx = cx + int((w // 2 - 16) * 0.86 * math.cos(a))
        sy = cy + int((h // 2 - 6) * 0.86 * math.sin(a))
        cv.circle(sx, sy, 3, GOLD)
    cv.circle(cx, cy, br, (255, 255, 255))
    cv.circle(cx, cy, br, (18, 18, 18), fill=False)
    cv.circle(cx, cy, 5, (18, 18, 18))
    for a in (0.3, 1.8, 3.3, 4.6, 5.6):
        ex = cx + int(br * math.cos(a))
        ey = cy + int(br * math.sin(a))
        cv.line(cx, cy, ex, ey, (18, 18, 18), 1)


def scene_bangkok(cv, x, y, w, h):
    """Tiered Thai palace roofs in gold over deep green."""
    cv.rect(x, y, w, h, (14, 60, 38))
    for tier, (tw, ty) in enumerate([(70, 0), (54, 10), (38, 20)]):
        tx = x + w // 2 - tw // 2
        cv.triangle(tx, y + h - 8 - ty, tx + tw, y + h - 8 - ty,
                    x + w // 2, y + h - 26 - ty, GOLD)
    cv.rect(x + w // 2 - 3, y + h - 34, 6, 26, GOLD)


def scene_bondi(cv, x, y, w, h):
    """Bondi: sun, sand and three waves."""
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 22, y + 16, 11, (255, 214, 64))
    cv.rect(x, y + h - 16, w, 16, SAND)
    for i, yy in enumerate([y + h - 34, y + h - 26, y + h - 18]):
        col = (255, 255, 255) if i % 2 == 0 else (120, 190, 220)
        for xx in range(x + 4, x + w - 4, 16):
            cv.circle(xx + 8, yy, 5, col)


# ------------------------------------------------------------------ stories
# Every entry: (kicker, headline, body, source, scene).
# All eight events fall on Sunday 6 December 2026; where a story mentions
# another day (qualifying yesterday, ceremonies ahead), the text says so.
STORIES = {
    "lead": (
        "MARKETS",
        "WALL STREET NEVER SLEEPS",
        "Nasdaq opens Global Trading Hours today, adding a night session "
        "from 9pm to 3.55am ET, Sunday to Thursday. US shares will now "
        "trade almost around the clock.",
        "Nasdaq - 6 December 2026",
        scene_nasdaq,
    ),
    "derby": (
        "SPORT",
        "DERBY DAY IN NORTH LONDON",
        "Arsenal visit Tottenham at 4.30pm, four points clear at the top. "
        "Newcastle host Sunderland at 2pm.",
        "Premier League - 6 December 2026",
        scene_derby,
    ),
    "f1": (
        "SPORT",
        "HADJAR ON POLE FOR FINALE",
        "Isack Hadjar starts from pole in today's Abu Dhabi season "
        "finale, after his maiden pole in qualifying yesterday.",
        "BBC Sport - 6 December 2026",
        scene_f1,
    ),
    "modi": (
        "INDIA",
        "MODI CLOSES POLICE SUMMIT",
        "PM Modi ends the police summit in Tirupati today, "
        "then visits a Madurai temple.",
        "PIB - 6 Dec 2026",
        scene_temple,
    ),
    "tharman": (
        "DIPLOMACY",
        "THARMAN LANDS IN OMAN",
        "Singapore's President starts a three-day state visit to Oman "
        "today.",
        "Singapore MFA - 6 Dec 2026",
        scene_palace,
    ),
    "euro": (
        "FOOTBALL",
        "EURO 2028 DRAW IN BELFAST",
        "Fifty-four nations learn their qualifying groups at 5pm "
        "today in Belfast.",
        "UEFA - 6 Dec 2026",
        scene_draw,
    ),
    "bangkok": (
        "THAILAND",
        "PALACE SHUT FOR REHEARSAL",
        "Bangkok's Grand Palace closes today for a royal procession "
        "rehearsal.",
        "Thai Government - 6 December 2026",
        scene_bangkok,
    ),
    "bondi": (
        "AUSTRALIA",
        "BONDI SKIES SHUT TONIGHT",
        "Airspace over Bondi Beach closes 3pm to 10.30pm Sydney time "
        "today.",
        "CASA - 6 December 2026",
        scene_bondi,
    ),
}

# -------------------------------------------------------------------- layout
W, H = 1024, 1024
MARGIN = 20
GUT = 12


def card(cv, x, y, w, h, key, headline_scale=3, body_scale=2,
         scene_h=52):
    """One story card: illustration on top, then kicker, headline, body,
    source line. Text is placed after the picture so nothing overlaps."""
    kicker, headline, body, source, scene = STORIES[key]
    cv.rect(x, y, w, h, INK)  # 1px border
    cv.rect(x + 1, y + 1, w - 2, h - 2, PAPER)
    inner = x + 10
    iw = w - 20
    cy = y + 8
    if scene_h > 0:
        scene(cv, inner, cy, iw, scene_h)
        cy += scene_h + 8
    draw_text(cv, inner, cy, kicker, 2, RED)
    cy += 18
    for ln in wrap(headline, iw, headline_scale):
        draw_text(cv, inner, cy, ln, headline_scale, INK)
        cy += 7 * headline_scale + 4
    cy += 6
    cy = draw_wrapped(cv, inner, cy, body, iw, body_scale, INK,
                      leading=7 * body_scale + 5)
    cy += 6
    draw_text(cv, inner, cy, source, 2, GREY)
    return y + h


def build_page():
    cv = Canvas(W, H, PAPER)
    # ---- masthead
    draw_text_centred(cv, W // 2, 24, "THE SUNDAY WORLD", 6, INK)
    cv.hline(MARGIN, 74, W - 2 * MARGIN, INK, 3)
    draw_text_centred(cv, W // 2, 82,
                      "SUNDAY 6 DECEMBER 2026  -  THE WORLD IN ONE PAGE", 2, INK)
    cv.hline(MARGIN, 104, W - 2 * MARGIN, INK, 1)
    draw_text(cv, MARGIN, 112, "No. 340", 2, GREY)
    draw_text_centred(cv, W // 2, 112, "EVERY STORY SOURCED AND DATED", 2, RED)
    draw_text(cv, W - MARGIN - text_width("PRICE: FREE", 2), 112,
              "PRICE: FREE", 2, GREY)

    # ---- lead story: text left, chart right
    lx, ly, lw, lh = MARGIN, 134, W - 2 * MARGIN, 232
    cv.rect(lx, ly, lw, lh, INK)
    cv.rect(lx + 1, ly + 1, lw - 2, lh - 2, PAPER)
    kicker, headline, body, source, scene = STORIES["lead"]
    tx = lx + 14
    tw = 620
    cy = ly + 12
    draw_text(cv, tx, cy, kicker + "  -  LEAD STORY", 2, RED)
    cy += 20
    for ln in wrap(headline, tw, 4):
        draw_text(cv, tx, cy, ln, 4, INK)
        cy += 7 * 4 + 5
    cy += 8
    cy = draw_wrapped(cv, tx, cy, body, tw, 3, INK, leading=7 * 3 + 6)
    cy += 8
    draw_text(cv, tx, cy, source, 2, GREY)
    scene(cv, lx + 648, ly + 14, lw - 662, lh - 28)

    # ---- row A: two sport cards
    y = 378
    col_w = (W - 2 * MARGIN - GUT) // 2
    card(cv, MARGIN, y, col_w, 238, "derby", headline_scale=3, body_scale=2,
         scene_h=60)
    card(cv, MARGIN + col_w + GUT, y, col_w, 238, "f1",
         headline_scale=3, body_scale=2, scene_h=60)

    # ---- row B: three cards
    y = 628
    col_w = (W - 2 * MARGIN - 2 * GUT) // 3
    for i, key in enumerate(("modi", "tharman", "euro")):
        card(cv, MARGIN + i * (col_w + GUT), y, col_w, 224, key,
             headline_scale=3, body_scale=2, scene_h=36)

    # ---- row C: two briefs
    y = 864
    col_w = (W - 2 * MARGIN - GUT) // 2
    card(cv, MARGIN, y, col_w, 118, "bangkok", headline_scale=3,
         body_scale=2, scene_h=0)
    card(cv, MARGIN + col_w + GUT, y, col_w, 118, "bondi",
         headline_scale=3, body_scale=2, scene_h=0)

    # ---- footer
    draw_text_centred(
        cv, W // 2, 994,
        "All stories on this page were reported on Sunday 6 December 2026 (UTC).",
        2, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(build_page())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(png), W, H))


if __name__ == "__main__":
    main()
