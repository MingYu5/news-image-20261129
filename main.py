#!/usr/bin/env python3
"""Draw a 1024x1024 PNG poster summing up 29 November 2026 world news.

Standard library only (no Pillow, no network, no fonts on disk: the text
is drawn with a small 5x7 bitmap font defined below). Fully deterministic:
same input, same bytes, every run.

Writes entry.png into $MAKEFUN_OUTPUT_DIR (default: current directory).
Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import struct
import zlib

W = H = 1024

PAPER = (247, 242, 230)   # warm newsprint
INK = (26, 26, 26)        # near-black ink
RED = (178, 38, 30)       # masthead / lead accent
BLUE = (47, 93, 138)      # story accent
TEAL = (31, 122, 109)     # story accent
AMBER = (185, 122, 26)    # story accent
GREEN = (46, 110, 63)     # story accent
GREY = (110, 100, 88)     # secondary text
PANEL = (232, 226, 210)   # light panel
DARK = (30, 30, 34)       # dark band
GOLD = (212, 175, 55)     # gold on dark band
SOFT = (210, 205, 190)    # soft text on dark band

# 5x7 bitmap font. Each glyph is 7 rows of 5 bits, '1' = ink.
FONT = {
    'A': ('01110', '10001', '10001', '11111', '10001', '10001', '10001'),
    'B': ('11110', '10001', '10001', '11110', '10001', '10001', '11110'),
    'C': ('01110', '10001', '10000', '10000', '10000', '10001', '01110'),
    'D': ('11110', '10001', '10001', '10001', '10001', '10001', '11110'),
    'E': ('11111', '10000', '10000', '11110', '10000', '10000', '11111'),
    'F': ('11111', '10000', '10000', '11110', '10000', '10000', '10000'),
    'G': ('01110', '10001', '10000', '10111', '10001', '10001', '01111'),
    'H': ('10001', '10001', '10001', '11111', '10001', '10001', '10001'),
    'I': ('01110', '00100', '00100', '00100', '00100', '00100', '01110'),
    'J': ('00111', '00010', '00010', '00010', '00010', '10010', '01100'),
    'K': ('10001', '10010', '10100', '11000', '10100', '10010', '10001'),
    'L': ('10000', '10000', '10000', '10000', '10000', '10000', '11111'),
    'M': ('10001', '11011', '10101', '10101', '10001', '10001', '10001'),
    'N': ('10001', '11001', '10101', '10011', '10001', '10001', '10001'),
    'O': ('01110', '10001', '10001', '10001', '10001', '10001', '01110'),
    'P': ('11110', '10001', '10001', '11110', '10000', '10000', '10000'),
    'Q': ('01110', '10001', '10001', '10001', '10101', '10010', '01101'),
    'R': ('11110', '10001', '10001', '11110', '10100', '10010', '10001'),
    'S': ('01111', '10000', '10000', '01110', '00001', '00001', '11110'),
    'T': ('11111', '00100', '00100', '00100', '00100', '00100', '00100'),
    'U': ('10001', '10001', '10001', '10001', '10001', '10001', '01110'),
    'V': ('10001', '10001', '10001', '10001', '10001', '01010', '00100'),
    'W': ('10001', '10001', '10001', '10101', '10101', '11011', '10001'),
    'X': ('10001', '10001', '01010', '00100', '01010', '10001', '10001'),
    'Y': ('10001', '10001', '01010', '00100', '00100', '00100', '00100'),
    'Z': ('11111', '00001', '00010', '00100', '01000', '10000', '11111'),
    '0': ('01110', '10001', '10011', '10101', '11001', '10001', '01110'),
    '1': ('00100', '01100', '00100', '00100', '00100', '00100', '01110'),
    '2': ('01110', '10001', '00001', '00110', '01000', '10000', '11111'),
    '3': ('11111', '00010', '00100', '00010', '00001', '10001', '01110'),
    '4': ('00010', '00110', '01010', '10010', '11111', '00010', '00010'),
    '5': ('11111', '10000', '11110', '00001', '00001', '10001', '01110'),
    '6': ('00110', '01000', '10000', '11110', '10001', '10001', '01110'),
    '7': ('11111', '00001', '00010', '00100', '01000', '01000', '01000'),
    '8': ('01110', '10001', '10001', '01110', '10001', '10001', '01110'),
    '9': ('01110', '10001', '10001', '01111', '00001', '00010', '01100'),
    ' ': ('00000', '00000', '00000', '00000', '00000', '00000', '00000'),
    '.': ('00000', '00000', '00000', '00000', '00000', '01100', '01100'),
    ',': ('00000', '00000', '00000', '00000', '01100', '00100', '01000'),
    ':': ('00000', '01100', '01100', '00000', '01100', '01100', '00000'),
    "'": ('00100', '00100', '01000', '00000', '00000', '00000', '00000'),
    '-': ('00000', '00000', '00000', '01110', '00000', '00000', '00000'),
    '/': ('00001', '00010', '00010', '00100', '01000', '01000', '10000'),
    '(': ('00010', '00100', '01000', '01000', '01000', '00100', '00010'),
    ')': ('01000', '00100', '00010', '00010', '00010', '00100', '01000'),
    '!': ('00100', '00100', '00100', '00100', '00100', '00000', '00100'),
    '?': ('01110', '10001', '00001', '00110', '00100', '00000', '00100'),
    '&': ('01100', '10010', '10100', '01000', '10101', '10010', '01101'),
    '%': ('11001', '11010', '00010', '00100', '01000', '01011', '10011'),
    '+': ('00000', '00100', '00100', '01110', '00100', '00100', '00000'),
    '\u2022': ('00000', '01100', '01100', '01100', '00000', '00000', '00000'),
}


class Canvas:
    """An RGB framebuffer with small drawing primitives."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def rect_outline(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            if t == 1:
                self.set(x0, y0, c)
            else:
                self.fill_rect(x0 - t // 2, y0 - t // 2, t, t, c)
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
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, c)
                elif r * r - 2 * r <= d <= r * r:
                    self.set(xx, yy, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts

        def edge_x(y, p, q):
            if q[1] == p[1]:
                return p[0]
            return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])

        for y in range(ay, cy + 1):
            if y < by:
                xa = edge_x(y, (ax, ay), (bx, by))
                xb = edge_x(y, (ax, ay), (cx, cy))
            else:
                xa = edge_x(y, (bx, by), (cx, cy))
                xb = edge_x(y, (ax, ay), (cx, cy))
            lo, hi = int(min(xa, xb)), int(max(xa, xb))
            self.fill_rect(lo, y, hi - lo + 1, 1, c)


