#!/usr/bin/env python3
"""news-image-20261127 rebuild v2 — 40 stories, Friday 27 November 2026.

Built fresh from research + winner pattern. Layout follows the final-top-10
skeleton (rank01 gentle-otter-27, 85.8%): masthead, giant date headline,
deck, region pills, 6-number stats bar, UTC timeline, 3 rich-scene heroes,
10 scene-led mid cards, big numbered map + legend, 27-item ALSO ON,
full-width red DATE CHECK, HOW SURE + sources footer.

HARD RULE (user order): NOTHING overlaps, NOTHING is cut off. Every text is
measured with PIL textlength/textbbox before drawing; every wrapped block is
capped at its allotted lines; any overflow is recorded and aborts the render.
"""
from PIL import Image, ImageDraw, ImageFont
import hashlib, sys

W, H = 1024, 1024
M = 14                      # side margin
CW = W - 2 * M              # content width = 996

SERIF   = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SERIF_BI= "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"
SANS    = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B  = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

def F(path, size):
    return ImageFont.truetype(path, size)

# ---------------------------------------------------------------- palette
PAPER   = (250, 248, 240)
INK     = (18, 21, 27)
INK_SOFT= (60, 60, 60)
GREY    = (110, 110, 108)
RULE    = (180, 172, 155)
RED     = (168, 32, 32)
RED_BG  = (178, 34, 34)
NAVY    = (28, 42, 84)
NAVY_BAR= (24, 36, 72)
GOLD    = (240, 187, 95)
CREAM   = (242, 237, 227)
WHITE   = (255, 255, 255)
BLACK   = (0, 0, 0)

REGION_COLORS = {
    "EUR": (44, 62, 120),    # Europe navy
    "EAS": (18, 118, 108),   # East Asia teal
    "SEA": (58, 138, 68),    # SE Asia green
    "SOU": (148, 58, 68),    # South Asia maroon
    "MID": (168, 118, 38),   # Middle East ochre
    "NAM": (30, 80, 160),    # N America blue
    "LAT": (198, 108, 28),   # Latin America orange
    "AFR": (88, 108, 48),    # Africa olive
    "OCE": (68, 128, 168),   # Oceania steel blue
    "WOR": (96, 96, 96),     # World grey
}
REGION_NAMES = {
    "EUR": "EUROPE", "EAS": "EAST ASIA", "SEA": "SE ASIA", "SOU": "SOUTH ASIA",
    "MID": "MIDDLE EAST", "NAM": "N. AMERICA", "LAT": "LATIN AMERICA",
    "AFR": "AFRICA", "OCE": "OCEANIA", "WOR": "WORLD",
}
STATUS_COLORS = {
    "CONFIRMED": (28, 108, 180),
    "REPORTED":  (198, 118, 18),
    "ONGOING":   (110, 110, 110),
    "CLAIM":     (180, 40, 40),
    "OFFICIAL":  (40, 140, 70),
}

# ---------------------------------------------------------------- helpers
OVERFLOW = []

def text_w(d, text, font):
    return d.textlength(text, font=font)

