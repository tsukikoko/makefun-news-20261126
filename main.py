#!/usr/bin/env python3
"""Entry program for make.fun's "Sum up 26 November's world news in one
image" bounty (news-image-20261126).

This program draws the image itself, in pure standard-library Python:
a one-day newspaper front page for Thursday 26 November 2026, rendered
with a hand-made 5x7 bitmap font (below) into a pixel buffer and written
out as a PNG with zlib. No network, no third-party packages, and fully
deterministic: every run writes exactly the same bytes to
/output/entry.png. Outside the grader's container, MAKEFUN_OUTPUT_DIR
stands in for /output:

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

The six stories, all reported on 26 November 2026:
  1. US proposes new tariffs on 14 trading partners (One Turn, Nov 26)
  2. Fuel tanker fire on Cairo's ring road kills at least 31 (One Turn)
  3. Russian missiles wound 7 in Kyiv; Ukraine hits 5 Russian jets at
     Savasleyka airbase (One Turn / Morning Briefing #228, Nov 26)
  4. Israeli strikes kill at least nine in Gaza, including a
     Hamas-appointed deputy minister (Morning Briefing #228, Nov 26)
  5. North Korea's Kim Jong Un vows to build more nuclear weapons
     (Economic Times, Nov 26)
  6. Memory-chip shortage triples some RAM prices amid AI demand
     (Morning Briefing #228, Nov 26)
"""
import os
import stat
import struct
import zlib
from pathlib import Path

# ---------------------------------------------------------------- font
# A 5x7 bitmap font, drawn by hand for this entry. Each glyph is seven
# rows of five characters; '#' is a filled pixel.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "'": (".##..", ".##..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("..##.", ".#...", "#....", "#....", "#....", ".#...", "..##."),
    ")": (".##..", "...#.", "....#", "....#", "....#", "...#.", ".##.."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
}

# ------------------------------------------------------------- canvas
W = H = 1024
BG = (250, 247, 240)
INK = (22, 22, 26)
MUTED = (92, 88, 82)
CARD = (255, 255, 255)
LINE = (208, 200, 186)
RED = (176, 44, 44)

buf = bytearray(bytes(BG) * (W * H))


def rect(x, y, w, h, color):
    """Fill a rectangle in the pixel buffer."""
    row = bytes(color) * w
    for yy in range(y, y + h):
        off = (yy * W + x) * 3
        buf[off:off + 3 * w] = row


def text(x, y, s, scale, color):
    """Draw string s with the 5x7 font at the given pixel scale.
    Returns the x position just past the last character."""
    cx = x
    for ch in s.upper():
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, px in enumerate(row):
                if px == "#":
                    rect(cx + gx * scale, y + gy * scale, scale, scale, color)
        cx += 6 * scale
    return cx - scale  # drop the trailing gap


def text_width(s, scale):
    return len(s) * 6 * scale - scale


# -------------------------------------------------------------- story
STORIES = [
    ("ECONOMY", "WASHINGTON", (176, 44, 44),
     "US TARIFFS ON 14 PARTNERS",
     "NEW RATES HIT CHINA, EU, JAPAN, INDIA"),
    ("DISASTER", "CAIRO", (194, 108, 20),
     "CAIRO TANKER FIRE KILLS 31",
     "FUEL TANKER OVERTURNED; 21 HURT"),
    ("WAR", "KYIV", (38, 84, 160),
     "KYIV STRUCK; AIRBASE HIT",
     "7 WOUNDED IN KYIV; UKRAINE HIT 5 JETS"),
    ("MIDDLE EAST", "GAZA", (110, 64, 160),
     "ISRAELI STRIKES KILL NINE",
     "DEAD INCLUDE A HAMAS DEPUTY MINISTER"),
    ("ASIA", "PYONGYANG", (18, 128, 110),
     "KIM VOWS MORE NUCLEAR ARMS",
     "IGNORES TRUMP OVERTURE; EXPANSION VOW"),
    ("TECH", "GLOBAL", (70, 70, 70),
     "MEMORY CHIP PRICES TRIPLE",
     "AI BOOM DEMAND SQUEEZES MEMORY SUPPLY"),
]

MARGIN = 44
RIGHT = W - MARGIN


def draw():
    # Masthead
    text(MARGIN, 36, "THE WORLD IN ONE DAY", 3, MUTED)
    r = "ONE-DAY PAPER"
    text(RIGHT - text_width(r, 3), 36, r, 3, MUTED)
    rect(MARGIN, 72, RIGHT - MARGIN, 5, INK)

    # Title and date
    text(MARGIN, 92, "WORLD NEWS", 10, INK)
    text(MARGIN, 174, "THURSDAY, 26 NOVEMBER 2026", 4, RED)
    rect(MARGIN, 214, RIGHT - MARGIN, 3, INK)

    # Story cards, one column
    y = 230
    card_h = 116
    for cat, place, color, head, body in STORIES:
        rect(MARGIN, y, RIGHT - MARGIN, card_h, CARD)
        rect(MARGIN, y, RIGHT - MARGIN, 2, LINE)
        rect(MARGIN, y + card_h - 2, RIGHT - MARGIN, 2, LINE)
        rect(MARGIN, y, 2, card_h, LINE)
        rect(RIGHT - 2, y, 2, card_h, LINE)
        rect(MARGIN, y, 10, card_h, color)
        tx = MARGIN + 28
        text(tx, y + 10, cat, 3, color)
        text(RIGHT - 20 - text_width(place, 3), y + 10, place, 3, MUTED)
        text(tx, y + 38, head, 5, INK)
        text(tx, y + 80, body, 4, MUTED)
        y += card_h + 8

    # Footer
    rect(MARGIN, y + 0, RIGHT - MARGIN, 2, LINE)
    text(MARGIN, y + 10,
         "SOURCES: ONE TURN, MORNING BRIEFING, ECONOMIC TIMES", 3, MUTED)


# ---------------------------------------------------------------- png
def png_bytes():
    raw = bytearray()
    stride = W * 3
    for yy in range(H):
        raw.append(0)  # filter: none
        raw += buf[yy * stride:(yy + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    dest.write_bytes(png_bytes())
    os.chmod(dest, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)


if __name__ == "__main__":
    main()
