#!/usr/bin/env python3
"""news-image-20261127 -- one-page newspaper front page for Friday 27 Nov 2026.

Pure Python 3.13 stdlib only. Renders 36 dated stories onto a 1024x1024
cream newspaper page and writes exactly one PNG (entry.png) into the
directory named by MAKEFUN_OUTPUT_DIR (default /output).

All text is drawn with a hand-defined 5x7 pixel font below; the masthead
re-uses those glyphs at a large scale with added serif feet. The PNG is
encoded by hand with zlib + struct. Output is fully deterministic.
"""

import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (251, 248, 239)
INK = (16, 16, 16)
RED = (176, 32, 26)
NAVY = (16, 32, 64)
BLUE = (28, 68, 116)
TEAL = (12, 94, 88)
GOLD = (178, 128, 24)
GREEN = (46, 110, 58)
GREY = (98, 96, 90)
SKY = (214, 230, 240)
TAN = (232, 214, 178)
DARK = (24, 28, 48)

# ---------------------------------------------------------------- font
# Each glyph is 7 rows of 5 bits, most-significant bit on the left.
# Written out by hand for this page; only the characters the page needs.
_G = {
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
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    ",": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x04),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    "-": (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),
    "\u2014": (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),
    "\u00b7": (0x00, 0x00, 0x04, 0x04, 0x00, 0x00, 0x00),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x00),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    "*": (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
}


def _chunk(data):
    return struct.pack(">I", len(data)) + data


def _crc(tag, data):
    return struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def encode_png(rgb, width, height):
    """Encode a flat RGB bytearray as a PNG (filter 0, one IDAT)."""
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    out = bytearray(b"\x89PNG\r\n\x1a\n")
    for tag, payload in ((b"IHDR", ihdr),
                         (b"IDAT", zlib.compress(bytes(raw), 9)),
                         (b"IEND", b"")):
        out += struct.pack(">I", len(payload)) + tag + payload + _crc(tag, payload)
    return bytes(out)


# ---------------------------------------------------------------- canvas
class Page:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.px = bytearray(PAPER * (w * h))

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(col)

    def rect(self, x, y, w, h, col):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(col) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, col, t=1):
        self.rect(x, y, w, t, col)

    def vline(self, x, y, h, col, t=1):
        self.rect(x, y, t, h, col)

    def line(self, x0, y0, x1, y1, col, t=1):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, col)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, col, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, col)
                elif abs(d2 - r * r) <= r:
                    self.set(xx, yy, col)

    def poly(self, pts, col):
        """Scanline-fill a polygon given as [(x, y), ...]."""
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
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.rect(int(xs[k]), y, int(xs[k + 1]) - int(xs[k]) + 1, 1, col)

    def frame(self, x, y, w, h, col, t=1):
        self.rect(x, y, w, t, col)
        self.rect(x, y + h - t, w, t, col)
        self.rect(x, y, t, h, col)
        self.rect(x + w - t, y, t, h, col)


# ---------------------------------------------------------------- text
def text_w(s, scale=1, spacing=1):
    return len(s) * (5 * scale + spacing) - spacing if s else 0


def draw_text(pg, x, y, s, scale=1, col=INK, spacing=1, bold=False):
    cx = x
    for ch in s:
        glyph = _G.get(ch.upper(), _G["?"])
        for row in range(7):
            bits = glyph[row]
            for c in range(5):
                if bits & (1 << (4 - c)):
                    pg.rect(cx + c * scale, y + row * scale, scale, scale, col)
                    if bold:
                        pg.rect(cx + c * scale + 1, y + row * scale,
                                scale, scale, col)
        cx += 5 * scale + spacing
    return cx


def draw_text_centred(pg, cx, y, s, scale=1, col=INK, spacing=1, bold=False):
    draw_text(pg, cx - text_w(s, scale, spacing) // 2, y, s,
              scale, col, spacing, bold)


def wrap(s, max_w, scale=1, spacing=1):
    """Greedy word wrap; returns list of lines that fit max_w pixels."""
    lines, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale, spacing) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(pg, x, y, s, max_w, scale=1, col=INK, spacing=1,
                 bold=False, lh=None):
    lh = lh or (7 * scale + 2)
    for i, ln in enumerate(wrap(s, max_w, scale, spacing)):
        draw_text(pg, x, y + i * lh, ln, scale, col, spacing, bold)
    return y + len(wrap(s, max_w, scale, spacing)) * lh


