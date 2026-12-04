#!/usr/bin/env python3
"""Sum up 4 December's world news in one image.

Pure Python 3.13 standard library only (os, struct, zlib). No network,
no randomness, no clock: the program draws a 1024x1024 newspaper front
page and writes it deterministically to /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png).

Stories (all in the news cycle of Friday 4 December 2026):
  1. LEAD - Washington: Nvidia chief Jensen Huang grilled by the US
     Senate over AI chips smuggled to China; the panel votes to
     subpoena the commerce secretary (BBC, CBS News).
  2. India: Parliament clears the women's reservation and delimitation
     bills; the session ends sine die (The Hindu).
  3. Canada: PM Mark Carney concedes the 2030 climate target will be
     missed as the House passes Bill C-39 (AP).
  4. China: draft rules to stop people falling in love with humanoid
     robots; machines must say they are not human (BBC).
  5. Israel: all six of Bennett's MPs defect to talk to Eisenkot,
     reviving his coalition bid (Reuters, Al Jazeera).
  6. Gaza: a winter storm floods 20,000 tents; a boy drowns and 4,900
     families are displaced (BBC).
  7. Nepal: the August flood toll jumps to 5,366 as 3,915 missing
     people are declared dead (AFP, CNN).
  8. Chess: Gukesh draws Game 8 with Sindarov in Geneva; Sindarov
     leads 5-3 (ChessBase India).
  9. United States: the Fort Hood gunman faces a Saturday firing
     squad as his lawyers ask the Supreme Court to intervene (AP).
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (248, 244, 236)
INK = (22, 22, 22)
NAVY = (17, 41, 78)
NAVY_LT = (40, 70, 112)
RED = (178, 44, 44)
RED_DK = (130, 28, 28)
GOLD = (202, 164, 40)
TEAL = (16, 108, 108)
SKY = (188, 214, 230)
WHITE = (255, 255, 255)
GREY = (118, 116, 108)
GREEN = (47, 126, 51)
ORANGE = (216, 112, 32)
UNBLUE = (92, 147, 230)
SEA = (24, 86, 122)
SAND = (215, 191, 151)
PINE = (36, 92, 52)
SLATE = (52, 64, 84)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows; each row is a 5-bit number, bit 4 = leftmost cell.
# Uppercase + digits + punctuation; text is rendered upper-cased.
GLYPHS = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "-": (0, 0, 0, 0x0E, 0, 0, 0),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "%": (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    "+": (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    "?": (0x0E, 0x11, 0x01, 0x06, 0x04, 0, 0x04),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    '"': (0x0A, 0x0A, 0, 0, 0, 0, 0),
    "*": (0, 0x15, 0x0E, 0x1F, 0x0E, 0x15, 0),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
}

UNIT = 6  # 5 px glyph + 1 px gap, before scaling


def tw(s, sc):
    """Pixel width of s at scale sc."""
    return len(s) * UNIT * sc - sc


def wrap(s, sc, maxw, limit=None):
    """Greedy word wrap to maxw pixels; at most `limit` lines."""
    words = s.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if tw(trial, sc) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if limit is not None:
        lines = lines[:limit]
    return lines


# ---------------------------------------------------------------- sheet
class Sheet:
    """An RGB canvas backed by one flat bytearray."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(bg) * (w * h))

    def dot(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(c)

    def box(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            s = (yy * self.w + x0) * 3
            self.buf[s:s + len(row)] = row

    def frame(self, x, y, w, h, c, t=2):
        self.box(x, y, w, t, c)
        self.box(x, y + h - t, w, t, c)
        self.box(x, y, t, h, c)
        self.box(x + w - t, y, t, h, c)

    def hrule(self, x, y, w, c, t=1):
        self.box(x, y, w, t, c)

    def vrule(self, x, y, h, c, t=1):
        self.box(x, y, t, h, c)

    def seg(self, x0, y0, x1, y1, c, t=1):
        """Bresenham segment, t px thick."""
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.box(x - t // 2, y - t // 2, t, t, c)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, c, solid=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if solid:
                    if d <= r * r:
                        self.dot(xx, yy, c)
                elif abs(d - r * r) <= r:
                    self.dot(xx, yy, c)

    def fill_poly(self, pts, c):
        """Scanline fill of a polygon given as [(x, y), ...]."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        lo, hi = max(0, min(ys)), min(self.h - 1, max(ys))
        for y in range(lo, hi + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                a, b = int(xs[j]), int(xs[j + 1])
                if b > a:
                    self.box(a, y, b - a, 1, c)

    def put(self, x, y, s, sc, c):
        """Draw text; input is rendered upper-cased."""
        cx = x
        for ch in s.upper():
            rows = GLYPHS.get(ch, GLYPHS["?"])
            for r in range(7):
                bits = rows[r]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.box(cx + col * sc, y + r * sc, sc, sc, c)
            cx += UNIT * sc
        return cx

    def put_c(self, cx, y, s, sc, c):
        self.put(cx - tw(s, sc) // 2, y, s, sc, c)


# ---------------------------------------------------------------- PNG
def encode_png(sh):
    raw = bytearray()
    stride = sh.w * 3
    for y in range(sh.h):
        raw.append(0)  # filter: none
        raw += sh.buf[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", sh.w, sh.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# ---------------------------------------------------------------- pictures
def draw_senate(sh, x, y, w, h):
    """US Capitol dome on the left, an AI chip on the right."""
    sh.box(x, y, w, h, NAVY)
    for sx, sy in ((x + 18, y + 10), (x + 120, y + 16), (x + 210, y + 8),
                   (x + 290, y + 14)):
        sh.disc(sx, sy, 2, GOLD)
    cx = x + 105
    base = y + h - 8
    sh.box(cx - 92, base - 20, 184, 20, WHITE)               # wings
    sh.box(cx - 56, base - 34, 112, 14, WHITE)               # drum
    sh.fill_poly([(cx - 46, base - 34), (cx, base - 68),
                  (cx + 46, base - 34)], WHITE)              # dome
    sh.box(cx - 2, base - 78, 4, 10, WHITE)                  # statue
    for i in range(6):
        sh.box(cx - 84 + i * 30, base - 16, 8, 12, NAVY)     # windows
    sh.box(x, base, w, 8, (10, 18, 38))
    # microchip, right side
    qx, qy, qs = x + w - 82, y + 12, 62
    sh.box(qx, qy, qs, qs, (12, 14, 20))
    sh.frame(qx, qy, qs, qs, GOLD, 2)
    for i in range(4):                                        # pins
        px = qx + 10 + i * 14
        sh.box(px, qy - 6, 4, 6, GOLD)
        sh.box(px, qy + qs, 4, 6, GOLD)
        sh.box(qx - 6, qy + 10 + i * 14, 6, 4, GOLD)
        sh.box(qx + qs, qy + 10 + i * 14, 6, 4, GOLD)
    sh.box(qx + 12, qy + 12, qs - 24, qs - 24, (30, 46, 78))
    sh.put_c(qx + qs // 2, qy + 22, "AI", 3, GOLD)


def draw_parliament(sh, x, y, w, h):
    """Indian tricolour bands over a parliament colonnade."""
    sh.box(x, y, w, h, PAPER)
    sh.box(x, y, w, 7, (255, 153, 51))
    sh.box(x, y + 7, w, 7, WHITE)
    sh.box(x, y + 14, w, 7, (19, 136, 8))
    sh.disc(x + w // 2, y + 10, 6, NAVY_LT, solid=False)
    base = y + h - 4
    sh.box(x + 10, base - 22, w - 20, 22, (150, 120, 90))
    cx = x + w // 2
    sh.fill_poly([(cx - 64, base - 22), (cx, base - 34),
                  (cx + 64, base - 22)], (120, 95, 70))
    sh.box(cx - 3, base - 42, 6, 8, GOLD)
    for i in range(7):
        sh.box(x + 22 + i * 60, base - 18, 10, 16, PAPER)


def draw_canada(sh, x, y, w, h):
    """Maple leaf badge between red bands and pines."""
    sh.box(x, y, w, h, WHITE)
    sh.box(x, y, w, 6, RED)
    sh.box(x, y + h - 6, w, 6, RED)
    for tx in (x + 16, x + w - 36):                           # pines
        sh.fill_poly([(tx + 10, y + 8), (tx, y + 34),
                      (tx + 20, y + 34)], PINE)
        sh.box(tx + 8, y + 34, 4, 8, (90, 60, 30))
    cx, cy = x + w // 2, y + h // 2
    leaf = [(0, -20), (6, -12), (14, -16), (11, -6), (20, -4),
            (11, 2), (14, 12), (6, 8), (4, 18), (0, 12),
            (-4, 18), (-6, 8), (-14, 12), (-11, 2), (-20, -4),
            (-11, -6), (-14, -16), (-6, -12)]
    sh.fill_poly([(cx + dx, cy + dy) for dx, dy in leaf], RED)
    sh.box(cx - 2, cy + 12, 4, 8, RED)


def draw_robot(sh, x, y, w, h):
    """Humanoid robot beside a crossed-out heart."""
    sh.box(x, y, w, h, (226, 232, 238))
    rx, ry = x + 150, y + 6
    sh.box(rx + 18, ry - 2, 3, 6, INK)                       # antenna
    sh.disc(rx + 19, ry - 4, 3, RED)
    sh.box(rx, ry + 4, 42, 20, SLATE)                        # head
    sh.disc(rx + 12, ry + 13, 3, (120, 220, 220))
    sh.disc(rx + 30, ry + 13, 3, (120, 220, 220))
    sh.box(rx + 6, ry + 26, 30, 20, SLATE)                  # body
    sh.box(rx - 12, ry + 28, 10, 16, SLATE)                 # arms
    sh.box(rx + 44, ry + 28, 10, 16, SLATE)
    sh.box(rx + 10, ry + 48, 8, 6, SLATE)                   # legs
    sh.box(rx + 24, ry + 48, 8, 6, SLATE)
    hx, hy = x + w - 120, y + 12                             # heart
    sh.disc(hx, hy + 6, 9, RED)
    sh.disc(hx + 16, hy + 6, 9, RED)
    sh.fill_poly([(hx - 8, hy + 10), (hx + 24, hy + 10),
                  (hx + 8, hy + 30)], RED)
    sh.seg(hx - 12, hy - 6, hx + 28, hy + 34, WHITE, 4)      # slash


def draw_knesset(sh, x, y, w, h):
    """Columned parliament building with a small blue-white flag."""
    sh.box(x, y, w, h, (214, 226, 240))
    cx = x + w // 2 - 60
    base = y + h - 4
    sh.box(cx, base - 26, 300, 26, WHITE)
    sh.fill_poly([(cx - 8, base - 26), (cx + 150, base - 44),
                  (cx + 308, base - 26)], (170, 180, 200))
    for i in range(7):
        sh.box(cx + 18 + i * 40, base - 22, 10, 18, NAVY_LT)
    fx, fy = x + w - 52, y + 8
    sh.box(fx, fy, 3, 34, INK)
    sh.box(fx + 3, fy, 34, 22, WHITE)
    sh.box(fx + 3, fy, 34, 4, UNBLUE)
    sh.box(fx + 3, fy + 18, 34, 4, UNBLUE)
    sh.fill_poly([(fx + 20, fy + 6), (fx + 14, fy + 16),
                  (fx + 26, fy + 16)], UNBLUE)
    sh.fill_poly([(fx + 20, fy + 16), (fx + 14, fy + 6),
                  (fx + 26, fy + 6)], UNBLUE)


# ---------------------------------------------------------------- layout
MX = 22  # outer margin


def kick(sh, x, y, label, c):
    sh.put(x, y, label, 2, c)
    sh.hrule(x, y + 16, tw(label, 2), c, 2)


def story(sh, x, y, w, h, kick_label, kc, head, body_text, picfn):
    """A story card: kicker, 2-line headline, 3-line body, picture."""
    sh.box(x, y, w, h, WHITE)
    sh.frame(x, y, w, h, INK, 2)
    pad = 12
    kick(sh, x + pad, y + pad, kick_label, kc)
    yy = y + 38
    for line in wrap(head, 3, w - 2 * pad, limit=2):
        sh.put(x + pad, yy, line, 3, INK)
        yy += 25
    yy = y + 96
    for line in wrap(body_text, 2, w - 2 * pad, limit=3):
        sh.put(x + pad, yy, line, 2, INK)
        yy += 18
    picfn(sh, x + pad, y + h - pad - 54, w - 2 * pad, 54)


def mini(sh, x, y, w, h, kick_label, kc, head, body_text):
    """A small text-only card for the bottom strip."""
    sh.box(x, y, w, h, WHITE)
    sh.frame(x, y, w, h, INK, 2)
    pad = 8
    sh.put(x + pad, y + pad, kick_label, 2, kc)
    sh.put(x + pad, y + 30, head, 2, INK)
    yy = y + 52
    for line in wrap(body_text, 2, w - 2 * pad, limit=5):
        sh.put(x + pad, yy, line, 2, INK)
        yy += 18


def draw():
    sh = Sheet(W, H, PAPER)

    # ---- masthead ------------------------------------------------------
    sh.box(MX, 16, W - 2 * MX, 96, NAVY)
    sh.frame(MX, 16, W - 2 * MX, 96, INK, 2)
    sh.put_c(W // 2, 28, "THE WORLD TODAY", 7, WHITE)
    sh.hrule(MX + 40, 84, W - 2 * MX - 80, GOLD, 3)
    sh.put_c(W // 2, 92,
             "FRIDAY, 4 DECEMBER 2026  -  ONE DAY IN ONE PICTURE", 2, GOLD)

    # ---- lead story: Washington -----------------------------------------
    lx, ly, lw, lh = MX, 120, W - 2 * MX, 208
    sh.box(lx, ly, lw, lh, WHITE)
    sh.frame(lx, ly, lw, lh, INK, 2)
    kick(sh, lx + 16, ly + 12, "LEAD STORY  -  WASHINGTON", RED)
    sh.put(lx + 16, ly + 38, "NVIDIA CHIEF GRILLED BY US SENATE", 4, INK)
    sh.put(lx + 16, ly + 70, "OVER SMUGGLED AI CHIPS", 4, INK)
    yy = ly + 106
    for line in wrap(
            "NVIDIA CHIEF JENSEN HUANG ADMITTED ADVANCED AI CHIPS WERE "
            "SMUGGLED TO CHINA AS US SENATORS GRILLED HIM OVER EXPORT "
            "CONTROLS AND HIS AFFAIR WITH AN ALLEGED CHINESE SPY. THE "
            "PANEL VOTED TO SUBPOENA THE COMMERCE SECRETARY.",
            2, 580, limit=5):
        sh.put(lx + 16, yy, line, 2, INK)
        yy += 18
    draw_senate(sh, lx + 618, ly + 106, 324, 90)

    # ---- row 2: India | Canada ------------------------------------------
    ry, rh = 340, 216
    cw = (W - 2 * MX - 16) // 2
    story(sh, MX, ry, cw, rh, "INDIA  -  NEW DELHI", GREEN,
          "PARLIAMENT CLEARS WOMEN'S QUOTA AND DELIMITATION",
          "BOTH HOUSES PASSED THE WOMEN'S RESERVATION AND DELIMITATION "
          "BILLS, AND THE SESSION ENDED SINE DIE.",
          draw_parliament)
    story(sh, MX + cw + 16, ry, cw, rh, "CANADA  -  OTTAWA", RED,
          "CANADA DROPS 2030 CLIMATE GOAL, BILL C-39 PASSES",
          "CARNEY CONCEDED CANADA WILL MISS ITS 2030 EMISSIONS TARGET "
          "AS THE HOUSE PASSED A FAST-TRACK PROJECTS BILL.",
          draw_canada)

    # ---- row 3: China robots | Israel ------------------------------------
    ry = 568
    story(sh, MX, ry, cw, rh, "CHINA  -  TECHNOLOGY", TEAL,
          "CHINA CURBS ROBOT ROMANCE WITH NEW ETHICS RULES",
          "DRAFT RULES CURB ROBOT ROMANCE: MACHINES MUST SAY THEY ARE "
          "NOT HUMAN, WITH A ONE-CLICK SWITCH TO END FEELINGS.",
          draw_robot)
    story(sh, MX + cw + 16, ry, cw, rh, "ISRAEL  -  JERUSALEM", NAVY_LT,
          "BENNETT'S MPS DEFECT AS EISENKOT BID REVIVES",
          "ALL SIX OF BENNETT'S MPS BROKE WITH HIM TO TALK TO GADI "
          "EISENKOT, REVIVING HIS BID TO FORM A GOVERNMENT BY 6 DEC.",
          draw_knesset)

    # ---- row 4: four small columns (text only) ---------------------------
    ry, rh = 796, 148
    sw = (W - 2 * MX - 48) // 4
    mini(sh, MX, ry, sw, rh, "GAZA", SEA, "BOY DROWNS IN GAZA",
         "STORM FLOODS 20,000 TENTS; 4,900 FAMILIES DISPLACED.")
    mini(sh, MX + sw + 16, ry, sw, rh, "NEPAL", ORANGE,
         "FLOOD TOLL 5,366",
         "3,915 MISSING FROM AUGUST FLOODS DECLARED DEAD.")
    mini(sh, MX + 2 * (sw + 16), ry, sw, rh, "CHESS", INK,
         "GUKESH HELD AGAIN",
         "GAME 8 DRAWN IN 41 MOVES; SINDAROV LEADS 5-3.")
    mini(sh, MX + 3 * (sw + 16), ry, sw, rh, "UNITED STATES", RED,
         "FIRING SQUAD NEXT",
         "HASAN FACES SATURDAY FIRING SQUAD; SUPREME COURT ASKED TO "
         "HALT IT.")

    # ---- footer ---------------------------------------------------------
    sh.hrule(MX, 956, W - 2 * MX, INK, 2)
    sh.put_c(W // 2, 966,
             "SOURCES: BBC, CBS NEWS, REUTERS, AP, AL JAZEERA, THE HINDU, "
             "CHESSBASE INDIA  -  4 DECEMBER 2026",
             1, GREY)
    return sh


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(draw())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path}: {len(data)} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
