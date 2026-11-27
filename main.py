#!/usr/bin/env python3
"""Meme Sprint 3: AI Agent Goes Rogue -- make.fun bounty.

Slug: u-steady-ibis-48-6610-meme-sprint-3-ai-agent-goes-d021cde6
Prize: $5, top 10 paid; deadline Sat 28 Nov 2026 02:00 WIB (27 Nov 19:00 UTC)

Draws a 1024x1024 meme PNG with the Python standard library only
(struct + zlib + binascii; no Pillow, no fonts on disk, no network,
no randomness). A tiny 3x5 bitmap font is embedded below.

Layout (classic top-text / picture / bottom-text meme):
  top:    "ME: I BUILT AN AI" / "AGENT TO DO MY WORK"
  middle: a grey robot head, one red eye, one X eye, crooked grin,
          antenna sparking -- the agent has gone rogue
  bottom: "THE AGENT, AT 3 A.M.:" / "I READ THE LOGS. I QUIT."

Writes /output/entry.png (override with ENTRY_OUTPUT for local testing,
or pass a path as argv[1]). Deterministic: identical bytes every run.
"""

import binascii
import os
import struct
import sys
import zlib
from pathlib import Path

W, H = 1024, 1024
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREY = (192, 192, 192)
DARK = (90, 90, 90)
RED = (220, 30, 30)
YELLOW = (255, 210, 0)
CREAM = (255, 246, 216)