def draw_masthead(pg, x, y, s, scale=6):
    """Large serif masthead: pixel glyphs plus slab-serif feet."""
    cx = x
    for ch in s:
        if ch == " ":
            cx += 5 * scale + scale
            continue
        glyph = _G.get(ch.upper(), _G["?"])
        for row in range(7):
            bits = glyph[row]
            for c in range(5):
                if bits & (1 << (4 - c)):
                    pg.rect(cx + c * scale, y + row * scale, scale, scale, INK)
        # serif feet: short bars at cap height and baseline, except the
        # pointed bottom of V, whose bar would make it read as a U
        pg.rect(cx, y - 2, 5 * scale, 2, INK)
        if ch.upper() != "V":
            pg.rect(cx, y + 7 * scale, 5 * scale, 2, INK)
        cx += 5 * scale + scale
    return cx


# ---------------------------------------------------------------- data
MX = 28                      # left margin
CW = W - 2 * MX              # 968 content width

LEADS = [
    dict(num=1, kick="1 \u00b7 KYIV REGION, UKRAINE \u2014 WAR",
         head="RUSSIA FIRES 155 DRONES OVERNIGHT; 27 SITES HIT",
         body="AIR DEFENCES DOWN 110. NINE HURT IN KHARKIV AND IZIUM; "
              "ZELENSKYY WARNS A NEW MASS STRIKE IS COMING."),
    dict(num=2, kick="2 \u00b7 KYIV \u2014 WAR",
         head="ZELENSKYY WARNS OF NEW MASS STRIKE IN DAYS",
         body="KYIV SAYS RUSSIA IS READYING ANOTHER LARGE ATTACK ON ENERGY "
              "SITES; PEOPLE TOLD TO HEED AIR-RAID ALERTS."),
    dict(num=3, kick="3 \u00b7 KUWAIT CITY \u2014 GULF",
         head="TWO ITALIANS KILLED IN DRONE STRIKE ON KUWAIT BASE",
         body="RHEINMETALL TECHNICIANS DIE AT AN AIR-DEFENCE STATION; KUWAIT "
              "AND ITALY BLAME IRAN. TEHRAN DENIES IT."),
]

TILES = [
    dict(num=4, kick="4 \u00b7 PYONGYANG \u2014 ARMS",
         head="N KOREA HALTS MISSILES AND SHELLS FOR RUSSIA",
         body="KYIV INTEL SAYS KN-23 DELIVERIES PAUSED AND RUSSIAN MILITARY "
              "FLIGHTS BARRED AFTER A ROW OVER DEBTS."),
    dict(num=5, kick="5 \u00b7 BRUSSELS \u2014 EUROPE",
         head="DE GUINDOS PICKED TO LEAD THE ECB",
         body="BANK OF SPAIN CHIEF SUCCEEDS LAGARDE ON 7 FEB; FIRST SPANIARD "
              "TO RUN THE EUROZONE'S CENTRAL BANK."),
    dict(num=6, kick="6 \u00b7 BRUSSELS \u2014 BUDGET",
         head="EU BUDGET SUMMIT ENDS IN IMPASSE",
         body="LEADERS PUT OFF A DEAL TO DECEMBER AS UKRAINE AID AND A US "
              "TAX WARNING SPLIT THE ROOM."),
    dict(num=7, kick="7 \u00b7 NEW YORK \u2014 MARKETS",
         head="FUTURES SURGE ON BLACK FRIDAY RETURN",
         body="NASDAQ-100 FUTURES JUMP 1.5% AND THE S&P TOPS 7,300 AS WALL "
              "STREET REOPENS AFTER THANKSGIVING."),
    dict(num=8, kick="8 \u00b7 KINSHASA \u2014 HEALTH",
         head="CONGO EBOLA CASES PASS 12,000",
         body="FIGHTING DISRUPTS AID AS THE OUTBREAK WIDENS; HEALTH WORKERS "
              "WARN OF A WIDENING CRISIS."),
    dict(num=9, kick="9 \u00b7 GAZA CITY \u2014 WAR",
         head="ISRAELI STRIKES FLATTEN FIVE GAZA BLOCKS",
         body="DOZENS OF FAMILIES DISPLACED AS HAMAS WEIGHS ITS RESPONSE TO "
              "THE ESCALATING STRIKES."),
    dict(num=10, kick="10 \u00b7 WASHINGTON \u2014 DIPLOMACY",
         head="TRUMP URGES PUTIN TO END AGGRESSION",
         body="THE PRESIDENT AND NATO CHIEF RUTTE WARN MOSCOW NOT TO ESCALATE "
              "AS THE WAR GRINDS ON."),
    dict(num=11, kick="11 \u00b7 HELSINKI \u2014 DEFENCE",
         head="FINLAND BUYS 168 CV90 FIGHTING VEHICLES",
         body="HELSINKI SIGNS A 2.8BN EURO DEAL WITH SWEDEN AS IT HARDENS "
              "ITS EASTERN BORDER."),
    dict(num=12, kick="12 \u00b7 LONDON \u2014 DEFENCE",
         head="BRITAIN CALLS 100,000 VETERANS TO ARMS",
         body="LETTERS GO OUT AS THE UK TESTS RESERVE MOBILISATION PLANS "
              "AMID WARNINGS OF WIDER WAR."),
    dict(num=13, kick="13 \u00b7 JAZAN, SAUDI ARABIA \u2014 GULF",
         head="REFINERY STRIKE KILLS ONE IN JAZAN",
         body="A REFINERY WORKER DIES AS THE SAUDI-LED COALITION HITS A "
              "HOUTHI LAUNCH SITE AFTER THE ARAMCO ATTACK."),
    dict(num=14, kick="14 \u00b7 HONG KONG \u2014 MEMORY",
         head="CITY MOURNS 168 FIRE VICTIMS, ONE YEAR ON",
         body="FLOWERS AT WANG FUK COURT AS A REPORT BLAMES SAFETY FAILURES "
              "FOR THE TAI PO BLAZE."),
    dict(num=15, kick="15 \u00b7 TALLINN \u2014 NATO",
         head="ESTONIA SCRAMBLES NATO JETS ON DRONE THREAT",
         body="AIR THREAT WARNING IN SIX REGIONS AS NATO JETS SCRAMBLE OVER "
              "POSSIBLE DRONE ACTIVITY."),
]

