#!/usr/bin/env python3
"""Draw the front page of Sunday 29 November 2026 in one image.

Pure standard library. Renders a 1024x1024 newspaper poster of the day's
eight biggest stories and writes it to /output/entry.png (or the directory
named by MAKEFUN_OUTPUT_DIR). The output is fully deterministic: the same
bytes on every run.
"""

import binascii
import hashlib
import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

PAPER = (247, 243, 234)
CARD = (255, 255, 255)
INK = (22, 26, 38)
NAVY = (20, 33, 61)
GOLD = (198, 158, 62)
GREY = (110, 108, 100)
RULE = (210, 204, 190)

# 5x7 bitmap font, drawn from scratch. Each glyph is seven rows of five
# characters; '#' is a set pixel, '.' is empty.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"),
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
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"),
    "3": ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": ("..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", "..#..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", "..#..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
}


class Canvas:
    """A plain RGB pixel buffer with tiny drawing primitives."""

    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(colour * (width * height))

    def put(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i:i + 3] = bytes(colour)

    def fill(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        row = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.width + x0) * 3
            self.pixels[i:i + len(row)] = row

    def line(self, x0, y0, x1, y1, colour):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, colour)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, colour):
        x = 0
        y = r
        d = 3 - 2 * r
        while x <= y:
            for px, py in ((cx + x, cy + y), (cx - x, cy + y),
                           (cx + x, cy - y), (cx - x, cy - y),
                           (cx + y, cy + x), (cx - y, cy + x),
                           (cx + y, cy - x), (cx - y, cy - x)):
                self.put(px, py, colour)
            if d < 0:
                d += 4 * x + 6
            else:
                d += 4 * (x - y) + 10
                y -= 1
            x += 1

    def disc(self, cx, cy, r, colour):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.put(xx, yy, colour)

    def text_width(self, text, scale):
        return len(text) * 6 * scale

    def draw_text(self, x, y, text, scale, colour):
        cx = x
        for ch in text:
            glyph = FONT.get(ch)
            if glyph is None:
                cx += 6 * scale
                continue
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == "#":
                        self.fill(cx + col * scale, y + row * scale,
                                  scale, scale, colour)
            cx += 6 * scale
        return cx

    def draw_centred(self, y, text, scale, colour):
        x = (self.width - self.text_width(text, scale)) // 2
        self.draw_text(x, y, text, scale, colour)

    def wrap(self, text, scale, max_width):
        """Greedy word wrap; returns a list of lines that fit max_width."""
        words = text.split(" ")
        lines = []
        current = ""
        for word in words:
            trial = word if not current else current + " " + word
            if self.text_width(trial, scale) <= max_width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines


def png_bytes(canvas):
    """Encode the canvas as a deterministic PNG (filter 0, zlib level 9)."""
    raw = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)
        raw += canvas.pixels[y * stride:(y + 1) * stride]
    compressed = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height,
                       8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", compressed) + chunk(b"IEND", b""))


# (kicker, accent colour, headline, body, motif)
STORIES = [
    ("TAIWAN - ELECTIONS", (176, 42, 55),
     "KMT WINS TAIWAN LOCAL POLLS",
     "KMT takes 11 of 22 mayor and county races; the nuclear referendum "
     "passes with 62% yes.",
     "ballot"),
    ("SPAIN - ELECTION DAY", (198, 140, 30),
     "SPAIN VOTES IN SNAP ELECTION",
     "38.7m voters pick 350 Congress seats as Sanchez fights to stay in "
     "office.",
     "flag"),
    ("STRAIT OF HORMUZ", (0, 120, 130),
     "TWO MORE TANKERS HIT BY MINES",
     "Blasts near Khasab; Iran says the strait stays closed until its "
     "terms are met.",
     "ship"),
    ("AFGHANISTAN", (200, 110, 30),
     "BLAST BY SCHOOL KILLS 10",
     "Depot explosion in Kunar wounds 110, most of them children, beside "
     "a middle school.",
     "burst"),
    ("SPORT - DAVIS CUP", (40, 130, 70),
     "SPAIN REACH DAVIS CUP FINAL",
     "Alcaraz stars in a 2-0 semi-final win over Britain in Bologna.",
     "trophy"),
    ("BUSINESS - BLACK FRIDAY", (110, 70, 170),
     "US ONLINE SPEND HITS $13.1BN",
     "Black Friday sales rise 11% to a record $13.1 billion as shoppers "
     "hunt deals and AI gadgets.",
     "bars"),
    ("TECH - CYBERSECURITY", (50, 90, 160),
     "HACKERS BREACH AIR FORCE CLOUD",
     "Reuters: intruders hit Cloud One, the US Air Force cloud; critical "
     "parts not affected.",
     "cloud"),
    ("ISRAEL - POLITICS", (30, 60, 120),
     "NETANYAHU OFFERS UNITY DEAL",
     "Rival Eisenkot would serve first as premier in a rotation pact; "
     "talks to form a unity cabinet.",
     "pillars"),
]