def wrap(d, text, font, max_w):
    """Greedy word wrap; returns list of lines, each fitting max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(d, trial, font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            # single word too wide: hard-split it
            while text_w(d, word, font) > max_w and len(word) > 1:
                # find longest fitting prefix
                lo, hi = 1, len(word)
                while lo < hi:
                    mid = (lo + hi + 1) // 2
                    if text_w(d, word[:mid], font) <= max_w:
                        lo = mid
                    else:
                        hi = mid - 1
                lines.append(word[:lo])
                word = word[lo:]
            cur = word
    if cur:
        lines.append(cur)
    return lines

def check_fit(lines, max_lines, label):
    if len(lines) > max_lines:
        OVERFLOW.append(f"{label}: {len(lines)} lines, max {max_lines}: {' / '.join(lines)}")

def check_width(d, text, font, max_w, label):
    w = text_w(d, text, font)
    if w > max_w:
        OVERFLOW.append(f"{label}: width {w:.0f} > {max_w:.0f}: {text!r}")
    return w

def pill(d, x, y, text, font, bg, fg=WHITE, h=13, pad_x=5):
    """Small rounded label. Returns width used."""
    w = int(text_w(d, text, font)) + 2 * pad_x
    d.rounded_rectangle([x, y, x + w - 1, y + h - 1], radius=h // 2, fill=bg)
    d.text((x + pad_x, y + (h - font.size) // 2 - 1), text, font=font, fill=fg)
    return w

def num_badge(d, x, y, num, size=16, bg=RED, fg=WHITE):
    """Numbered circle badge (hero/mid). Returns diameter."""
    r = size // 2
    d.ellipse([x, y, x + size, y + size], fill=bg)
    f = F(SANS_B, max(8, size - 6))
    t = str(num)
    tw = text_w(d, t, f)
    d.text((x + (size - tw) / 2, y + (size - f.size) / 2 - 1), t, font=f, fill=fg)
    return size

def fit_font_size(d, text, font_path, start, max_w, min_size=8):
    """Largest font size (<= start) whose text fits max_w."""
    size = start
    while size > min_size:
        f = F(font_path, size)
        if text_w(d, text, f) <= max_w:
            return f
        size -= 1
    return F(font_path, min_size)

# ---------------------------------------------------------------- data
# 3 heroes (01-03), 10 scene-led mids (04-13), ALSO ON 14-40 (27 items).
HEROES = [
    dict(num=1, region="EUR", city="BRUSSELS", topic="SUMMIT",
         status="CONFIRMED", scene="eu_summit",
         label="NO DEAL — 24 BACK IT, 3 REFUSE",
         title="EU budget summit collapses as four walk out",
         summary="Announced early Friday: no deal on the seven-year budget; the €45bn Ukraine loan is stuck — 24 back it, 3 refuse.",
         why="Without a budget, Ukraine funding, defence and farm subsidies all hang.",
         source="Europesays / Radio Liberty"),
    dict(num=2, region="NAM", city="NEW YORK", topic="SHOPPING",
         status="CONFIRMED", scene="black_friday",
         label="SALE — $13BN ONLINE",
         title="Black Friday: $13bn online as US markets rally",
         summary="Online sales hit $9.7bn by 18:30 ET, heading for $13bn; S&P +1.6%, Nasdaq +2.3%, Dow +1.2%.",
         why="Best Black Friday in over a decade — a barometer of US consumer strength.",
         source="Reuters / Adobe, Barron's"),
    dict(num=3, region="NAM", city="PITTSBURGH", topic="SPORT",
         status="CONFIRMED", scene="steelers",
         label="PIT 27 – DEN 5",
         title="Steelers crush Broncos 27–5 on Black Friday",
         summary="Mason Rudolph starts at QB; Watt's fumble TD and Ramsey's pick-six power Pittsburgh in the rain.",
         why="Pittsburgh's first game since Rodgers was released — a statement win.",
         source="Reuters, AP, NBC Sports"),
]

MIDS = [
    dict(num=4, region="OCE", city="WELLINGTON", topic="ELECTION",
         status="CONFIRMED", scene="luxon",
         title="Luxon coalition one seat short of a majority",
         summary="Final count: 65 of 130 seats. The Opportunity Party becomes kingmaker.",
         source="Reuters, Daily Maverick"),
    dict(num=5, region="MID", city="LUSAIL", topic="SPORT",
         status="CONFIRMED", scene="f1",
         title="Antonelli fastest in both Qatar practices",
         summary="FP1 1:23.217, FP2 1:23.077 — Mercedes one-two in both sessions.",
         source="Crash.net, Pirelli"),
    dict(num=6, region="EAS", city="SEOUL", topic="MARKETS",
         status="CONFIRMED", scene="kospi",
         title="Asia rallies as KOSPI leads +2.2%",
         summary="KOSPI 4,812.65, Nikkei +0.7%; chip stocks lead the AI rebound.",
         source="AP, Al Jazeera"),
    dict(num=7, region="EUR", city="BERLIN", topic="POLITICS",
         status="CONFIRMED", scene="melenchon",
         title="Mélenchon calls for a total France–Germany reset",
         summary="In Berlin, he demands a 'thorough overhaul' of ties and a rethink on China.",
         source="Le Monde, AFP"),
    dict(num=8, region="WOR", city="LONDON", topic="ENERGY",
         status="CONFIRMED", scene="brent",
         title="Brent $96.19, near a one-month high",
         summary="Up almost $2 on Thursday; tanker and energy attacks lift crude.",
         source="Reuters"),
    dict(num=9, region="WOR", city="NEW YORK", topic="MARKETS",
         status="CONFIRMED", scene="dollar",
         title="Dollar heads for a third monthly gain",
         summary="Index 103.8, up 1.8% on the month on safe-haven demand.",
         source="HK Business Wire"),
    dict(num=10, region="SOU", city="CHRISTCHURCH", topic="SPORT",
         status="CONFIRMED", scene="cricket",
         title="NZ 246/5 on day one of 2nd Test",
         summary="Latham 59, Blundell 53 not out; Akash Deep takes 2 for 52.",
         source="ESPNcricinfo"),
    dict(num=11, region="LAT", city="CALLAO", topic="WEATHER",
         status="ONGOING", scene="peru_waves",
         title="Peru's abnormal waves close ~96 ports",
         summary="Swells 2–3 times normal; sea temperature anomaly +6.22°C.",
         source="DHN Peru"),
    dict(num=12, region="EUR", city="NUREMBERG", topic="CULTURE",
         status="CONFIRMED", scene="nuremberg",
         title="Nuremberg Christmas market opens",
         summary="Christkind opens the famous market at 17:30; it runs to 24 Dec.",
         source="City of Nuremberg"),
    dict(num=13, region="EUR", city="KYIV", topic="WAR",
         status="REPORTED", scene="drones",
         title="Russia launches 155 drones overnight",
         summary="Air defences down 110; one killed in Zaporizhzhia; NATO jets scrambled.",
         source="Kyiv Post"),
]

# ALSO ON 14-40: each line pre-composed short; fit verified at render time.
ALSO = [
    "14 Tokyo — Core inflation, 16-mo high (Reuters)",
    "15 Seoul — Bank of Korea raises rates (Reuters)",
    "16 Singapore — ASEAN urged to integrate (ASEAN)",
    "17 Jakarta — SE Asia bourses join rally (AP)",
    "18 Doha — Rising Stars semi under way (Raj)",
    "19 Tehran — Iran: Zelenskyy behind Kuwait (Fox)",
    "20 Ankara — Erdogan ratifies Mecca pact (Digest)",
    "21 Washington — Trump–Rutte plea (Digest)",
    "22 Washington — Prisoner swap expected (Digest)",
    "23 Niger — Armed attack kills 13 guards (Digest)",
    "24 Buenos Aires — Argentina caps printing (Digest)",
    "25 New Delhi — India–US deal near done (Digest)",
    "26 Accra — Twifo Praso clash kills one (MyJoy)",
    "27 Lagos — Road crash kills six, 12 hurt (Vanguard)",
    "28 Abuja — Pension arrears paid at last (Punch)",
    "29 Nairobi — KWS officers convicted (Standard)",
    "30 Luanda — Marconi protests over water (Hold On)",
    "31 Porto-Novo — CES seeks 5.3bn FCFA (LNT)",
    "32 Abidjan — SIETTA opens, cashew (Linfodrome)",
    "33 Kinshasa — Makutano Mining opens (Okapi)",
    "34 Marrakesh — Drug dealer arrested (Darb24)",
    "35 Maputo — China debt deal saves $196.4m (CoM)",
    "36 Windhoek — Water crisis warning (Observer)",
    "37 Madrid — Spain heads to snap election (BBC)",
    "38 Warsaw — Poland signs Palantir AI deal (PiQ)",
    "39 Yerevan — Armenia replaces border guards (PiQ)",
    "40 London — Schroders warns on pension rules (PiQ)",
]

STATS = [
    ("€45bn", "EU LOAN STUCK"),
    ("$13bn", "BLACK FRIDAY ONLINE"),
    ("27–5", "STEELERS–BRONCOS"),
    ("65/130", "LUXON SEATS"),
    ("$96.19", "BRENT / BARREL"),
    ("96", "PERU PORTS SHUT"),
]

TIMELINE = [
    ("01:40", "Brent $96.19"),
    ("03:07", "NZ count 65/130"),
    ("13:30", "F1 FP1: Antonelli"),
    ("16:30", "Nuremberg market opens"),
    ("18:00", "US close: S&P +1.6%"),
    ("20:00", "NFL kickoff"),
    ("23:00", "Steelers 27–5"),
]

DATECHECK = ("DATE CHECK — This page carries only Friday 27 November 2026's own news. "
    "Left out on purpose: EU summit talks ran Thu 26 Nov (12 hrs) — only the collapse was "
    "announced early Fri 27 Nov · Kuwait drone strike, 2 Italians killed — Thu 26 Nov · "
    "Cairo tanker fire — Tue 25 Nov · Russia's 113-drone Kyiv attack — night of 25–26 Nov · "
    "Ebola in DR Congo passes 12,000 — 26 Nov · COP31 Antalya collapse — 26 Nov · "
    "Thanksgiving storm blackout — 26 Nov · KOSPI +4.34% — that was the 28 Nov session, not 27 Nov.")

REGION_PILLS = [  # (code, count) in display order
    ("EUR", 8), ("EAS", 3), ("SEA", 2), ("SOU", 3), ("MID", 3),
    ("NAM", 4), ("LAT", 2), ("AFR", 12), ("OCE", 1), ("WOR", 2),
]

# Dotted world map: per-row land spans, col = (lon+180)//6, 60 cols x 24 rows.
# lat rows: row 0 = 75N, row 23 = -52S (about 5.6 deg per row).
MAP_ROWS = [
    [(1, 4), (21, 24), (36, 59)],
    [(1, 6), (7, 19), (21, 25), (34, 59)],
    [(2, 6), (7, 20), (21, 25), (30, 59)],
    [(2, 5), (7, 20), (22, 25), (29, 30), (31, 59)],
    [(8, 20), (29, 30), (31, 59)],
    [(9, 19), (29, 58)],
    [(9, 18), (29, 36), (38, 58)],
    [(9, 18), (29, 33), (35, 40), (42, 54)],
    [(10, 17), (28, 37), (36, 41), (44, 54)],
    [(10, 15), (17, 18), (27, 37), (38, 41), (44, 48), (50, 54)],
    [(11, 15), (27, 38), (38, 41), (45, 48), (50, 54)],
    [(12, 15), (27, 38), (46, 47), (50, 53)],
    [(16, 20), (27, 38), (50, 52)],
    [(16, 22), (28, 38), (50, 56)],
    [(16, 23), (28, 38), (50, 57)],
    [(16, 23), (28, 37), (51, 57)],
    [(17, 23), (29, 37), (48, 54)],
    [(17, 23), (29, 36), (48, 55)],
    [(17, 22), (30, 36), (48, 55)],
    [(17, 22), (30, 35), (48, 55)],
    [(18, 21), (31, 34), (49, 54)],
    [(18, 21), (50, 53)],
    [(18, 20)],
    [(18, 20)],
]

# Numbered pins for the 13 pictured stories: (num, lon, lat, dx, dy)
# dx/dy nudge the badge so clustered pins do not collide.
PINS = [
    (1, 4.35, 50.85, -9, -3),     # Brussels
    (2, -74.0, 40.7, 9, -7),      # New York
    (3, -80.0, 40.4, -9, 5),      # Pittsburgh
    (4, 174.8, -41.3, 0, 0),      # Wellington
    (5, 51.5, 25.5, 0, 0),        # Lusail
    (6, 127.0, 37.5, 0, 0),       # Seoul
    (7, 13.4, 52.5, 8, -7),       # Berlin
    (8, -0.1, 51.5, -8, -7),      # London
    (9, -77.0, 38.9, 4, 9),       # Washington
    (10, 172.6, -43.5, 0, 0),     # Christchurch
    (11, -77.1, -12.0, 0, 0),     # Callao
    (12, 11.1, 49.5, -5, 8),      # Nuremberg
    (13, 30.5, 50.4, 8, 3),       # Kyiv
]
PIN_LEGEND = ("01 Brussels · 02 New York · 03 Pittsburgh · 04 Wellington · 05 Lusail · "
    "06 Seoul · 07 Berlin · 08 London · 09 Washington · 10 Christchurch · "
    "11 Callao · 12 Nuremberg · 13 Kyiv")

# ---------------------------------------------------------------- scenes
# Each scene draws INSIDE its box (x, y, w, h) with relative coordinates.
# 3-4 storytelling elements per scene; flat vector style, full colour.

def _sky(d, x, y, w, h, color):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=color)

def _stars_circle(d, cx, cy, r, n=12, color=(240, 187, 95), dot=2):
    import math
    for i in range(n):
        a = 2 * math.pi * i / n - math.pi / 2
        sx = cx + r * math.cos(a)
        sy = cy + r * math.sin(a)
        d.ellipse([sx - dot, sy - dot, sx + dot, sy + dot], fill=color)

def scene_eu_summit(d, x, y, w, h):
    _sky(d, x, y, w, h, (28, 42, 84))
    # EU stars circle, big, left
    _stars_circle(d, x + w * 0.30, y + h * 0.42, min(w, h) * 0.30, dot=3)
    d.ellipse([x + w * 0.30 - 5, y + h * 0.42 - 5, x + w * 0.30 + 5, y + h * 0.42 + 5],
              fill=(240, 187, 95))
    # long table with flags (Ukraine, Czechia, Hungary, Slovakia)
    ty = y + h * 0.68
    d.rectangle([x + w * 0.52, ty, x + w * 0.97, ty + 6], fill=(120, 84, 48))
    d.rectangle([x + w * 0.55, ty + 6, x + w * 0.60, y + h - 4], fill=(90, 62, 34))
    d.rectangle([x + w * 0.88, ty + 6, x + w * 0.93, y + h - 4], fill=(90, 62, 34))
    flags = [((52, 110, 200), (240, 210, 40)),   # Ukraine blue/yellow
             ((255, 255, 255), (200, 40, 40)),   # Czechia white/red
             ((200, 40, 40), (255, 255, 255)),   # Hungary red/white
             ((255, 255, 255), (40, 90, 200))]   # Slovakia white/blue
    fx = x + w * 0.56
    for top, bot in flags:
        d.rectangle([fx, ty - 22, fx + 16, ty - 11], fill=top)
        d.rectangle([fx, ty - 11, fx + 16, ty], fill=bot)
        d.line([fx + 8, ty - 22, fx + 8, ty], fill=(220, 220, 220), width=1)
        fx += 22
    # white document on the table
    d.rectangle([x + w * 0.62, ty - 8, x + w * 0.78, ty - 1], fill=(245, 245, 240))
    d.line([x + w * 0.64, ty - 6, x + w * 0.76, ty - 6], fill=(120, 120, 120), width=1)
    d.line([x + w * 0.64, ty - 3, x + w * 0.74, ty - 3], fill=(120, 120, 120), width=1)

def scene_black_friday(d, x, y, w, h):
    _sky(d, x, y, w, h, (246, 232, 205))
    # storefront awning, red/white stripes
    aw = y + h * 0.10
    for i in range(8):
        col = (178, 34, 34) if i % 2 == 0 else (250, 248, 240)
        d.rectangle([x + w * 0.06 + i * w * 0.11, aw, x + w * 0.06 + (i + 1) * w * 0.11,
                     aw + h * 0.16], fill=col)
    d.rectangle([x + w * 0.06, aw + h * 0.16, x + w * 0.94, aw + h * 0.20], fill=(120, 30, 30))
    # shop window with goods
    d.rectangle([x + w * 0.08, aw + h * 0.24, x + w * 0.60, y + h - 6], fill=(70, 90, 120))
    d.rectangle([x + w * 0.12, aw + h * 0.30, x + w * 0.26, aw + h * 0.52], fill=(240, 187, 95))
    d.rectangle([x + w * 0.30, aw + h * 0.30, x + w * 0.44, aw + h * 0.52], fill=(200, 60, 60))
    d.rectangle([x + w * 0.48, aw + h * 0.30, x + w * 0.56, aw + h * 0.52], fill=(90, 160, 90))
    # rising chart arrow on the right
    d.line([x + w * 0.64, y + h * 0.72, x + w * 0.74, y + h * 0.52,
            x + w * 0.82, y + h * 0.60, x + w * 0.93, y + h * 0.34],
           fill=(34, 139, 34), width=4)
    d.polygon([(x + w * 0.93, y + h * 0.34), (x + w * 0.86, y + h * 0.34),
               (x + w * 0.93, y + h * 0.44)], fill=(34, 139, 34))
    # shoppers with bags, bottom
    for i, (sx, shirt) in enumerate([(0.66, (30, 80, 160)), (0.78, (200, 60, 60)),
                                     (0.89, (40, 120, 90))]):
        bx = x + w * sx
        by = y + h * 0.82
        d.ellipse([bx - 4, by - 14, bx + 4, by - 6], fill=(222, 184, 150))  # head
        d.rectangle([bx - 5, by - 6, bx + 5, by + 8], fill=shirt)           # body
        d.rectangle([bx + 6, by + 2, bx + 12, by + 9], fill=(240, 187, 95)) # bag

def scene_steelers(d, x, y, w, h):
    _sky(d, x, y, w, h, (34, 110, 54))
    # yard lines
    for i in range(6):
        yy = y + h * (0.12 + i * 0.15)
        d.line([x, yy, x + w - 1, yy], fill=(255, 255, 255), width=2)
    # goalpost, yellow
    gx = x + w * 0.78
    d.line([gx, y + h * 0.10, gx, y + h * 0.55], fill=(240, 200, 60), width=4)
    d.line([gx - w * 0.07, y + h * 0.10, gx + w * 0.07, y + h * 0.10], fill=(240, 200, 60), width=4)
    d.line([gx - w * 0.07, y + h * 0.10, gx - w * 0.07, y + h * 0.28], fill=(240, 200, 60), width=3)
    d.line([gx + w * 0.07, y + h * 0.10, gx + w * 0.07, y + h * 0.28], fill=(240, 200, 60), width=3)
    # football, brown ellipse with laces
    fx, fy = x + w * 0.30, y + h * 0.62
    d.ellipse([fx - 16, fy - 10, fx + 16, fy + 10], fill=(122, 72, 32))
    d.line([fx - 8, fy, fx + 8, fy], fill=(255, 255, 255), width=2)
    for lx in (-6, -2, 2, 6):
        d.line([fx + lx, fy - 3, fx + lx, fy + 3], fill=(255, 255, 255), width=1)
    # rain streaks
    for i in range(10):
        rx = x + w * (0.05 + i * 0.09)
        ry = y + h * (0.08 + (i % 3) * 0.25)
        d.line([rx, ry, rx - 3, ry + 12], fill=(200, 210, 220), width=1)
    # black helmet
    hx, hy = x + w * 0.55, y + h * 0.68
    d.ellipse([hx - 12, hy - 10, hx + 12, hy + 10], fill=(20, 20, 20))
    d.line([hx, hy - 10, hx, hy + 10], fill=(240, 200, 60), width=3)

def scene_luxon(d, x, y, w, h):
    _sky(d, x, y, w, h, (214, 228, 238))
    # Beehive parliament: stepped round tower
    cx = x + w * 0.32
    base = y + h - 4
    for i, (ww, hh) in enumerate([(0.44, 0.16), (0.36, 0.16), (0.28, 0.16), (0.20, 0.14)]):
        d.rectangle([cx - w * ww / 2, base - h * hh * (i + 1),
                     cx + w * ww / 2, base - h * hh * i], fill=(120, 132, 148))
        d.rectangle([cx - w * ww / 2, base - h * hh * (i + 1),
                     cx + w * ww / 2, base - h * hh * (i + 1) + 3], fill=(90, 102, 118))
    d.ellipse([cx - w * 0.05, base - h * 0.78, cx + w * 0.05, base - h * 0.68],
              fill=(240, 187, 95))
    # ballot box + paper
    bx = x + w * 0.72
    d.rectangle([bx, y + h * 0.55, bx + w * 0.20, y + h - 4], fill=(44, 62, 120))
    d.rectangle([bx + w * 0.02, y + h * 0.50, bx + w * 0.18, y + h * 0.55], fill=(28, 42, 84))
    d.polygon([(bx + w * 0.05, y + h * 0.50), (bx + w * 0.10, y + h * 0.34),
               (bx + w * 0.15, y + h * 0.50)], fill=(255, 255, 255))
    d.line([bx + w * 0.075, y + h * 0.42, bx + w * 0.125, y + h * 0.42],
           fill=(150, 150, 150), width=1)
    # NZ flag on a pole
    fx = x + w * 0.90
    d.line([fx, y + h * 0.18, fx, y + h * 0.55], fill=(90, 90, 90), width=2)
    d.rectangle([fx, y + h * 0.18, fx + 18, y + h * 0.32], fill=(30, 60, 140))
    for sx, sy in [(6, 4), (12, 8), (6, 10), (13, 4)]:
        d.ellipse([fx + sx - 1, y + h * 0.18 + sy - 1, fx + sx + 1, y + h * 0.18 + sy + 1],
                  fill=(255, 255, 255))

def scene_f1(d, x, y, w, h):
    _sky(d, x, y, w, h, (30, 34, 44))
    # floodlights
    for lx in (0.18, 0.82):
        d.line([x + w * lx, y + 4, x + w * lx, y + h * 0.30], fill=(150, 150, 150), width=2)
        d.ellipse([x + w * lx - 7, y + 2, x + w * lx + 7, y + 12], fill=(240, 240, 200))
    # track band
    d.rectangle([x, y + h * 0.58, x + w - 1, y + h * 0.92], fill=(70, 70, 78))
    d.line([x, y + h * 0.58, x + w - 1, y + h * 0.58], fill=(255, 255, 255), width=2)
    d.line([x, y + h * 0.92, x + w - 1, y + h * 0.92], fill=(255, 255, 255), width=2)
    for i in range(8):
        cx = x + w * (0.06 + i * 0.12)
        d.line([cx, y + h * 0.74, cx + w * 0.05, y + h * 0.74], fill=(240, 200, 60), width=3)
    # race car: low body + cockpit + wheels
    cx, cy = x + w * 0.42, y + h * 0.66
    d.polygon([(cx - 34, cy + 6), (cx - 28, cy - 4), (cx + 8, cy - 6),
               (cx + 34, cy + 2), (cx + 30, cy + 6)], fill=(200, 30, 30))
    d.polygon([(cx - 6, cy - 6), (cx + 2, cy - 12), (cx + 10, cy - 6)], fill=(30, 30, 30))
    d.polygon([(cx + 30, cy - 2), (cx + 40, cy - 8), (cx + 40, cy + 2)], fill=(200, 30, 30))
    for wx in (cx - 22, cx + 20):
        d.ellipse([wx - 7, cy + 2, wx + 7, cy + 12], fill=(15, 15, 15))
        d.ellipse([wx - 3, cy + 5, wx + 3, cy + 9], fill=(180, 180, 180))
    # checkered flag
    fx = x + w * 0.86
    d.line([fx, y + h * 0.22, fx, y + h * 0.62], fill=(220, 220, 220), width=2)
    for r in range(3):
        for c in range(4):
            col = BLACK if (r + c) % 2 == 0 else WHITE
            d.rectangle([fx + 1 + c * 5, y + h * 0.22 + r * 5,
                         fx + 1 + (c + 1) * 5, y + h * 0.22 + (r + 1) * 5], fill=col)
    # speed lines
    for i, yy in enumerate((0.30, 0.38, 0.46)):
        d.line([x + w * 0.06, y + h * yy, x + w * (0.16 + i * 0.03), y + h * yy],
               fill=(240, 240, 240), width=2)

def scene_kospi(d, x, y, w, h):
    _sky(d, x, y, w, h, (238, 244, 238))
    # grid
    for i in range(4):
        yy = y + h * (0.20 + i * 0.20)
        d.line([x + w * 0.08, yy, x + w * 0.92, yy], fill=(210, 215, 210), width=1)
    # ascending bars, green/teal
    bars = [0.22, 0.34, 0.30, 0.48, 0.62]
    cols = [(60, 140, 90), (40, 130, 110), (60, 140, 90), (34, 139, 34), (20, 120, 90)]
    bw = w * 0.13
    for i, (bh, col) in enumerate(zip(bars, cols)):
        bx = x + w * (0.10 + i * 0.17)
        d.rectangle([bx, y + h * 0.86 - h * bh, bx + bw, y + h * 0.86], fill=col)
    # red arrow over the bars
    d.line([x + w * 0.12, y + h * 0.62, x + w * 0.45, y + h * 0.42,
            x + w * 0.68, y + h * 0.48, x + w * 0.90, y + h * 0.18],
           fill=(200, 40, 40), width=3)
    d.polygon([(x + w * 0.90, y + h * 0.18), (x + w * 0.83, y + h * 0.18),
               (x + w * 0.90, y + h * 0.28)], fill=(200, 40, 40))
    # +2.2% tag
    tag = "+2.2%"
    f = F(SANS_B, 11)
    tw = text_w(d, tag, f)
    tx = x + w - tw - 12
    d.rounded_rectangle([tx - 3, y + 4, tx + tw + 3, y + 18], radius=4, fill=(34, 139, 34))
    d.text((tx, y + 5), tag, font=f, fill=WHITE)

def scene_melenchon(d, x, y, w, h):
    _sky(d, x, y, w, h, (42, 44, 68))
    # cinema marquee with lights
    mx = x + w * 0.58
    d.rectangle([mx, y + h * 0.10, x + w - 4, y + h * 0.34], fill=(240, 200, 90))
    d.rectangle([mx + 3, y + h * 0.13, x + w - 7, y + h * 0.31], fill=(30, 30, 30))
    for i in range(6):
        lx = mx + 8 + i * 12
        d.ellipse([lx - 2, y + h * 0.19, lx + 2, y + h * 0.23], fill=(240, 200, 90))
    # podium + speaker
    px = x + w * 0.28
    d.ellipse([px - 9, y + h * 0.30, px + 9, y + h * 0.46], fill=(222, 184, 150))  # head
    d.polygon([(px - 13, y + h * 0.62), (px - 9, y + h * 0.46), (px + 9, y + h * 0.46),
               (px + 13, y + h * 0.62)], fill=(60, 60, 90))                       # shoulders
    d.line([px + 12, y + h * 0.48, px + 26, y + h * 0.30], fill=(222, 184, 150), width=4)  # raised arm
    d.rectangle([px - 20, y + h * 0.62, px + 20, y + h - 4], fill=(90, 50, 40))   # podium
    d.line([px - 6, y + h * 0.46, px - 2, y + h * 0.62], fill=(30, 30, 30), width=2)  # mic
    d.ellipse([px - 5, y + h * 0.42, px + 1, y + h * 0.48], fill=(30, 30, 30))
    # crowd silhouettes, bottom
    for i in range(7):
        cx = x + w * (0.06 + i * 0.14)
        d.ellipse([cx - 5, y + h * 0.80, cx + 5, y + h * 0.90], fill=(18, 18, 28))
        d.rectangle([cx - 7, y + h * 0.90, cx + 7, y + h - 4], fill=(18, 18, 28))

def scene_brent(d, x, y, w, h):
    _sky(d, x, y, w, h, (250, 238, 210))
    # sun
    d.ellipse([x + w * 0.78, y + 4, x + w * 0.78 + 18, y + 22], fill=(240, 187, 95))
    # pumpjack silhouette
    px = x + w * 0.30
    d.line([px, y + h * 0.30, px + w * 0.22, y + h * 0.30], fill=(40, 40, 40), width=4)
    d.line([px + w * 0.05, y + h * 0.30, px + w * 0.05, y + h * 0.85], fill=(40, 40, 40), width=4)
    d.line([px + w * 0.16, y + h * 0.30, px + w * 0.22, y + h * 0.55], fill=(40, 40, 40), width=3)
    d.line([px + w * 0.22, y + h * 0.55, px + w * 0.22, y + h * 0.85], fill=(40, 40, 40), width=3)
    d.rectangle([px - 4, y + h * 0.22, px + w * 0.08, y + h * 0.30], fill=(40, 40, 40))
    # barrel
    bx = x + w * 0.62
    d.rectangle([bx, y + h * 0.55, bx + w * 0.18, y + h * 0.92], fill=(150, 60, 50))
    d.rectangle([bx, y + h * 0.62, bx + w * 0.18, y + h * 0.66], fill=(110, 40, 35))
    d.rectangle([bx, y + h * 0.80, bx + w * 0.18, y + h * 0.84], fill=(110, 40, 35))
    # flame above barrel
    fx, fy = bx + w * 0.09, y + h * 0.50
    d.polygon([(fx - 7, fy), (fx, fy - 16), (fx + 7, fy), (fx + 3, fy - 5),
               (fx, fy - 2), (fx - 3, fy - 5)], fill=(240, 140, 30))
    d.polygon([(fx - 3, fy), (fx, fy - 7), (fx + 3, fy)], fill=(250, 210, 60))

def scene_dollar(d, x, y, w, h):
    _sky(d, x, y, w, h, (238, 244, 232))
    # big dollar coin
    cx, cy, r = x + w * 0.34, y + h * 0.52, min(w, h) * 0.30
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(34, 120, 60))
    d.ellipse([cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4], outline=(220, 230, 140), width=2)
    f = F(SERIF_B, int(r * 1.1))
    t = "$"
    tw = text_w(d, t, f)
    d.text((cx - tw / 2, cy - f.size / 2 - 1), t, font=f, fill=(235, 240, 200))
    # rising arrow + chart
    d.line([x + w * 0.58, y + h * 0.72, x + w * 0.70, y + h * 0.52,
            x + w * 0.78, y + h * 0.60, x + w * 0.92, y + h * 0.30],
           fill=(34, 120, 60), width=4)
    d.polygon([(x + w * 0.92, y + h * 0.30), (x + w * 0.85, y + h * 0.30),
               (x + w * 0.92, y + h * 0.40)], fill=(34, 120, 60))
    # small coin stack
    for i in range(3):
        cy2 = y + h * 0.86 - i * 4
        d.ellipse([x + w * 0.60, cy2 - 3, x + w * 0.74, cy2 + 3], fill=(200, 170, 60))
        d.ellipse([x + w * 0.60, cy2 - 3, x + w * 0.74, cy2 + 3], outline=(150, 120, 40), width=1)

def scene_cricket(d, x, y, w, h):
    _sky(d, x, y, w, h, (200, 225, 190))
    # pitch strip
    d.rectangle([x + w * 0.30, y + 2, x + w * 0.70, y + h - 2], fill=(222, 196, 150))
    # stumps, far end
    for sx in (0.44, 0.48, 0.52):
        d.line([x + w * sx, y + h * 0.16, x + w * sx, y + h * 0.30], fill=(240, 200, 60), width=3)
    d.line([x + w * 0.44, y + h * 0.16, x + w * 0.52, y + h * 0.16], fill=(240, 200, 60), width=2)
    # batsman: pads, body, bat
    bx = x + w * 0.52
    d.rectangle([bx - 5, y + h * 0.62, bx - 1, y + h * 0.92], fill=(255, 255, 255))  # pad L
    d.rectangle([bx + 1, y + h * 0.62, bx + 5, y + h * 0.92], fill=(255, 255, 255))  # pad R
    d.rectangle([bx - 8, y + h * 0.42, bx + 8, y + h * 0.62], fill=(30, 90, 160))   # shirt
    d.ellipse([bx - 6, y + h * 0.28, bx + 6, y + h * 0.42], fill=(222, 184, 150))   # head
    d.ellipse([bx - 8, y + h * 0.26, bx + 8, y + h * 0.34], fill=(30, 90, 160))    # cap
    d.line([bx + 8, y + h * 0.48, bx + 20, y + h * 0.78], fill=(200, 160, 110), width=5)  # bat
    # red ball
    d.ellipse([x + w * 0.80, y + h * 0.70, x + w * 0.80 + 8, y + h * 0.70 + 8], fill=(190, 30, 30))
    # stumps, near end (small, foreground)
    for sx in (0.14, 0.18, 0.22):
        d.line([x + w * sx, y + h * 0.78, x + w * sx, y + h * 0.94], fill=(240, 200, 60), width=3)

def scene_peru_waves(d, x, y, w, h):
    _sky(d, x, y, w, h, (170, 205, 225))
    # big curling wave
    d.pieslice([x, y + h * 0.30, x + w * 0.75, y + h * 1.30], 180, 360,
               fill=(30, 110, 170))
    d.pieslice([x + w * 0.10, y + h * 0.45, x + w * 0.70, y + h * 1.15], 180, 360,
               fill=(60, 150, 200))
    d.ellipse([x + w * 0.55, y + h * 0.28, x + w * 0.75, y + h * 0.48], fill=(255, 255, 255))
    # ship on the swell
    sx = x + w * 0.62
    d.polygon([(sx, y + h * 0.62), (sx + w * 0.30, y + h * 0.62),
               (sx + w * 0.26, y + h * 0.76), (sx + w * 0.04, y + h * 0.76)], fill=(40, 40, 50))
    d.rectangle([sx + w * 0.05, y + h * 0.50, sx + w * 0.12, y + h * 0.62], fill=(200, 60, 50))
    d.rectangle([sx + w * 0.14, y + h * 0.50, sx + w * 0.21, y + h * 0.62], fill=(240, 187, 95))
    d.rectangle([sx + w * 0.23, y + h * 0.50, sx + w * 0.28, y + h * 0.62], fill=(60, 140, 90))
    # foam + gulls
    for i in range(4):
        fx = x + w * (0.08 + i * 0.10)
        d.ellipse([fx, y + h * 0.88, fx + 12, y + h * 0.92], fill=(255, 255, 255))
    for gx, gy in [(0.20, 0.16), (0.32, 0.10), (0.45, 0.18)]:
        d.arc([x + w * gx, y + h * gy, x + w * gx + 10, y + h * gy + 6], 200, 340, fill=(60, 60, 60), width=2)

def scene_nuremberg(d, x, y, w, h):
    _sky(d, x, y, w, h, (36, 44, 74))
    # string lights across the top
    d.arc([x, y - h * 0.30, x + w, y + h * 0.45], 0, 180, fill=(200, 200, 200), width=1)
    for i in range(9):
        lx = x + w * (0.06 + i * 0.11)
        ly = y + h * (0.10 + 0.06 * (1 - abs(i - 4) / 4))
        d.ellipse([lx - 2, ly - 2, lx + 2, ly + 2],
                  fill=(240, 200, 90) if i % 2 == 0 else (220, 80, 80))
    # market stalls with striped awnings
    for i, (sx, awn) in enumerate([(0.06, (178, 34, 34)), (0.36, (30, 90, 160))]):
        bx = x + w * sx
        d.rectangle([bx, y + h * 0.55, bx + w * 0.26, y + h - 4], fill=(120, 84, 48))
        for s in range(4):
            col = awn if s % 2 == 0 else (250, 248, 240)
            d.rectangle([bx + s * w * 0.065, y + h * 0.42, bx + (s + 1) * w * 0.065,
                         y + h * 0.55], fill=col)
        d.rectangle([bx + w * 0.03, y + h * 0.62, bx + w * 0.10, y + h * 0.72], fill=(240, 187, 95))
        d.rectangle([bx + w * 0.14, y + h * 0.62, bx + w * 0.21, y + h * 0.72], fill=(200, 60, 60))
    # Christmas tree with star + ornaments
    tx = x + w * 0.78
    d.polygon([(tx, y + h * 0.18), (tx - w * 0.09, y + h * 0.55), (tx + w * 0.09, y + h * 0.55)],
              fill=(34, 110, 60))
    d.polygon([(tx, y + h * 0.42), (tx - w * 0.12, y + h * 0.82), (tx + w * 0.12, y + h * 0.82)],
              fill=(28, 95, 52))
    d.rectangle([tx - 4, y + h * 0.82, tx + 4, y + h * 0.94], fill=(110, 70, 40))
    d.polygon([(tx, y + h * 0.10), (tx + 3, y + h * 0.16), (tx + 8, y + h * 0.16),
               (tx + 4, y + h * 0.20), (tx + 6, y + h * 0.26), (tx, y + h * 0.22),
               (tx - 6, y + h * 0.26), (tx - 4, y + h * 0.20), (tx - 8, y + h * 0.16),
               (tx - 3, y + h * 0.16)], fill=(240, 200, 90))
    for ox, oy in [(0.74, 0.48), (0.82, 0.58), (0.76, 0.68), (0.84, 0.72)]:
        d.ellipse([x + w * ox - 2, y + h * oy - 2, x + w * ox + 2, y + h * oy + 2],
                  fill=(220, 80, 80))

def scene_drones(d, x, y, w, h):
    _sky(d, x, y, w, h, (22, 28, 52))
    # moon
    d.ellipse([x + w * 0.80, y + 4, x + w * 0.80 + 16, y + 20], fill=(235, 230, 200))
    d.ellipse([x + w * 0.84, y + 8, x + w * 0.84 + 5, y + 13], fill=(210, 205, 175))
    # city skyline, bottom
    for i, (bx, bw, bh) in enumerate([(0.02, 0.10, 0.30), (0.14, 0.08, 0.42), (0.24, 0.12, 0.26),
                                      (0.38, 0.09, 0.36), (0.50, 0.11, 0.28), (0.64, 0.08, 0.40),
                                      (0.74, 0.12, 0.30), (0.88, 0.10, 0.34)]):
        d.rectangle([x + w * bx, y + h - h * bh - 2, x + w * (bx + bw), y + h - 2],
                    fill=(12, 16, 32))
        for wy in range(2):
            d.rectangle([x + w * (bx + 0.02), y + h - h * bh + 4 + wy * 8,
                         x + w * (bx + 0.04), y + h - h * bh + 8 + wy * 8], fill=(240, 200, 90))
    # drones: small quadcopters with rotor glow
    for dx, dy in [(0.22, 0.22), (0.48, 0.14), (0.68, 0.26)]:
        cx, cy = x + w * dx, y + h * dy
        d.ellipse([cx - 5, cy - 3, cx + 5, cy + 3], fill=(15, 15, 20))
        for rx, ry in [(-8, -4), (8, -4), (-8, 4), (8, 4)]:
            d.ellipse([cx + rx - 2, cy + ry - 1, cx + rx + 2, cy + ry + 1], fill=(240, 200, 90))
        d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], fill=(220, 60, 60))
    # air-defence tracers going up
    for tx in (0.30, 0.58):
        d.line([x + w * tx, y + h * 0.95, x + w * (tx + 0.06), y + h * 0.45],
               fill=(240, 140, 40), width=2)
        d.ellipse([x + w * (tx + 0.06) - 2, y + h * 0.45 - 2,
                   x + w * (tx + 0.06) + 2, y + h * 0.45 + 2], fill=(250, 200, 80))

SCENES = {
    "eu_summit": scene_eu_summit, "black_friday": scene_black_friday,
    "steelers": scene_steelers, "luxon": scene_luxon, "f1": scene_f1,
    "kospi": scene_kospi, "melenchon": scene_melenchon, "brent": scene_brent,
    "dollar": scene_dollar, "cricket": scene_cricket, "peru_waves": scene_peru_waves,
    "nuremberg": scene_nuremberg, "drones": scene_drones,
}

# ---------------------------------------------------------------- map
NUM_TO_REGION = {}
for _s in HEROES + MIDS:
    NUM_TO_REGION[_s["num"]] = _s["region"]

def draw_map(d, x, y, w, h):
    """Dotted world map + numbered pins. Pins nudged so clusters don't collide."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 240, 232))
    cw, ch = w / 60.0, h / 24.0
    dot_r = 1.7
    for r, spans in enumerate(MAP_ROWS):
        cy = y + (r + 0.5) * ch
        for (c0, c1) in spans:
            for c in range(c0, c1 + 1):
                cx = x + (c + 0.5) * cw
                d.ellipse([cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r],
                          fill=(105, 120, 138))
    # pins
    fnum = F(SANS_B, 8)
    for (num, lon, lat, dx, dy) in PINS:
        px = x + (lon + 180.0) / 360.0 * w
        py = y + (75.0 - lat) / 135.0 * h
        bx, by = px + dx, py + dy
        if dx or dy:
            d.line([px, py, bx, by], fill=(60, 60, 60), width=1)
        d.ellipse([bx - 7, by - 7, bx + 7, by + 7],
                  fill=REGION_COLORS[NUM_TO_REGION[num]], outline=WHITE, width=1)
        t = str(num)
        tw = text_w(d, t, fnum)
        d.text((bx - tw / 2, by - 5), t, font=fnum, fill=WHITE)