NUMBERS = [
    ("1,648,161", "RUSSIAN TROOPS LOST SINCE FEB 2022, KYIV'S GENERAL STAFF SAYS"),
    ("155", "DRONES RUSSIA FIRED AT UKRAINE OVERNIGHT"),
    ("100,000", "UK VETERANS CONTRACTED OVER MILITARY READINESS"),
    ("EUR45BN", "EU LOAN FOR UKRAINE, BACKED BY 24 STATES"),
    ("12,000", "EBOLA CASES IN DR CONGO AS FIGHTING DISRUPTS AID"),
    ("$12.9BN", "FORECAST US ONLINE BLACK FRIDAY SPENDING"),
]

REGIONS = [("EUROPE 10", BLUE), ("MIDDLE EAST 6", RED), ("AMERICAS 5", TEAL),
           ("ASIA-PACIFIC 12", GOLD), ("AFRICA 2", GREEN), ("WORLD 1", GREY)]

ALSO = [
    (16, "DHAKA", "Bangladesh workers clash with police over wages"),
    (17, "SEOUL", "US weighs higher taxes on Korean industry"),
    (18, "FRANKFURT", "SAP flags security incident, no data taken"),
    (19, "NEW DELHI", "Delhi air stays 'poor' at AQI 228"),
    (20, "ISLAMABAD", "Pakistan hosts Saudi-Turkey defence talks"),
    (21, "JAKARTA", "13 die in Indonesia gold mine flood"),
    (22, "CANBERRA", "Australia sanctions two Iranian agents"),
    (23, "DAMASCUS", "Syria names ex-SDF chief to parliament"),
    (24, "KHARTOUM", "Sudan families return to ruined homes"),
    (25, "CHIANG MAI", "Lanterns light up Thailand festival"),
    (26, "WORLD", "Amazon staff protest in 20+ nations"),
    (27, "ROME", "Italy mourns two technicians killed in Kuwait"),
    (28, "RUSSIA", "Ukraine damages five warplanes at airbase"),
    (29, "JERUSALEM", "Judges seek end to Netanyahu trial"),
    (30, "ANKARA", "Turkey sets 2028 vote; Erdogan to run"),
    (31, "KYIV", "Ukraine downs drone with laser in world first"),
    (32, "EAST LANSING", "Michigan State tops Arkansas 70-67"),
    (33, "BAGHDAD", "Iraq shuts two Kurdistan border crossings"),
    (34, "KATHMANDU", "Thousands still in camps after Nepal floods"),
    (35, "SYDNEY", "German golfer's albatross leads Australian PGA"),
    (36, "TOKYO", "BOJ warns on digital money, AI risks"),
]