def draw_motif(cv, kind, x, y, colour):
    """A small geometric pictogram in a 56x56 box at (x, y)."""
    if kind == "ballot":
        cv.fill(x + 8, y + 18, 40, 26, colour)
        cv.fill(x + 8, y + 18, 40, 4, (255, 255, 255))
        cv.line(x + 16, y + 34, x + 24, y + 42, (255, 255, 255))
        cv.line(x + 24, y + 42, x + 40, y + 22, (255, 255, 255))
    elif kind == "flag":
        cv.fill(x + 10, y + 6, 4, 44, colour)
        cv.fill(x + 14, y + 6, 34, 20, colour)
        cv.disc(x + 31, y + 16, 5, (255, 255, 255))
    elif kind == "ship":
        cv.fill(x + 26, y + 6, 4, 22, colour)
        cv.line(x + 30, y + 6, x + 46, y + 24, colour)
        cv.line(x + 30, y + 6, x + 14, y + 24, colour)
        cv.fill(x + 8, y + 28, 40, 12, colour)
        cv.line(x + 4, y + 46, x + 52, y + 46, colour)
    elif kind == "burst":
        cx, cy = x + 28, y + 28
        for dx, dy in ((0, -20), (14, -14), (20, 0), (14, 14),
                       (0, 20), (-14, 14), (-20, 0), (-14, -14)):
            cv.line(cx, cy, cx + dx, cy + dy, colour)
        cv.disc(cx, cy, 7, colour)
    elif kind == "trophy":
        cv.fill(x + 16, y + 8, 24, 18, colour)
        cv.circle(x + 14, y + 16, 7, colour)
        cv.circle(x + 42, y + 16, 7, colour)
        cv.fill(x + 25, y + 26, 6, 12, colour)
        cv.fill(x + 18, y + 38, 20, 5, colour)
    elif kind == "bars":
        cv.fill(x + 8, y + 34, 10, 14, colour)
        cv.fill(x + 23, y + 24, 10, 24, colour)
        cv.fill(x + 38, y + 12, 10, 36, colour)
    elif kind == "cloud":
        cv.disc(x + 20, y + 30, 10, colour)
        cv.disc(x + 34, y + 26, 12, colour)
        cv.fill(x + 12, y + 30, 32, 12, colour)
        cv.line(x + 20, y + 14, x + 28, y + 22, (200, 60, 50))
        cv.line(x + 28, y + 22, x + 24, y + 30, (200, 60, 50))
    elif kind == "pillars":
        cv.fill(x + 8, y + 12, 34, 5, colour)
        cv.fill(x + 10, y + 20, 6, 22, colour)
        cv.fill(x + 25, y + 20, 6, 22, colour)
        cv.fill(x + 40, y + 20, 6, 22, colour)
        cv.fill(x + 8, y + 44, 34, 5, colour)


def draw_card(cv, x, y, w, h, story):
    kicker, accent, headline, body, motif = story
    cv.fill(x, y, w, h, CARD)
    cv.fill(x, y, w, 8, accent)
    # thin outline
    cv.fill(x, y, w, 1, RULE)
    cv.fill(x, y + h - 1, w, 1, RULE)
    cv.fill(x, y, 1, h, RULE)
    cv.fill(x + w - 1, y, 1, h, RULE)
    text_w = w - 32 - 72
    cv.draw_text(x + 16, y + 20, kicker, 2, accent)
    draw_motif(cv, motif, x + w - 72, y + 14, accent)
    lines = cv.wrap(headline, 3, text_w)
    ly = y + 44
    for line in lines[:2]:
        cv.draw_text(x + 16, ly, line, 3, INK)
        ly += 24
    body_lines = cv.wrap(body.upper(), 2, text_w)
    by = y + 100
    for line in body_lines[:3]:
        cv.draw_text(x + 16, by, line, 2, (60, 62, 70))
        by += 18


def build():
    cv = Canvas(WIDTH, HEIGHT, PAPER)
    # Masthead
    cv.fill(0, 0, WIDTH, 160, NAVY)
    cv.fill(0, 160, WIDTH, 4, GOLD)
    cv.draw_centred(22, "THE WORLD IN ONE DAY", 6, (255, 255, 255))
    cv.draw_centred(84, "SUNDAY, 29 NOVEMBER 2026", 3, GOLD)
    cv.draw_text(24, 128, "MAKE.FUN DAILY NEWS POSTER", 2, (180, 190, 210))
    cv.draw_text(WIDTH - 24 - cv.text_width("NO. 29 - 2026", 2), 128,
                 "NO. 29 - 2026", 2, (180, 190, 210))
    # Sub-headline bar
    cv.draw_centred(176, "EIGHT STORIES FROM TAIPEI TO MADRID", 2, INK)
    # Story grid: 2 columns x 4 rows
    margin = 16
    gap = 12
    card_w = (WIDTH - 2 * margin - gap) // 2
    card_h = 188
    top = 200
    for i, story in enumerate(STORIES):
        col = i % 2
        row = i // 2
        x = margin + col * (card_w + gap)
        y = top + row * (card_h + gap)
        draw_card(cv, x, y, card_w, card_h, story)
    # Footer
    cv.draw_centred(988,
                    "SOURCES: REUTERS, ANI, BBC, THE HINDU - DRAWN BY PROGRAM, "
                    "NO PHOTOS",
                    2, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    digest = hashlib.sha256(data).hexdigest()
    print(f"wrote {path}: {len(data)} bytes sha256={digest}")


if __name__ == "__main__":
    main()