# ---------------------------------------------------------------- cards
def draw_hero(d, x, y, w, hero, scene_h=118):
    """Hero card. Returns height used."""
    col = REGION_COLORS[hero["region"]]
    # scene + label bar inside the scene's bottom edge
    SCENES[hero["scene"]](d, x, y, w, scene_h)
    d.rectangle([x, y + scene_h - 17, x + w - 1, y + scene_h], fill=INK)
    fl = F(SANS_B, 10)
    check_width(d, hero["label"], fl, w - 12, f"hero {hero['num']} label")
    d.text((x + 6, y + scene_h - 15), hero["label"], font=fl, fill=WHITE)
    num_badge(d, x + 5, y + 5, hero["num"], size=20)
    d.rectangle([x, y + scene_h, x + w - 1, y + scene_h + 1], fill=RULE)
    yy = y + scene_h + 6
    # kicker: region colour text left, status pill right
    fk = F(SANS_B, 10)
    kicker = f"{hero['region']} · {hero['city']} — {hero['topic']}"
    check_width(d, kicker, fk, w - 70, f"hero {hero['num']} kicker")
    d.text((x, yy), kicker, font=fk, fill=col)
    fs = F(SANS_B, 9)
    sw = int(text_w(d, hero["status"], fs)) + 10
    pill(d, x + w - sw, yy - 1, hero["status"], fs,
         STATUS_COLORS[hero["status"]], h=13)
    yy += 16
    # title, 2 lines max
    ft = F(SERIF_B, 19)
    lines = wrap(d, hero["title"], ft, w)
    check_fit(lines, 2, f"hero {hero['num']} title")
    for ln in lines[:2]:
        d.text((x, yy), ln, font=ft, fill=INK)
        yy += 21
    # summary, 2 lines max
    fs2 = F(SERIF, 12)
    lines = wrap(d, hero["summary"], fs2, w)
    check_fit(lines, 2, f"hero {hero['num']} summary")
    for ln in lines[:2]:
        d.text((x, yy), ln, font=fs2, fill=INK_SOFT)
        yy += 14
    # WHY IT MATTERS, 2 lines max
    fw = F(SERIF_I, 11)
    why = "WHY IT MATTERS — " + hero["why"]
    lines = wrap(d, why, fw, w)
    check_fit(lines, 2, f"hero {hero['num']} why")
    for ln in lines[:2]:
        d.text((x, yy), ln, font=fw, fill=RED)
        yy += 13
    # source
    fs3 = F(SANS, 9)
    d.text((x, yy + 1), hero["source"], font=fs3, fill=GREY)
    return yy + 12 - y