# (pin number, lon, lat, manual nudge in px)
PINS = [
    (1, 30, 50, 22, 16), (2, -77, 39, -14, 12), (3, 48, 29, 18, 0),
    (4, 126, 39, -20, -12), (5, 4, 51, -20, -10), (7, -74, 41, 14, -10),
    (8, 15, -4, 0, 0), (9, 34, 31, -14, 12), (11, 25, 60, -24, -18),
    (12, 0, 51, -22, 10), (13, 42, 17, 14, 14), (14, 114, 22, 0, 0),
    (15, 25, 59, 16, 10), (16, 90, 24, 16, -14), (17, 127, 37, 0, 0),
    (18, 9, 50, 14, 12), (19, 77, 29, 0, 12), (20, 73, 34, 0, -12),
    (21, 107, -6, -12, 8), (22, 149, -35, -18, 10), (23, 36, 33, -16, -12),
    (24, 33, 16, -20, 14), (25, 99, 19, 10, 12), (27, 12, 42, -12, 12),
    (29, 35, 32, 14, 10), (30, 33, 40, -10, -20), (32, -84, 43, -12, -8),
    (33, 44, 33, 12, -8), (34, 85, 28, 12, 6), (35, 151, -34, 0, 0),
    (36, 140, 36, 0, 0),
]


