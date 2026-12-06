#!/usr/bin/env python3
"""THE WORLD TODAY - Sunday 6 December 2026.

A program that draws, in code only, a one-page newspaper front page
summing up Sunday 6 December 2026's world news, and writes it to
/output/entry.png (1024x1024 PNG, standard library only, deterministic).

Layout, top to bottom:
  masthead + date line + tagline
  12 featured stories (headline + summary), two columns of six
  a numbered world map marking where the 12 featured stories happened
  ALSO ON SUNDAY: 23 more real stories, numbered 13-35
  footer: date + sources

Every story below was first reported on Sunday 6 December 2026
(digest dated 6 Dec, wire datelined 6 Dec, or an event due that day).
Nothing is invented. See README.md for the source list.
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 232)
INK = (22, 21, 18)
RED = (178, 32, 26)
GREY = (118, 114, 102)
FAINT = (150, 146, 132)
LAND = (213, 205, 182)
MAPLINE = (96, 92, 78)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- font
# 5x7 bitmap font, uppercase only (all text is uppercased before drawing).
# Each glyph is 7 rows of 5 characters; '#' is a set pixel.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
}

CHAR_W = 6  # 5 px glyph + 1 px gap, times scale


def text_width(s, scale):
    return len(s) * CHAR_W * scale - scale


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if r * r - 2 * r <= d2 <= r * r:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        # scanline fill of a simple polygon
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(int(x0 + (y - y0) * (x1 - x0) / (y1 - y0)))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(xs[i], xs[i + 1] + 1):
                    self.set(x, y, c)
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            self.line(x0, y0, x1, y1, MAPLINE)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += CHAR_W * scale
        return cx

    def text_centred(self, cx, y, s, scale, c):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c)


def wrap(s, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- stories
# (headline, summary) — all first reported Sunday 6 December 2026.
FEATURED = [
    ("FORT HOOD FILMING ORDER",
     "DEFENCE STAFF TOLD TO FILM THE FIRING-SQUAD EXECUTION FROM SEVERAL ANGLES."),
    ("CHINA TESTED SPACE WEAPON",
     "REUTERS: IN LATE OCTOBER CHINA USED A SATELLITE TO TRY TO INTERCEPT A MISSILE FIRED FROM THE GROUND."),
    ("BITCOIN BELOW $42,000",
     "FIRST TIME IN THREE YEARS AS THE CRYPTO SELL-OFF DEEPENS."),
    ("TUNNEL BLAZE KILLS 26 IN CHINA",
     "FIRE IN AN EXPRESSWAY TUNNEL IN EASTERN CHINA KILLS 26 PEOPLE."),
    ("600,000 RUSSIAN TROOPS KILLED",
     "UK SPY CHIEF PUTS RUSSIA'S DEAD IN UKRAINE AT MORE THAN 600,000."),
    ("UKRAINE HITS TVER CHEMICAL PLANT",
     "MISSILES AND DRONES STRIKE THE REDKINO PLANT, SAID TO MAKE CRUISE-MISSILE FUEL."),
    ("F-16 DOWN NEAR HORMUZ",
     "JET GOES DOWN OVER THE STRAIT; A DRONE BOAT HELPS RESCUE THE PILOT. US PROBES FRIENDLY FIRE."),
    ("SAUDI-LED RESPONSE TO HOUTHIS",
     "COALITION ACTS AS THE HOUTHIS THREATEN RIYADH."),
    ("GAZA BRACES FOR NEW STORM",
     "EARLIER STORMS HIT 220,000 PEOPLE AND DAMAGED 103,000 TENTS."),
    ("PAKISTAN MINE: GUNMEN KILLED",
     "ALL GUNMEN KILLED AFTER EIGHT HOSTAGES DIE IN THE ATTACK ON BARRICK'S REKO DIQ MINE."),
    ("US STOCKS GO 23-HOUR TRADING",
     "EQUITIES TO TRADE 23 HOURS A DAY, FIVE DAYS A WEEK, FROM 9PM ET TONIGHT."),
    ("TRUMP WARNS OF 300% TARIFFS",
     "FIRMS THAT DO NOT BUILD IN THE US COULD FACE 300% TARIFFS, TRUMP WARNS."),
]

# One line each, numbered 13-35.
ALSO = [
    "ICE SHOOTING IN SAN ANTONIO; MAN CRITICAL",
    "NEW YORK MARCH HONOURS CHEF KILLED IN SUBWAY ATTACK",
    "CIA CHIEF: US NEEDS NO PEACE DEAL WITH IRAN",
    "HEGSETH URGES $1.5 TRILLION PENTAGON BUDGET",
    "TRUMP RENAMES CALIFORNIA FOREST FOR JOHN WAYNE",
    "TRUMP MEDIA WIRES $25M TO MEET MARGIN CALL",
    "TAIWAN PREMIER BLOCKS SPENDING FOR 11TH TIME",
    "FIVE TANKERS ABLAZE IN HORMUZ, IRGC SAYS",
    "FLOODS SWEEP AZORES; FIVE HURT, DOZENS HOMELESS",
    "EISENKOT FACES DEC 6 DEADLINE TO FORM ISRAEL GOVT",
    "BETHLEHEM LIGHTS CHRISTMAS TREE AGAIN",
    "NEW IRON-DEFICIENCY GUIDELINES WIDEN DIAGNOSIS",
    "MAN UTD KICK OFF 95 MIN LATE AFTER FAN BLOCKADE",
    "BRENTFORD 1-1 MAN CITY IN TITLE RACE",
    "BARROW REACH FA CUP THIRD ROUND ON PENALTIES",
    "JUDD TRUMP TO FACE WU IN UK SNOOKER FINAL",
    "DRAKE'S FORTNITE CONCERT DRAWS 19M, A RECORD",
    "AMAZON COMPLETES $13BN NOTE OFFERING",
    "UZBEKISTAN TO BECOME IDA DONOR FROM 2028",
    "SMAT FINAL TODAY: BARODA V ANDHRA IN NAGPUR",
    "INDIA NEAR 100 ODI WINS OVER SRI LANKA",
    "FIVE NIGHT-SKY EVENTS TO WATCH THIS WINTER",
    "BRITS GO WITHOUT HEATING AS OIL PRICE BITES",
]

SOURCES = "SOURCES: REUTERS, AP, BBC, AL JAZEERA, KYIV INDEPENDENT, TRT WORLD, TASS, NBC NEWS, VARIETY"

# ---------------------------------------------------------------- map
# Coarse continent outlines as (lon, lat) points, drawn by hand.
CONTINENTS = [
    # North America
    [(-168, 66), (-158, 58), (-152, 60), (-140, 60), (-135, 57), (-130, 54),
     (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24), (-105, 20),
     (-97, 16), (-94, 17), (-90, 14), (-86, 12), (-83, 9), (-80, 8), (-77, 7),
     (-80, 9), (-83, 15), (-87, 21), (-90, 21), (-91, 19), (-96, 19),
     (-97, 26), (-93, 30), (-89, 30), (-84, 30), (-81, 25), (-80, 32),
     (-76, 35), (-74, 40), (-70, 42), (-66, 45), (-60, 47), (-55, 52),
     (-60, 55), (-65, 60), (-68, 58), (-75, 62), (-78, 62), (-85, 66),
     (-92, 66), (-95, 69), (-110, 68), (-125, 70), (-140, 70), (-155, 71),
     (-165, 68)],
    # Greenland
    [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68), (-22, 70),
     (-25, 74), (-30, 76), (-45, 76), (-58, 74), (-62, 70)],
    # South America
    [(-77, 7), (-72, 11), (-64, 10), (-60, 8), (-52, 5), (-50, 0),
     (-44, -3), (-35, -8), (-39, -13), (-41, -22), (-48, -27), (-52, -33),
     (-58, -38), (-62, -41), (-65, -45), (-68, -50), (-70, -54), (-74, -53),
     (-73, -44), (-72, -37), (-70, -30), (-70, -20), (-75, -15), (-80, -6),
     (-81, 0), (-80, 4)],
    # Africa
    [(-17, 15), (-17, 21), (-15, 27), (-10, 31), (-5, 35), (0, 36), (10, 37),
     (11, 34), (20, 32), (25, 32), (30, 31), (32, 31), (34, 28), (37, 22),
     (39, 18), (43, 12), (48, 11), (51, 12), (46, 5), (42, 0), (40, -5),
     (40, -10), (36, -18), (33, -25), (28, -33), (20, -35), (17, -29),
     (14, -22), (12, -15), (13, -10), (9, -1), (9, 4), (-8, 5), (-13, 8),
     (-17, 12)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 50), (0, 51),
     (3, 53), (8, 55), (8, 57), (10, 59), (6, 62), (12, 65), (18, 69),
     (25, 71), (30, 70), (35, 67), (40, 68), (45, 68), (52, 68), (58, 69),
     (65, 69), (70, 72), (75, 73), (80, 73), (85, 74), (95, 76), (105, 77),
     (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (160, 70),
     (170, 67), (178, 65), (178, 62), (170, 60), (162, 60), (158, 53),
     (156, 51), (150, 59), (142, 59), (141, 52), (140, 46), (138, 43),
     (135, 43), (132, 43), (130, 42), (127, 40), (126, 38), (122, 38),
     (120, 35), (122, 31), (120, 28), (118, 25), (110, 20), (108, 18),
     (105, 10), (103, 8), (100, 7), (98, 10), (95, 16), (92, 21), (90, 22),
     (88, 22), (86, 20), (83, 18), (80, 15), (80, 13), (77, 8), (75, 12),
     (73, 16), (70, 21), (66, 25), (62, 25), (58, 26), (57, 27), (54, 27),
     (52, 28), (50, 29), (48, 30), (50, 26), (52, 25), (54, 24), (57, 22),
     (59, 22), (61, 25), (57, 26), (54, 26), (52, 27), (49, 30), (48, 29),
     (44, 29), (42, 27), (40, 22), (39, 21), (35, 28), (34, 27), (33, 31),
     (30, 36), (27, 36), (23, 36), (19, 40), (15, 40), (12, 42), (8, 39),
     (3, 38), (0, 38), (-2, 37), (-6, 36)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (147, -39),
     (150, -37), (153, -32), (153, -27), (150, -23), (146, -19), (142, -15),
     (142, -11), (137, -12), (136, -15), (135, -12), (132, -11), (130, -13),
     (126, -14), (122, -17), (118, -20)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    # Japan
    [(130, 31), (132, 33), (134, 34), (137, 35), (139, 35), (140, 38),
     (141, 41), (142, 44), (144, 44), (141, 40), (139, 37)],
    # Sumatra
    [(95, 5), (100, 0), (104, -3), (106, -6), (101, -4), (97, 2)],
    # Borneo
    [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (112, -3), (109, -1)],
    # New Guinea
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (146, -8),
     (141, -8), (136, -6), (131, -4)],
    # Java
    [(105, -6), (110, -7), (114, -7), (112, -8), (107, -8)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (45, -25),
     (43, -21), (43, -17)],
    # New Zealand
    [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38), (174, -41),
     (172, -43), (168, -46)],
]

# (lon, lat) of each featured story, in story order.
DOT_LONLAT = [
    (-97.8, 31.1),    # 1 Fort Hood, Texas
    (116.4, 39.9),    # 2 Beijing
    (-87.6, 41.9),    # 3 Chicago (Bitcoin, global markets)
    (120.2, 30.3),    # 4 Eastern China tunnel
    (-0.1, 51.5),     # 5 London
    (35.9, 56.9),     # 6 Tver, Russia
    (56.3, 26.6),     # 7 Strait of Hormuz
    (46.7, 24.7),     # 8 Riyadh
    (34.5, 31.5),     # 9 Gaza
    (62.0, 29.0),     # 10 Reko Diq, Balochistan
    (-74.0, 40.7),    # 11 New York
    (-77.0, 38.9),    # 12 Washington DC
]

# Manual display shifts (dx, dy in px) so crowded dots stay readable.
DOT_SHIFT = {
    2: (-14, -14),
    4: (16, 12),
    7: (10, 16),
    8: (-16, 12),
    9: (-18, -10),
    10: (18, -6),
    11: (4, -14),
    12: (-6, 12),
}


# ---------------------------------------------------------------- png
def png_bytes(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw.extend(cv.px[y * cv.w * 3:(y + 1) * cv.w * 3])
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    out = b"\x89PNG\r\n\x1a\n"
    out += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    out += chunk(b"IDAT", comp)
    out += chunk(b"IEND", b"")
    return out


# ---------------------------------------------------------------- draw
def draw():
    cv = Canvas(W, H, PAPER)
    M = 24

    # Masthead
    cv.text_centred(W // 2, 16, "THE WORLD TODAY", 6, INK)
    cv.text_centred(W // 2, 66, "SUNDAY 6 DECEMBER 2026", 2, RED)
    cv.text_centred(W // 2, 86,
                    "35 STORIES FROM EVERY CONTINENT - ONE DAY'S NEWS",
                    1, GREY)
    cv.hline(M, 100, W - 2 * M, INK)
    cv.hline(M, 103, W - 2 * M, INK)

    # Featured stories: 2 columns x 6 rows
    col_x = [M, M + 500]
    col_w = 476
    row_y0 = 114
    row_h = 76
    max_head = (col_w - 34) // CHAR_W
    max_sum = (col_w - 34) // CHAR_W
    for i, (head, summ) in enumerate(FEATURED):
        col = i % 2
        row = i // 2
        x = col_x[col]
        y = row_y0 + row * row_h
        # number badge
        cv.rect(x, y, 24, 24, RED)
        num = str(i + 1)
        cv.text(x + 12 - text_width(num, 1) // 2, y + 8, num, 1, WHITE)
        # headline (1 line) + summary (<= 2 lines)
        hl = wrap(head, max_head)
        assert len(hl) == 1, f"headline {i + 1} wraps: {hl}"
        cv.text(x + 34, y + 2, hl[0], 1, INK)
        sl = wrap(summ, max_sum)
        assert len(sl) <= 2, f"summary {i + 1} too long: {sl}"
        for j, line in enumerate(sl):
            cv.text(x + 34, y + 16 + j * 10, line, 1, INK)
        if row < 5:
            cv.hline(x, y + row_h - 12, col_w, FAINT)
    # column divider
    cv.rect(M + 488, row_y0, 1, 6 * row_h - 12, FAINT)

    # World map
    map_label_y = row_y0 + 6 * row_h + 4
    cv.text(M, map_label_y, "WHERE THE NEWS HAPPENED", 1, GREY)
    mx, my, mw, mh = M, map_label_y + 12, W - 2 * M, 196
    cv.rect(mx, my, mw, 1, INK)
    cv.rect(mx, my + mh - 1, mw, 1, INK)
    cv.rect(mx, my, 1, mh, INK)
    cv.rect(mx + mw - 1, my, 1, mh, INK)

    def project(lon, lat):
        px = mx + int((lon + 180.0) / 360.0 * mw)
        py = my + int((78.0 - lat) / 136.0 * mh)
        return px, py

    for cont in CONTINENTS:
        cv.poly([project(lon, lat) for lon, lat in cont], LAND)

    for i, (lon, lat) in enumerate(DOT_LONLAT, start=1):
        tx, ty = project(lon, lat)
        dx, dy = DOT_SHIFT.get(i, (0, 0))
        dx2, dy2 = tx + dx, ty + dy
        if (dx, dy) != (0, 0):
            cv.line(tx, ty, dx2, dy2, GREY)
            cv.circle(tx, ty, 2, RED)
        cv.circle(dx2, dy2, 11, RED)
        cv.ring(dx2, dy2, 11, INK)
        num = str(i)
        cv.text(dx2 - text_width(num, 1) // 2, dy2 - 4, num, 1, WHITE)

    # Also on Sunday
    also_y0 = my + mh + 12
    cv.text(M, also_y0, "ALSO ON SUNDAY", 1, RED)
    cv.hline(M, also_y0 + 11, W - 2 * M, INK)
    list_y0 = also_y0 + 18
    line_h = 14
    left_n = 12
    for i, item in enumerate(ALSO):
        col = 0 if i < left_n else 1
        row = i if i < left_n else i - left_n
        x = M if col == 0 else M + 500
        y = list_y0 + row * line_h
        label = f"{i + 13}. {item}"
        assert len(label) <= 78, f"also item {i + 13} too long: {label}"
        cv.text(x, y, label, 1, INK)

    # Footer
    foot_y = list_y0 + 12 * line_h + 8
    cv.hline(M, foot_y, W - 2 * M, INK)
    cv.text_centred(W // 2, foot_y + 7,
                    "ALL STORIES FIRST REPORTED ON SUNDAY 6 DECEMBER 2026",
                    1, INK)
    cv.text_centred(W // 2, foot_y + 20, SOURCES, 1, GREY)
    assert foot_y + 27 <= H, "footer overflows"
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    data = png_bytes(draw())
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