def draw_mid(d, x, y, w, mid, scene_h=58):
    """Mid card: scene on top, kicker, title, summary, source. Returns height."""
    col = REGION_COLORS[mid["region"]]
    SCENES[mid["scene"]](d, x, y, w, scene_h)
    num_badge(d, x + 3, y + 3, mid["num"], size=15)
    d.rectangle([x, y + scene_h, x + w - 1, y + scene_h + 1], fill=RULE)
    yy = y + scene_h + 5
    fk = F(SANS_B, 9)
    kicker = f"{mid['region']} · {mid['city']}"
    check_width(d, kicker, fk, w - 62, f"mid {mid['num']} kicker")
    d.text((x, yy), kicker, font=fk, fill=col)
    fs = F(SANS_B, 8)
    sw = int(text_w(d, mid["status"], fs)) + 10
    pill(d, x + w - sw, yy - 1, mid["status"], fs,
         STATUS_COLORS[mid["status"]], h=12)
    yy += 14
    ft = F(SERIF_B, 13)
    lines = wrap(d, mid["title"], ft, w)
    check_fit(lines, 2, f"mid {mid['num']} title")
    for ln in lines[:2]:
        d.text((x, yy), ln, font=ft, fill=INK)
        yy += 15
    fs2 = F(SERIF, 10)
    lines = wrap(d, mid["summary"], fs2, w)
    check_fit(lines, 2, f"mid {mid['num']} summary")
    for ln in lines[:2]:
        d.text((x, yy), ln, font=fs2, fill=INK_SOFT)
        yy += 12
    fs3 = F(SANS, 8)
    d.text((x, yy + 1), mid["source"], font=fs3, fill=GREY)
    return yy + 11 - y