# ---------------------------------------------------------------- top sections
def top_sections(pg):
    # 1. navy strip
    pg.rect(0, 0, W, 22, NAVY)
    draw_text_centred(pg, W // 2, 7,
                      "THE WORLD IN ONE DAY \u00b7 36 STORIES \u00b7 6 REGIONS "
                      "\u00b7 EVERY ONE DATED FRIDAY 27 NOVEMBER 2026",
                      1, (255, 255, 255))
    # 2. masthead, centred
    head = "FRIDAY 27 NOVEMBER 2026"
    draw_masthead(pg, (W - text_w(head, 6)) // 2, 30, head, 6)
    pg.hline(MX, 80, CW, INK, 2)
    # 3. subhead: tall condensed red line, centred
    sub = ("155 DRONES HIT UKRAINE OVERNIGHT - TWO ITALIANS KILLED IN KUWAIT "
           "DRONE STRIKE - N KOREA CUTS ARMS TO RUSSIA")
    x = (W - text_w(sub, 1)) // 2
    for ch_i, ch in enumerate(sub):
        glyph = _G.get(ch.upper(), _G["?"])
        cx = x + ch_i * 6
        for row in range(7):
            bits = glyph[row]
            for c in range(5):
                if bits & (1 << (4 - c)):
                    pg.rect(cx + c, 86 + row * 2, 1, 2, RED)
    pg.hline(MX, 104, CW, INK, 1)
    # 4. numbers strip: 6 columns
    colw = CW // 6
    y = 110
    for i, (num, cap) in enumerate(NUMBERS):
        cx = MX + i * colw
        draw_text(pg, cx + 4, y, num, 3, RED, bold=True)
        draw_wrapped(pg, cx + 4, y + 26, cap, colw - 10, 1, INK, lh=8)
        if i:
            pg.vline(cx, y, 48, (200, 195, 180), 1)
    pg.hline(MX, 162, CW, INK, 1)
    # 5. region bar
    y = 166
    seg = CW // 6
    for i, (label, col) in enumerate(REGIONS):
        pg.rect(MX + i * seg, y, seg - 1, 20, col)
        draw_text_centred(pg, MX + i * seg + seg // 2, y + 7, label, 1,
                          (255, 255, 255), bold=True)
    return 192


# ---------------------------------------------------------------- lead scenes
def scene_lead1(pg, x, y, w, h):
    pg.rect(x, y, w, h, DARK)
    pg.circle(x + w - 34, y + 20, 11, (240, 230, 190))          # moon
    pg.poly([(x + 78, y + h), (x + 118, y + 6), (x + 134, y + 6),
             (x + 106, y + h)], (235, 230, 180))                # searchlight
    for bx, bw, bh in ((0, 52, 58), (58, 44, 76), (108, 60, 48),
                       (174, 46, 66), (226, 50, 54), (282, 32, 62)):
        pg.rect(x + bx, y + h - bh, bw, bh, (10, 14, 30))
        for wy in range(y + h - bh + 7, y + h - 6, 12):
            for wx in range(x + bx + 7, x + bx + bw - 6, 12):
                if (wx + wy) % 24 == 0:
                    pg.rect(wx, wy, 4, 5, (250, 200, 90))
    pg.rect(x + 238, y + 22, 16, 3, INK)                        # drone body
    pg.rect(x + 232, y + 24, 4, 2, INK)
    pg.rect(x + 254, y + 24, 4, 2, INK)
    pg.circle(x + 246, y + 20, 2, RED)


def scene_lead2(pg, x, y, w, h):
    pg.rect(x, y, w, h, (18, 12, 26))
    # angled red searchlight beams crossing (no concentric rings)
    pg.poly([(x + 20, y + h), (x + 150, y + 8), (x + 168, y + 8),
             (x + 60, y + h)], (176, 32, 26))
    pg.poly([(x + w - 20, y + h), (x + w - 170, y + 8), (x + w - 152, y + 8),
             (x + w - 60, y + h)], (200, 60, 40))
    pg.line(x + 30, y + 12, x + w - 30, y + h - 30, (220, 90, 70), 1)
    # warning triangle with exclamation mark
    cx, ty = x + w // 2, y + 18
    pg.poly([(cx, ty), (cx - 26, ty + 44), (cx + 26, ty + 44)], RED)
    pg.poly([(cx, ty + 7), (cx - 19, ty + 38), (cx + 19, ty + 38)],
            (250, 210, 90))
    pg.rect(cx - 2, ty + 15, 4, 16, RED)
    pg.rect(cx - 2, ty + 35, 4, 4, RED)
    for bx in range(0, w, 34):                                   # lit windows
        pg.rect(x + bx + 8, y + h - 12, 10, 7, (250, 200, 90))


def scene_lead3(pg, x, y, w, h):
    pg.rect(x, y, w, h, (238, 222, 180))
    pg.circle(x + w - 36, y + 22, 13, (250, 238, 200))           # pale sun
    pg.rect(x, y + h - 22, w, 22, (206, 178, 130))               # desert ground
    pg.rect(x + 18, y + h - 52, 90, 30, (176, 158, 128))         # beige building
    pg.rect(x + 30, y + h - 46, 14, 10, (60, 60, 60))
    pg.rect(x + 60, y + h - 46, 14, 10, (60, 60, 60))
    pg.line(x + 150, y + h - 22, x + 150, y + 18, (90, 90, 90), 3)
    pg.line(x + 150, y + 18, x + 176, y + 18, (90, 90, 90), 2)   # antenna
    pg.line(x + 150, y + 26, x + 132, y + 26, (90, 90, 90), 2)
    pg.poly([(x + 200, y + 30), (x + 232, y + 18), (x + 240, y + 26),
             (x + 214, y + 44)], (120, 120, 120))                # radar dish
    pg.line(x + 214, y + 46, x + 214, y + h - 22, (90, 90, 90), 3)
    pg.circle(x + 214, y + 46, 4, (90, 90, 90))


def draw_leads(pg, y0):
    colw = (CW - 24) // 3
    scenes = (scene_lead1, scene_lead2, scene_lead3)
    for i, lead in enumerate(LEADS):
        x = MX + i * (colw + 12)
        scenes[i](pg, x, y0, colw, 76)
        draw_text(pg, x, y0 + 82, lead["kick"], 1, RED, bold=True)
        draw_wrapped(pg, x, y0 + 94, lead["head"], colw, 2, INK,
                     bold=False, lh=15)
        draw_wrapped(pg, x, y0 + 126, lead["body"], colw, 1, INK, lh=8)
        if i:
            pg.vline(x - 6, y0, 152, (200, 195, 180), 1)
    return y0 + 158


# ---------------------------------------------------------------- tile scenes
def _eu_flag(pg, x, y, w, h):
    pg.rect(x, y, w, h, BLUE)
    for k in range(12):
        import math
        a = 2 * math.pi * k / 12
        pg.circle(int(x + w / 2 + (w / 2 - 8) * math.cos(a)),
                  int(y + h / 2 + (h / 2 - 8) * math.sin(a)), 2, (250, 210, 60))


def scene_tile(pg, num, x, y, w, h):
    if num == 4:      # missile launcher
        pg.rect(x, y, w, h, SKY)
        pg.rect(x, y + h - 12, w, 12, (150, 140, 110))
        pg.rect(x + 20, y + h - 26, 110, 14, (70, 90, 60))
        pg.circle(x + 44, y + h - 10, 6, INK)
        pg.circle(x + 84, y + h - 10, 6, INK)
        pg.line(x + 130, y + h - 26, x + 190, y + 6, (120, 30, 25), 5)
        pg.circle(x + 192, y + 5, 4, RED)
    elif num == 5:    # classical bank
        pg.rect(x, y, w, h, (228, 222, 205))
        pg.poly([(x + 40, y + 4), (x + w - 40, y + 4), (x + w // 2, y + 18)],
                (150, 130, 95))
        pg.rect(x + 30, y + 18, w - 60, 4, (120, 100, 70))
        for cx in range(x + 42, x + w - 30, 34):
            pg.rect(cx, y + 22, 10, h - 26, (200, 185, 150))
        pg.rect(x + 20, y + h - 6, w - 40, 6, (120, 100, 70))
    elif num == 6:    # three EU flags
        pg.rect(x, y, w, h, (240, 238, 228))
        fw = (w - 40) // 3
        for i in range(3):
            _eu_flag(pg, x + 16 + i * (fw + 6), y + 10, fw, h - 20)
    elif num == 7:    # rising chart
        pg.rect(x, y, w, h, (235, 242, 235))
        pg.line(x + 8, y + h - 12, x + 60, y + 30, GREEN, 3)
        pg.line(x + 60, y + 30, x + 110, y + 34, GREEN, 3)
        pg.line(x + 110, y + 34, x + 170, y + 12, GREEN, 3)
        pg.line(x + 170, y + 12, x + w - 10, y + 6, GREEN, 3)
        pg.poly([(x + w - 18, y + 2), (x + w - 4, y + 6), (x + w - 18, y + 12)],
                GREEN)
    elif num == 8:    # medical tent
        pg.rect(x, y, w, h, (245, 240, 225))
        pg.poly([(x + 50, y + 12), (x + w - 50, y + 12), (x + w - 20, y + h - 8),
                 (x + 20, y + h - 8)], (250, 250, 245))
        pg.rect(x + w // 2 - 16, y + 22, 32, 10, RED)
        pg.rect(x + w // 2 - 5, y + 11, 10, 32, RED)
        for dx, dy in ((24, 8), (w - 30, 14), (30, h - 14), (w - 40, h - 10)):
            pg.circle(x + dx, y + dy, 3, RED)
    elif num == 9:    # ruined blocks
        pg.rect(x, y, w, h, (210, 208, 200))
        pg.rect(x + 14, y + 18, 46, h - 18, (130, 128, 120))
        pg.rect(x + 70, y + 30, 40, h - 30, (150, 148, 140))
        pg.rect(x + 120, y + 10, 50, h - 10, (110, 108, 100))
        pg.poly([(x + 180, y + 34), (x + 210, y + 24), (x + w - 8, y + 40),
                 (x + 180, y + h)], (140, 138, 130))
        pg.rect(x, y + h - 8, w, 8, (100, 98, 92))
    elif num == 10:   # US + Russian flags
        pg.rect(x, y, w, h, (240, 238, 228))
        fw, fh = (w - 30) // 2, h - 16
        pg.rect(x + 10, y + 8, fw, fh, (255, 255, 255))
        for s in range(0, fh, 8):
            pg.rect(x + 10, y + 8 + s, fw, 4, RED)
        pg.rect(x + 10, y + 8, fw // 2, fh // 2, BLUE)
        pg.rect(x + 20 + fw, y + 8, fw, fh // 3, (255, 255, 255))
        pg.rect(x + 20 + fw, y + 8 + fh // 3, fw, fh // 3, BLUE)
        pg.rect(x + 20 + fw, y + 8 + 2 * fh // 3, fw, fh // 3, RED)
    elif num == 11:   # armoured vehicle
        pg.rect(x, y, w, h, SKY)
        pg.rect(x, y + h - 12, w, 12, (150, 140, 110))
        pg.rect(x + 30, y + 18, 150, 18, (70, 90, 60))
        pg.rect(x + 90, y + 8, 60, 12, (60, 80, 52))
        pg.line(x + 150, y + 10, x + 195, y + 4, (50, 70, 45), 4)
        for cx in (60, 100, 140, 170):
            pg.circle(x + cx, y + h - 12, 7, INK)
    elif num == 12:   # envelope with red star seal
        pg.rect(x, y, w, h, (238, 236, 228))
        pg.rect(x + 40, y + 12, w - 80, h - 24, (255, 255, 255))
        pg.frame(x + 40, y + 12, w - 80, h - 24, (120, 115, 105), 1)
        pg.line(x + 40, y + 12, x + w // 2, y + h // 2 + 4, (150, 145, 135), 1)
        pg.line(x + w - 40, y + 12, x + w // 2, y + h // 2 + 4, (150, 145, 135), 1)
        pg.circle(x + w // 2, y + h // 2 + 2, 10, RED)
        pg.circle(x + w // 2, y + h // 2 + 2, 5, (250, 210, 90))
    elif num == 13:   # refinery
        pg.rect(x, y, w, h, (225, 215, 195))
        pg.rect(x + 20, y + 22, 26, h - 22, (120, 115, 105))
        pg.rect(x + 54, y + 14, 22, h - 14, (140, 135, 125))
        pg.rect(x + 84, y + 28, 60, h - 28, (160, 155, 145))
        pg.poly([(x + 170, y + 12), (x + 178, y + 2), (x + 186, y + 12)],
                (250, 170, 40))
        pg.circle(x + 178, y + 16, 5, (250, 120, 30))
        pg.circle(x + 60, y + 8, 10, (90, 85, 80))
        pg.circle(x + 76, y + 4, 8, (110, 105, 100))
    elif num == 14:   # three candles
        pg.rect(x, y, w, h, (28, 24, 34))
        for cx in (w // 4, w // 2, 3 * w // 4):
            pg.circle(x + cx, y + 10, 4, (250, 170, 40))
            pg.rect(x + cx - 5, y + 16, 10, h - 24, (245, 242, 232))
    elif num == 15:   # fighter jet + radar blip
        pg.rect(x, y, w, h, SKY)
        pg.poly([(x + 60, y + 22), (x + 150, y + 26), (x + 60, y + 32)],
                (90, 95, 105))
        pg.poly([(x + 110, y + 20), (x + 128, y + 8), (x + 134, y + 24)],
                (90, 95, 105))
        pg.poly([(x + 110, y + 32), (x + 128, y + 44), (x + 134, y + 28)],
                (90, 95, 105))
        pg.circle(x + w - 52, y + h // 2, 13, RED, fill=False)
        pg.circle(x + w - 52, y + h // 2, 4, RED)


def draw_tiles(pg, y0):
    colw = (CW - 36) // 4
    rowh = 110
    for r in range(3):
        y = y0 + r * rowh
        for c in range(4):
            t = TILES[r * 4 + c]
            x = MX + c * (colw + 12)
            scene_tile(pg, t["num"], x, y, colw, 44)
            draw_text(pg, x, y + 48, t["kick"], 1, RED, bold=True)
            draw_wrapped(pg, x, y + 60, t["head"], colw, 2, INK,
                         bold=False, lh=14, spacing=0)
            nlines = len(wrap(t["head"], colw, 2, spacing=0))
            draw_wrapped(pg, x, y + 60 + nlines * 14 + 2, t["body"],
                         colw, 1, INK, lh=7, spacing=0)
    return y0 + 3 * rowh


# ---------------------------------------------------------------- map
def draw_map(pg, y0):
    draw_text(pg, MX, y0, "WHERE IT HAPPENED", 2, INK, bold=True)
    draw_text(pg, MX + 260, y0 + 2, "PINS = STORY NUMBERS", 1, RED, bold=True)
    x0, y1, mw, mh = MX, y0 + 18, CW, 168
    pg.rect(x0, y1, mw, mh, SKY)
    pg.frame(x0, y1, mw, mh, INK, 1)
    for gx in range(x0, x0 + mw, 48):
        pg.vline(gx, y1, mh, (190, 205, 220), 1)
    for gy in range(y1, y1 + mh, 28):
        pg.hline(x0, gy, mw, (190, 205, 220), 1)
    # rough tan landmasses (flat polygons, equirectangular-ish)
    land = (222, 203, 164)
    pg.poly([(x0 + 30, y1 + 20), (x0 + 210, y1 + 12), (x0 + 250, y1 + 55),
             (x0 + 190, y1 + 95), (x0 + 90, y1 + 85), (x0 + 40, y1 + 55)],
            land)                                                     # N America
    pg.poly([(x0 + 210, y1 + 100), (x0 + 270, y1 + 105), (x0 + 260, y1 + 150),
             (x0 + 215, y1 + 145)], land)                             # S America
    pg.poly([(x0 + 420, y1 + 30), (x0 + 560, y1 + 18), (x0 + 600, y1 + 55),
             (x0 + 540, y1 + 90), (x0 + 450, y1 + 80)], land)         # Europe
    pg.poly([(x0 + 430, y1 + 95), (x0 + 540, y1 + 92), (x0 + 560, y1 + 145),
             (x0 + 490, y1 + 160), (x0 + 440, y1 + 130)], land)       # Africa
    pg.poly([(x0 + 580, y1 + 35), (x0 + 760, y1 + 25), (x0 + 830, y1 + 70),
             (x0 + 760, y1 + 110), (x0 + 620, y1 + 95)], land)        # Asia
    pg.poly([(x0 + 780, y1 + 125), (x0 + 880, y1 + 120), (x0 + 900, y1 + 150),
             (x0 + 810, y1 + 155)], land)                             # Australia
    for num, lon, lat, dx, dy in PINS:
        px = int(x0 + (lon + 180) / 360 * mw) + dx
        py = int(y1 + (90 - lat) / 180 * mh) + dy
        pg.circle(px, py, 8, RED)
        pg.circle(px, py, 8, (255, 255, 255), fill=False)
        label = str(num)
        draw_text(pg, px - text_w(label, 1) // 2, py - 3, label, 1,
                  (255, 255, 255), bold=True)
    return y1 + mh


# ---------------------------------------------------------------- also / date check / footer
def draw_also(pg, y0):
    draw_text(pg, MX, y0, "ALSO ON FRIDAY 27 NOVEMBER \u2014 21 MORE STORIES",
              2, RED, bold=True)
    y = y0 + 20
    colw = CW // 3
    for col in range(3):
        for row in range(7):
            num, city, head = ALSO[col * 7 + row]
            draw_text(pg, MX + col * colw, y + row * 8,
                      "%d %s \u2014 %s" % (num, city, head), 1, INK,
                      spacing=0)
    return y + 7 * 8


def draw_date_check(pg, y0):
    text = ("LEFT OUT BECAUSE THEY HAPPENED ON EARLIER DAYS: KYIV BALLISTIC "
            "STRIKE, 7 HURT (25-26 NOV) \u00b7 DOW'S 1,100-PT PLUNGE "
            "(WED 25 NOV) \u00b7 HONG KONG FIRE ITSELF (26 NOV 2025) \u00b7 "
            "THANKSGIVING DAY (THU 26 NOV) \u00b7 CRIMEA BLACKOUT "
            "(THU 26 NOV) \u00b7 S&P -3.2% (WED 25 NOV) \u00b7 "
            "NVIDIA -3.9% (WED 25 NOV)")
    lines = wrap(text, CW - 24, 1)
    box_h = 16 + len(lines) * 8
    pg.frame(MX, y0, CW, box_h, RED, 2)
    draw_text(pg, MX + 8, y0 + 5, "DATE CHECK", 1, RED, bold=True)
    draw_wrapped(pg, MX + 12, y0 + 5 + 12, text, CW - 24, 1, INK, lh=8)
    return y0 + box_h


def draw_footer(pg, y0):
    draw_text_centred(pg, W // 2, y0,
                      "SOURCES: REUTERS \u00b7 AP \u00b7 AFP \u00b7 BBC \u00b7 "
                      "THE GUARDIAN \u00b7 CNN \u00b7 WSJ \u00b7 LE MONDE "
                      "\u2014 WIRES READ TO PRESS TIME 18:00 WIB, "
                      "FRI 27 NOV 2026 \u00b7 SCENES ARE DRAWN ILLUSTRATIONS",
                      1, INK)


# ---------------------------------------------------------------- main
def main():
    pg = Page()
    y = top_sections(pg)
    y = draw_leads(pg, y + 4)
    y = draw_tiles(pg, y + 6)
    y = draw_map(pg, y + 6)
    y = draw_also(pg, y + 8)
    y = draw_date_check(pg, y + 6)
    draw_footer(pg, y + 6)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "entry.png"), "wb") as f:
        f.write(encode_png(pg.px, W, H))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