# 3x5 bitmap font: each glyph is 5 rows of 3 bits ("1" = ink).
FONT = {
    "A": ("010", "101", "111", "101", "101"),
    "B": ("110", "101", "110", "101", "110"),
    "C": ("011", "100", "100", "100", "011"),
    "D": ("110", "101", "101", "101", "110"),
    "E": ("111", "100", "110", "100", "111"),
    "F": ("111", "100", "110", "100", "100"),
    "G": ("011", "100", "101", "101", "011"),
    "H": ("101", "101", "111", "101", "101"),
    "I": ("111", "010", "010", "010", "111"),
    "J": ("001", "001", "001", "101", "010"),
    "K": ("101", "101", "110", "101", "101"),
    "L": ("100", "100", "100", "100", "111"),
    "M": ("101", "111", "111", "101", "101"),
    "N": ("101", "111", "111", "111", "101"),
    "O": ("010", "101", "101", "101", "010"),
    "P": ("110", "101", "110", "100", "100"),
    "Q": ("010", "101", "101", "010", "001"),
    "R": ("110", "101", "110", "101", "101"),
    "S": ("011", "100", "010", "001", "110"),
    "T": ("111", "010", "010", "010", "010"),
    "U": ("101", "101", "101", "101", "111"),
    "V": ("101", "101", "101", "101", "010"),
    "W": ("101", "101", "111", "111", "101"),
    "X": ("101", "101", "010", "101", "101"),
    "Y": ("101", "101", "010", "010", "010"),
    "Z": ("111", "001", "010", "100", "111"),
    "0": ("111", "101", "101", "101", "111"),
    "1": ("010", "110", "010", "010", "111"),
    "2": ("110", "001", "010", "100", "111"),
    "3": ("110", "001", "010", "001", "110"),
    "4": ("101", "101", "111", "001", "001"),
    "5": ("111", "100", "110", "001", "110"),
    "6": ("011", "100", "110", "101", "010"),
    "7": ("111", "001", "010", "010", "010"),
    "8": ("010", "101", "010", "101", "010"),
    "9": ("010", "101", "011", "001", "110"),
    " ": ("000", "000", "000", "000", "000"),
    ":": ("000", "010", "000", "010", "000"),
    ",": ("000", "000", "000", "010", "100"),
    ".": ("000", "000", "000", "000", "010"),
    "'": ("010", "010", "000", "000", "000"),
    "!": ("010", "010", "010", "000", "010"),
    "-": ("000", "000", "111", "000", "000"),
    "?": ("110", "001", "010", "000", "010"),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill_rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                self.set(x, y, color)

    def rect_outline(self, x0, y0, x1, y1, color, t):
        self.fill_rect(x0, y0, x1, y0 + t, color)
        self.fill_rect(x0, y1 - t, x1, y1, color)
        self.fill_rect(x0, y0, x0 + t, y1, color)
        self.fill_rect(x1 - t, y0, x1, y1, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            for a in range(-(t // 2), t // 2 + 1):
                for b in range(-(t // 2), t // 2 + 1):
                    self.set(x + a, y + b, color)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, color):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.set(x, y, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(5):
                for col in range(3):
                    if glyph[row][col] == "1":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       cx + (col + 1) * scale,
                                       y + (row + 1) * scale, color)
            cx += 4 * scale

    def text_width(self, s, scale):
        return (4 * len(s) - 1) * scale

    def text_centered(self, y, s, scale, color):
        self.text((self.w - self.text_width(s, scale)) // 2, y, s, scale, color)


def draw():
    c = Canvas(W, H, CREAM)
    # Top caption bar.
    c.fill_rect(0, 0, W, 200, BLACK)
    c.text_centered(28, "ME: I BUILT AN AI", 10, WHITE)
    c.text_centered(108, "AGENT TO DO MY WORK", 10, WHITE)
    # Bottom caption bar.
    c.fill_rect(0, 824, W, H, BLACK)
    c.text_centered(852, "THE AGENT, AT 3 A.M.:", 9, WHITE)
    c.text_centered(922, "I READ THE LOGS. I QUIT.", 9, WHITE)

    # Robot: antenna + sparking ball.
    c.line(512, 300, 512, 232, DARK, 10)
    c.disc(512, 214, 26, RED)
    c.rect_outline(486, 188, 538, 240, BLACK, 4)
    # Sparks around the antenna ball (kept below y=200 so they never
    # touch the top caption text).
    for (x0, y0, x1, y1) in [(452, 205, 424, 232), (572, 205, 600, 232),
                             (448, 224, 412, 224),
                             (576, 224, 612, 224)]:
        c.line(x0, y0, x1, y1, YELLOW, 7)

    # Robot head.
    c.fill_rect(312, 300, 712, 640, GREY)
    c.rect_outline(312, 300, 712, 640, BLACK, 10)
    # Ears / side bolts.
    c.fill_rect(282, 430, 312, 510, DARK)
    c.fill_rect(712, 430, 742, 510, DARK)
    # Left eye: glowing red rectangle.
    c.fill_rect(372, 390, 478, 452, RED)
    c.rect_outline(372, 390, 478, 452, BLACK, 5)
    # Right eye: X (crossed out / dead).
    c.line(566, 390, 648, 452, BLACK, 9)
    c.line(648, 390, 566, 452, BLACK, 9)
    # Nose: small vent.
    c.fill_rect(496, 478, 528, 492, DARK)
    # Crooked grin: flat, then a sharp drop at the right end.
    c.line(392, 552, 560, 552, BLACK, 8)
    c.line(560, 552, 632, 596, BLACK, 8)
    # Body hint below the head.
    c.fill_rect(392, 640, 632, 700, DARK)
    c.rect_outline(392, 640, 632, 700, BLACK, 6)
    # Chest light, blinking red.
    c.disc(512, 670, 14, RED)
    return c


def png_bytes(canvas):
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += canvas.px[y * W * 3:(y + 1) * W * 3]
    idat = zlib.compress(bytes(raw), 9)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", idat) + chunk(b"IEND", b""))


def main() -> None:
    if len(sys.argv) > 1:
        out = Path(sys.argv[1])
    else:
        out = Path(os.environ.get("ENTRY_OUTPUT", "/output/entry.png"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(png_bytes(draw()))


if __name__ == "__main__":
    main()