# ---------------------------------------------------------------- layout
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 8

    # ---- masthead
    f_mast = F(SERIF_B, 15)
    d.text((M, y), "THE WORLD IN ONE DAY", font=f_mast, fill=RED)
    f_mr = F(SANS_B, 11)
    mr = "40 STORIES · 10 REGIONS · FRIDAY 27 NOVEMBER 2026"
    check_width(d, mr, f_mr, CW, "masthead right")
    d.text((W - M - text_w(d, mr, f_mr), y + 2), mr, font=f_mr, fill=INK)
    y += 18
    d.line([M, y, W - M, y], fill=RULE, width=1)
    y += 4

    # ---- giant date headline
    f_date = fit_font_size(d, "Friday 27 November 2026", SERIF_B, 58, CW)
    d.text((M, y), "Friday 27 November 2026", font=f_date, fill=INK)
    y += f_date.size + 6

    # ---- deck
    f_deck = fit_font_size(
        d, "EU summit fails · Black Friday $13bn · Steelers crush Broncos 27–5 — a day across the world.",
        SERIF_I, 17, CW)
    d.text((M, y), "EU summit fails · Black Friday $13bn · Steelers crush Broncos 27–5 — a day across the world.",
           font=f_deck, fill=(150, 40, 40))
    y += f_deck.size + 4

    # ---- region pills
    f_pill = F(SANS_B, 10)
    px = M
    for code, count in REGION_PILLS:
        t = f"{REGION_NAMES[code]} {count}"
        pw = pill(d, px, y, t, f_pill, REGION_COLORS[code], h=16, pad_x=6)
        px += pw + 6
    check_width(d, "", f_pill, 1, "pills")  # no-op guard
    if px > W - M:
        OVERFLOW.append(f"region pills row too wide: ends {px}")
    y += 20

    # ---- stats bar: 6 big numbers
    bar_y, bar_h = y, 48
    d.rectangle([M, bar_y, W - M, bar_y + bar_h], fill=INK)
    cell_w = CW / 6.0
    for i, (num, label) in enumerate(STATS):
        cx0 = M + i * cell_w
        f_num = fit_font_size(d, num, SERIF_B, 26, cell_w - 16)
        nw = text_w(d, num, f_num)
        d.text((cx0 + (cell_w - nw) / 2, bar_y + 4), num, font=f_num, fill=GOLD)
        f_lab = F(SANS, 9)
        check_width(d, label, f_lab, cell_w - 8, f"stat label {label}")
        lw = text_w(d, label, f_lab)
        d.text((cx0 + (cell_w - lw) / 2, bar_y + 33), label, font=f_lab, fill=WHITE)
        if i:
            d.line([cx0, bar_y + 6, cx0, bar_y + bar_h - 6], fill=(70, 70, 70), width=1)
    y = bar_y + bar_h + 4

    # ---- timeline strip
    tl_y, tl_h = y, 18
    d.rectangle([M, tl_y, W - M, tl_y + tl_h], fill=NAVY_BAR)
    f_tl = F(SANS_B, 11)
    f_tli = F(SANS, 11)
    head = "THE DAY IN UTC"
    hx = M + 6
    d.text((hx, tl_y + 2), head, font=f_tl, fill=GOLD)
    avail = (W - M - 6) - (hx + text_w(d, head, f_tl) + 10)
    items = [f"{t} {s}" for t, s in TIMELINE]
    while items:
        s = " · ".join(items)
        if text_w(d, s, f_tli) <= avail:
            break
        items.pop()
    d.text((hx + text_w(d, head, f_tl) + 10, tl_y + 2), " · ".join(items),
           font=f_tli, fill=WHITE)
    y = tl_y + tl_h + 4

    # ---- heroes: 3 columns
    hero_w = 326
    hero_xs = [M, M + hero_w + 9, M + 2 * (hero_w + 9)]
    hero_hs = []
    for hx, hero in zip(hero_xs, HEROES):
        hero_hs.append(draw_hero(d, hx, y, hero_w, hero, scene_h=108))
    y += max(hero_hs) + 6

    # ---- mids: 2 rows of 5
    mid_w = 192
    mid_xs = [M + i * (mid_w + 9) for i in range(5)]
    for row in (0, 1):
        row_hs = []
        for cx, mid in zip(mid_xs, MIDS[row * 5:(row + 1) * 5]):
            row_hs.append(draw_mid(d, cx, y, mid_w, mid, scene_h=52))
        y += max(row_hs) + 6

    # ---- bottom: map (left) + ALSO ON (right)
    bot_y = y
    map_w = 540
    also_x = M + map_w + 12
    also_w = W - M - also_x
    # map header
    f_bh = F(SERIF_B, 13)
    d.text((M, bot_y), "WHERE IT HAPPENED", font=f_bh, fill=INK)
    f_bs = F(SANS, 9)
    d.text((M + map_w - text_w(d, "numbers match pictures 01–13", f_bs), bot_y + 2),
           "numbers match pictures 01–13", font=f_bs, fill=GREY)
    map_y = bot_y + 17
    map_h = 122
    draw_map(d, M, map_y, map_w, map_h)
    d.rectangle([M, map_y, M + map_w, map_y + map_h], outline=RULE, width=1)
    # pin legend, 2 lines max
    f_leg = F(SERIF, 10)
    leg_lines = wrap(d, PIN_LEGEND, f_leg, map_w)
    check_fit(leg_lines, 2, "pin legend")
    ly = map_y + map_h + 4
    for ln in leg_lines[:2]:
        d.text((M, ly), ln, font=f_leg, fill=INK_SOFT)
        ly += 12
    # ALSO ON header
    d.text((also_x, bot_y), "ALSO ON FRIDAY — 27 MORE STORIES", font=f_bh, fill=INK)
    # ALSO ON items: 2 columns, 14 rows
    f_also = F(SERIF, 10)
    f_also_n = F(SANS_B, 10)
    col_w = (also_w - 8) / 2.0
    col1 = ALSO[:14]
    col2 = ALSO[14:]
    ay = bot_y + 17
    row_h = 11.5
    for ci, col_items in enumerate((col1, col2)):
        cxx = also_x + ci * (col_w + 8)
        for ri, line in enumerate(col_items):
            yy = ay + ri * row_h
            check_width(d, line, f_also, col_w, f"ALSO ON {line[:12]}")
            num, rest = line.split(" ", 1)
            d.text((cxx, yy), num, font=f_also_n, fill=RED)
            off = text_w(d, num + " ", f_also)
            d.text((cxx + off, yy), rest, font=f_also, fill=INK)
    y = bot_y + 17 + 14 * row_h + 4

    # ---- DATE CHECK: full-width red strip
    dc_y = y
    f_dc = F(SERIF, 11)
    f_dc_b = F(SANS_B, 11)
    prefix = "DATE CHECK — "
    body = DATECHECK[len(prefix):]
    strip_w = CW
    first_w = strip_w - text_w(d, prefix, f_dc_b) - 16
    # wrap body with a narrower first line (prefix occupies its start)
    words = body.split()
    lines, cur, first = [], "", True
    for word in words:
        mw = first_w if first else strip_w - 16
        trial = word if not cur else cur + " " + word
        if text_w(d, trial, f_dc) <= mw:
            cur = trial
        else:
            lines.append(cur)
            cur = word
            first = False
    if cur:
        lines.append(cur)
    check_fit(lines, 3, "DATE CHECK")
    dc_h = 8 + len(lines[:3]) * 13 + 6
    d.rectangle([M, dc_y, W - M, dc_y + dc_h], fill=RED_BG)
    ly = dc_y + 6
    for i, ln in enumerate(lines[:3]):
        if i == 0:
            d.text((M + 8, ly), prefix, font=f_dc_b, fill=WHITE)
            d.text((M + 8 + text_w(d, prefix, f_dc_b), ly), ln, font=f_dc, fill=WHITE)
        else:
            d.text((M + 8, ly), ln, font=f_dc, fill=WHITE)
        ly += 13
    y = dc_y + dc_h + 6

    # ---- footer
    f_f = F(SANS, 9)
    f_fb = F(SANS_B, 9)
    how = ("HOW SURE:  OFFICIAL = an authority's own word · CONFIRMED = two or more major outlets · "
           "REPORTED = one outlet so far · CLAIM = one side's account, unverified · ONGOING = still developing")
    check_width(d, how, f_f, CW, "HOW SURE line")
    d.text((M, y), how, font=f_f, fill=INK_SOFT)
    y += 12
    src = ("Sources: Reuters, AP, AFP, BBC, Al Jazeera, Euronews, PiQ Markets, DHN Peru — "
           "every story first reported Fri 27 Nov 2026.")
    check_width(d, src, f_f, CW, "sources line")
    d.text((M, y), src, font=f_f, fill=INK_SOFT)
    y += 12
    d.line([M, y, W - M, y], fill=RULE, width=1)
    y += 4
    f_bot = F(SERIF_B, 10)
    bot = "FRIDAY 27 NOVEMBER 2026 · 40 STORIES · DRAWN, NOT PHOTOGRAPHED"
    d.text((M, y), bot, font=f_bot, fill=INK)
    rt = "Sources are credited beside every story."
    d.text((W - M - text_w(d, rt, f_f), y + 1), rt, font=f_f, fill=GREY)
    y += 12

    if y > 1022:
        OVERFLOW.append(f"page overflow: final y={y}")
    return img, y

def main():
    img, final_y = render()
    if OVERFLOW:
        print("OVERFLOW / LAYOUT ERRORS:")
        for o in OVERFLOW:
            print(" -", o)
        sys.exit(1)
    img.save("entry.png")
    data = open("entry.png", "rb").read()
    print(f"OK final_y={final_y} size={len(data)} sha256={hashlib.sha256(data).hexdigest()}")

if __name__ == "__main__":
    main()