def draw_char(cv, x, y, ch, scale, color):
    glyph = FONT.get(ch)
    if glyph is None:
        return
    for r, row in enumerate(glyph):
        for col, bit in enumerate(row):
            if bit == '1':
                cv.fill_rect(x + col * scale, y + r * scale,
                             scale, scale, color)


def draw_text(cv, x, y, s, scale, color):
    for i, ch in enumerate(s):
        draw_char(cv, x + i * 6 * scale, y, ch, scale, color)


def text_width(s, scale):
    return len(s) * 6 * scale - scale if s else 0


def draw_text_centered(cv, cx, y, s, scale, color):
    draw_text(cv, cx - text_width(s, scale) // 2, y, s, scale, color)


def wrap(text, max_chars):
    lines, cur = [], ''
    for word in text.split(' '):
        nxt = (cur + ' ' + word).strip()
        if len(nxt) <= max_chars:
            cur = nxt
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def write_png(path, cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack('>I', len(data)) + tag + data +
                struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff))

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    data = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) +
            chunk(b'IDAT', zlib.compress(bytes(raw), 6)) +
            chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(data)
    os.chmod(path, 0o644)


def draw_vote_mark(cv, cx, cy, r, color):
    """A check mark inside a ring: the ballot / vote pictogram."""
    cv.circle(cx, cy, r, color, fill=False)
    cv.line(cx - r // 2, cy, cx - r // 8, cy + r // 3, color, t=6)
    cv.line(cx - r // 8, cy + r // 3, cx + r // 2, cy - r // 3, color, t=6)


def draw_bank(cv, x, y, w, color):
    """A classical bank building: pediment, three columns, base."""
    cv.triangle(x, y + 26, x + w, y + 26, x + w // 2, y, color)
    col_w = 10
    gap = (w - 3 * col_w) // 4
    for i in range(3):
        cx = x + gap + i * (col_w + gap)
        cv.fill_rect(cx, y + 34, col_w, 46, color)
    cv.fill_rect(x, y + 84, w, 8, color)


def draw_story_cell(cv, x, y, w, h, accent, kicker, headline, detail):
    """One grid cell: accent rule, kicker, two-line headline, detail."""
    cv.fill_rect(x, y, w, 5, accent)
    cv.fill_rect(x, y + 22, 14, 14, accent)
    draw_text(cv, x + 22, y + 22, kicker, 2, accent)
    lines = wrap(headline, 23)
    for i, ln in enumerate(lines[:2]):
        draw_text(cv, x + 2, y + 52 + i * 28, ln, 3, INK)
    draw_text(cv, x + 2, y + 122, detail, 2, GREY)


def draw_poster():
    cv = Canvas(W, H, PAPER)
    cv.rect_outline(16, 16, W - 32, H - 32, INK, 3)

    # Masthead: paper name, then the day it sums up.
    draw_text_centered(cv, W // 2, 44, 'WORLD NEWS', 8, INK)
    draw_text_centered(cv, W // 2, 112, 'SUNDAY, 29 NOVEMBER 2026', 3, RED)
    cv.fill_rect(36, 148, W - 72, 3, INK)
    cv.fill_rect(36, 154, W - 72, 1, INK)

    # Lead story: Spain votes.
    cv.fill_rect(36, 170, 12, 160, RED)
    draw_text(cv, 64, 186, 'SPAIN - ELECTION', 2, RED)
    draw_text(cv, 64, 212, 'SPAIN VOTES IN', 4, INK)
    draw_text(cv, 64, 248, 'PIVOTAL ELECTION', 4, INK)
    draw_text(cv, 64, 296, 'CONSERVATIVES AND FAR RIGHT CHALLENGE SANCHEZ',
              2, GREY)
    draw_vote_mark(cv, 914, 250, 46, RED)

    # Grid: four more stories, two by two.
    cells = [
        (36, 350, BLUE, 'MIDDLE EAST',
         'PAKISTAN SENDS TROOPS TO SAUDI ARABIA',
         'DEFENCE PACT AMID HOUTHI ATTACKS'),
        (518, 350, TEAL, 'RUSSIA - KAMCHATKA',
         'MAGNITUDE 6.2 QUAKE HITS KAMCHATKA',
         "STRONG TREMOR IN RUSSIA'S FAR EAST"),
        (36, 535, AMBER, 'CALIFORNIA',
         'MAGNITUDE 5.0 QUAKE OFF LOS ANGELES',
         'MORE THAN 90 AFTERSHOCKS RECORDED'),
        (518, 535, GREEN, 'TAIWAN',
         'TAIWAN VOTES TO END NUCLEAR-FREE POLICY',
         'LOCAL ELECTIONS BACK NUCLEAR RETURN'),
    ]
    for (x, y, accent, kicker, headline, detail) in cells:
        draw_story_cell(cv, x, y, 466, 165, accent, kicker, headline, detail)

    # Dark band: the US bank failure.
    cv.fill_rect(36, 720, W - 72, 160, DARK)
    draw_text(cv, 64, 740, 'UNITED STATES - FINANCE', 2, GOLD)
    draw_text(cv, 64, 770, 'UNITED FIDELITY BANK SEIZED', 4, PAPER)
    draw_text(cv, 64, 822, 'BIGGEST US BANK FAILURE SINCE 2024', 2, SOFT)
    draw_bank(cv, 872, 748, 88, GOLD)

    # Also in the news: two more stories, one line each.
    draw_text(cv, 36, 906, 'ALSO:', 2, RED)
    draw_text(cv, 108, 906, 'MYANMAR AIRSTRIKE DEATH TOLL RISES TO 50',
              2, INK)
    draw_text(cv, 108, 932, 'KIM JONG UN MAY VISIT CHINA FOR DECEMBER SUMMIT',
              2, INK)

    # Footer.
    draw_text_centered(cv, W // 2, 972,
                       'ONE DAY, SIX STORIES - DRAWN BY A PROGRAM', 2, GREY)
    return cv


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '.')
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, 'entry.png')
    write_png(path, draw_poster())
    print('wrote ' + path)


if __name__ == '__main__':
    main()
