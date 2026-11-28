#!/usr/bin/env python3
"""Render the 27 November 2026 world-news front page (1024x1024, full colour).

Template: THE WORLD IN ONE DAY newspaper, cream paper, serif headlines,
region colour system, 3 heroes + 8 pictured mid stories + numbered ALSO ON
list, world map with numbered pins, DATE CHECK box. Data is 27 Nov 2026
events only (event date, not publish time); the EU summit talks ran Thu
26 Nov and only the collapse was announced early Fri 27 Nov.
"""
import hashlib
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 248, 240)
INK = (18, 21, 27)
RED = (141, 58, 69)
NAVY = (31, 46, 84)
GOLD = (240, 187, 95)
TAN = (242, 237, 227)
GREY = (90, 90, 90)
LIGHT_LINE = (200, 192, 172)

F_SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
F_SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
F_SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
F_SERIF_BI = "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"
F_SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
F_SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


# ---------------- region system ----------------
REGIONS = [
    ("EUR", "EUROPE", (106, 63, 160)),
    ("EAS", "EAST ASIA", (14, 124, 107)),
    ("SEA", "SE ASIA", (46, 125, 50)),
    ("SAS", "SOUTH ASIA", (198, 93, 33)),
    ("MDE", "MIDDLE EAST", (141, 58, 69)),
    ("AME", "N. AMERICA", (176, 48, 96)),
    ("LAM", "LATIN AMERICA", (139, 90, 43)),
    ("AFR", "AFRICA", (31, 78, 121)),
    ("OCE", "OCEANIA", (43, 95, 168)),
    ("WLD", "WORLD", (61, 61, 61)),
]
R_COL = {code: col for code, _, col in REGIONS}
R_NAME = {code: name for code, name, _ in REGIONS}

STATUS_COL = {
    "OFFICIAL": (34, 120, 60),
    "CONFIRMED": (31, 95, 168),
    "REPORTED": (198, 110, 20),
    "CLAIM": (176, 40, 40),
    "ONGOING": (90, 90, 90),
}

# ---------------- stories: 40 total, 10 regions ----------------
# heroes: (num, region, kicker, status, headline, summary, why, source)
HEROES = [
    (1, "EUR", "BRUSSELS · SUMMIT", "CONFIRMED",
     "EU budget summit collapses as four walk out",
     "Announced early Friday: no deal on the seven-year budget; the \u20ac45bn "
     "Ukraine loan is stuck \u2014 24 back it, 3 refuse.",
     "Without a budget, Ukraine funding, defence and farm subsidies all hang.",
     "Europesays / Radio Liberty"),
    (2, "AME", "NEW YORK · SHOPPING", "CONFIRMED",
     "Black Friday: $13bn online as US markets rally",
     "Online sales hit $9.7bn by 18:30 ET, heading for $13bn; S&P +1.6%, "
     "Nasdaq +2.3%, Dow +1.2%.",
     "The best Black Friday in over a decade \u2014 a barometer of US consumer strength.",
     "Reuters / Adobe, Barron\u2019s"),
    (3, "AME", "PITTSBURGH · SPORT", "CONFIRMED",
     "Steelers crush Broncos 27\u20135 on Black Friday",
     "Mason Rudolph starts at QB; Watt\u2019s fumble TD and Ramsey\u2019s pick-six "
     "power Pittsburgh in the rain.",
     "Pittsburgh\u2019s first game since Rodgers was released \u2014 a statement win.",
     "Reuters, AP, NBC Sports"),
]

# mids: (num, region, kicker, status, headline, summary, source, visual)
# visual = ("num", big_text, sub) | ("scene", kind)
MIDS = [
    (4, "OCE", "WELLINGTON · ELECTION", "CONFIRMED",
     "Luxon coalition one seat short of a majority",
     "Final count: 65 of 130 seats; the Opportunity Party is kingmaker.",
     "Reuters, Daily Maverick", ("num", "65/130", "SEATS \u00b7 ONE SHORT")),
    (5, "MDE", "LUSAIL · SPORT", "CONFIRMED",
     "Antonelli fastest in both Qatar practices",
     "FP1 1:23.217, FP2 1:23.077; Mercedes 1\u20132 in both sessions.",
     "Crash.net, Pirelli", ("num", "1:23.077", "FP2 \u00b7 FASTEST LAP")),
    (6, "EAS", "SEOUL · MARKETS", "CONFIRMED",
     "Asia rallies as KOSPI leads +2.2%",
     "KOSPI 4,812.65; Nikkei +0.7% to 57,919; ASX +0.4%.",
     "AP, Al Jazeera", ("scene", "chart")),
    (7, "EUR", "BERLIN · POLITICS", "CONFIRMED",
     "M\u00e9lenchon calls for a total France\u2013Germany reset",
     "In Berlin he urges an overhaul of ties and talks with China.",
     "Le Monde, AFP", ("scene", "podium")),
    (8, "WLD", "LONDON · ENERGY", "CONFIRMED",
     "Brent $96.19, near a one-month high",
     "Up almost $2 on Thursday; ANZ sees $100 within reach.",
     "Reuters", ("num", "$96.19", "BRENT / BARREL")),
    (9, "WLD", "NEW YORK · MARKETS", "CONFIRMED",
     "Dollar heads for a third monthly gain",
     "Index 103.8, +1.8% in a month on safe-haven demand.",
     "HK Business Wire", ("num", "103.8", "DOLLAR INDEX")),
    (10, "SAS", "CHRISTCHURCH · SPORT", "CONFIRMED",
     "NZ 246/5 on day one of 2nd Test",
     "Latham 59, Blundell 53*; Akash Deep 2\u201352 for India.",
     "ESPNcricinfo", ("num", "246/5", "DAY 1 \u00b7 85 OVERS")),
    (11, "LAM", "CALLAO · WEATHER", "ONGOING",
     "Peru\u2019s abnormal waves close ~96 ports",
     "Waves 2\u20133\u00d7 normal; sea anomaly +6.22\u00b0C, a record.",
     "DHN Peru", ("num", "96", "PORTS SHUT")),
]

# also-on: (num, region, city, text, source)
ALSO = [
    (12, "EUR", "Nuremberg", "Christkindlesmarkt opens 17:30", "City of Nuremberg"),
    (13, "EUR", "Yerevan", "Armenia replaces Russian border guards", "PiQ Markets"),
    (14, "EUR", "Warsaw", "Poland signs Palantir AI software deal", "PiQ Markets"),
    (15, "EUR", "London", "Schroders warns pension rules burden", "PiQ Markets"),
    (16, "EUR", "Madrid", "Spain heads to snap election on Sunday", "BBC"),
    (17, "EUR", "Kyiv", "Russia launches 155 drones overnight", "Kyiv Post"),
    (18, "AME", "Washington", "Trump, Rutte urge Russia not to widen war", "News digest"),
    (19, "EUR", "Kyiv", "Prisoner swap expected before holidays", "News digest"),
    (20, "OCE", "Brisbane", "Queensland ambulance chief resigns", "7NEWS"),
    (21, "EAS", "Tokyo", "Core inflation hits a 16-month high", "Reuters"),
    (22, "EAS", "Seoul", "Bank of Korea hikes rates, lifts outlook", "HK Business Wire"),
    (23, "SEA", "Singapore", "Singapore urges ASEAN deeper integration", "ASEAN Coverage"),
    (24, "SEA", "Jakarta", "SE Asian bourses join regional rally", "Al Jazeera"),
    (25, "SAS", "Doha", "Rising Stars semi: Shaheens vs Bangladesh A", "Raj Global Studies"),
    (26, "SAS", "New Delhi", "India says US trade deal nearly done", "News digest"),
    (27, "MDE", "Tehran", "Iran accuses Zelenskyy of \u2018false flag\u2019", "Fox News"),
    (28, "MDE", "Ankara", "Erdogan approves Mecca defence pact", "News digest"),
    (29, "LAM", "Buenos Aires", "Argentina limits central-bank printing", "News digest"),
    (30, "AFR", "Accra", "Twifo Praso clash kills 1, 100 police sent", "MyJoyOnline"),
    (31, "AFR", "Abuja", "Nigeria clears pension arrears since 2013", "Punch"),
    (32, "AFR", "Lagos", "Road crash kills 6, injures 12", "Vanguard"),
    (33, "AFR", "Nairobi", "Two KWS officers convicted of abduction", "The Standard"),
    (34, "AFR", "Maputo", "Mozambique\u2013China debt deal saves $196.4m", "Club of Mozambique"),
    (35, "AFR", "Asaba", "PANDEF seeks probe into Delta killing", "Punch"),
    (36, "AFR", "Luanda", "Marconi residents protest water, power", "Hold On Angola"),
    (37, "AFR", "Porto-Novo", "Benin CES seeks 2027 budget", "La Nouvelle Tribune"),
    (38, "AFR", "Bujumbura", "Burundi moves prison chiefs after scandal", "SOS M\u00e9dias Burundi"),
    (39, "AFR", "Praia", "Prosecutor protection tests guarantees", "Not\u00edcias do Norte"),
    (40, "AFR", "Lusaka", "Two Livingstone police held for graft", "Zambia Monitor"),
]

REGION_COUNTS = [("EUROPE", 9, "EUR"), ("EAST ASIA", 3, "EAS"),
                 ("SE ASIA", 2, "SEA"), ("SOUTH ASIA", 3, "SAS"),
                 ("MIDDLE EAST", 3, "MDE"), ("N. AMERICA", 3, "AME"),
                 ("LATIN AMERICA", 2, "LAM"), ("AFRICA", 11, "AFR"),
                 ("OCEANIA", 2, "OCE"), ("WORLD", 2, "WLD")]

STATS = [
    ("\u20ac45bn", "EU LOAN STUCK"),
    ("$13bn", "BLACK FRIDAY ONLINE"),
    ("27\u20135", "STEELERS\u2013BRONCOS"),
    ("65/130", "LUXON SEATS"),
    ("$96.19", "BRENT / BARREL"),
    ("96", "PERU PORTS SHUT"),
]

TIMELINE = ("01:40 Brent $96.19 \u00b7 03:07 NZ count 65/130 \u00b7 13:30 F1 FP1: "
            "Antonelli P1 \u00b7 16:30 Nuremberg market opens \u00b7 18:00 US close: "
            "S&P +1.6% \u00b7 20:00 NFL kickoff \u00b7 23:00 Steelers 27\u20135")

DATE_CHECK = [
    "This page carries only Friday 27 November 2026\u2019s own news. Left out on purpose:",
    "\u2022 EU summit TALKS ran Thu 26 Nov (12 hrs) \u2014 only the collapse was announced early Fri 27 Nov.",
    "\u2022 Kuwait drone strike, 2 Italian technicians killed \u2014 Thu 26 Nov.",
    "\u2022 Cairo tanker fire \u2014 Tue 25 Nov. \u00b7 Russia\u2019s 113-drone Kyiv attack \u2014 night of 25\u201326 Nov",
    "  (not the 155-drone attack of 27 Nov). \u00b7 Ebola in DR Congo passes 12,000 \u2014 26 Nov.",
    "\u2022 COP31 Antalya collapses \u2014 26 Nov. \u00b7 Thanksgiving storm blackout, 900,000+ out \u2014 26 Nov.",
    "\u2022 \u2018KOSPI +4.34%\u2019 \u2014 that was the 28 Nov session, not 27 Nov.",
]

# map pins: (num, lon, lat, label)
PINS = [
    (1, 4.0, 45.0, "Brussels"), (2, -66.0, 44.0, "New York"),
    (3, -90.0, 43.0, "Pittsburgh"), (4, 164.0, -36.0, "Wellington"),
    (5, 51.5, 25.3, "Doha"), (6, 127.0, 37.5, "Seoul"),
    (7, 20.0, 57.0, "Berlin"), (8, -12.0, 57.0, "London"),
    (9, -76.0, 32.0, "Washington"), (10, 182.0, -48.0, "Christchurch"),
    (11, -77.1, -12.1, "Callao"),
]


# ---------------- text helpers ----------------
def wrap(text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, text, fnt, max_w, fill=INK, leading=None, max_lines=None):
    lines = wrap(text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    lh = leading or int(fnt.size * 1.18)
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def pill(d, x, y, text, bg, fg=(255, 255, 255), fnt=None, pad_x=5, h=14):
    fnt = fnt or font(F_SANS_B, 9)
    w = int(fnt.getlength(text)) + pad_x * 2
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    d.text((x + pad_x, y + 2), text, font=fnt, fill=fg)
    return w


# ---------------- illustrations ----------------
def hero_eu(d, x, y, w, h):
    """Brussels summit: navy hall, gold EU stars arc, table, tipped chair."""
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(24, 34, 62))
    # gold stars: full EU circle of 12
    cx, cy, r = x + w // 2, y + 44, 20
    import math
    for k in range(12):
        a = -math.pi / 2 + k * math.pi / 6.0
        sx, sy = cx + r * math.cos(a), cy + r * math.sin(a)
        d.regular_polygon((sx, sy, 3.5), 5, rotation=90, fill=GOLD)
    # long table + chairs
    d.rectangle([x + 18, y + h - 24, x + w - 18, y + h - 16], fill=(214, 196, 160))
    for cx2 in (x + 60, x + w // 2, x + w - 60):
        d.rectangle([cx2 - 14, y + h - 14, cx2 + 14, y + h - 6], fill=(30, 30, 34))
    # tipped chair (walk-out) at the right end of the table
    d.polygon([(x + w - 100, y + h - 12), (x + w - 72, y + h - 26),
               (x + w - 68, y + h - 20), (x + w - 96, y + h - 6)], fill=(200, 60, 60))
    d.rectangle([x + 30, y + h - 34, x + 78, y + h - 24], fill=(255, 255, 255))
    d.line([x + 36, y + h - 60, x + 72, y + h - 60], fill=RED, width=2)
    d.line([x + 36, y + h - 57, x + 64, y + h - 57], fill=RED, width=2)
    # red NO DEAL ribbon
    d.rectangle([x, y, x + w, y + 18], fill=RED)
    d.text((x + 8, y + 3), "NO DEAL \u2014 24 BACK IT, 3 REFUSE",
           font=font(F_SANS_B, 10), fill=(255, 255, 255))


def hero_shop(d, x, y, w, h):
    """Black Friday storefront: striped awning, SALE oval, bags, crowd."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 226, 205))
    # striped awning
    for i in range(9):
        col = (176, 48, 60) if i % 2 == 0 else (250, 248, 240)
        d.rectangle([x + i * (w // 9), y, x + (i + 1) * (w // 9), y + 22], fill=col)
    d.rectangle([x, y + 22, x + w, y + 26], fill=(120, 40, 48))
    # shop front
    d.rectangle([x + 14, y + 26, x + w - 14, y + h - 8], fill=(214, 196, 160))
    d.rectangle([x + w // 2 - 26, y + 44, x + w // 2 + 26, y + h - 8], fill=(43, 95, 168))
    d.rectangle([x + w // 2 - 26, y + 44, x + w // 2 + 26, y + 62], fill=(120, 190, 220))
    # SALE oval
    d.ellipse([x + 16, y + 34, x + 96, y + 66], fill=RED, outline=(255, 255, 255), width=2)
    d.text((x + 30, y + 43), "SALE", font=font(F_SANS_B, 15), fill=(255, 255, 255))
    # shopping bags + people silhouettes
    for bx in (x + w - 78, x + w - 52):
        d.polygon([(bx, y + h - 26), (bx + 18, y + h - 26), (bx + 15, y + h - 10),
                   (bx + 3, y + h - 10)], fill=(176, 48, 96))
        d.arc([bx + 4, y + h - 32, bx + 14, y + h - 20], 180, 360, fill=(60, 60, 60), width=2)
    for px in (x + 130, x + 158, x + 186, x + 214):
        d.ellipse([px, y + h - 34, px + 12, y + h - 22], fill=(30, 30, 34))
        d.rectangle([px + 1, y + h - 22, px + 11, y + h - 8], fill=(30, 30, 34))


def hero_nfl(d, x, y, w, h):
    """Football field: green turf, yard lines, goalposts, ball, score."""
    d.rectangle([x, y, x + w, y + h], fill=(46, 125, 62))
    for i in range(1, 6):
        d.rectangle([x, y + i * (h // 6), x + w, y + i * (h // 6) + 2], fill=(255, 255, 255))
    # goalposts
    d.line([x + 40, y + 8, x + 40, y + 44], fill=(240, 187, 95), width=4)
    d.line([x + 28, y + 8, x + 52, y + 8], fill=(240, 187, 95), width=4)
    # football
    d.ellipse([x + w - 78, y + h - 40, x + w - 38, y + h - 16], fill=(122, 72, 32))
    d.line([x + w - 72, y + h - 28, x + w - 44, y + h - 28], fill=(255, 255, 255), width=2)
    # scoreboard — the one score, centred on the field as the focal point:
    # white on black, enlarged, dead centre of the turf (clears the
    # goalposts on the left and the ball on the lower right).
    sf = font(F_SANS_B, 18)
    st = "PIT 27 \u2013 DEN 5"
    pw, ph = int(sf.getlength(st)) + 24, 32
    px0, py0 = x + (w - pw) // 2, y + (h - ph) // 2
    d.rectangle([px0, py0, px0 + pw, py0 + ph], fill=(18, 21, 27))
    d.text((px0 + 12, py0 + 7), st, font=sf, fill=(255, 255, 255))
    # (the plain white "27-5" yard numbers were removed: the yard line cut
    # through them so they were unreadable, and the score already lives in
    # the centred scoreboard above — one score only.)


def mid_visual(d, x, y, w, h, visual):
    kind = visual[0]
    if kind == "num":
        _, big, sub = visual
        d.rectangle([x, y, x + w, y + h], fill=TAN)
        d.rectangle([x, y, x + w, y + 3], fill=R_COL["WLD"])
        f = font(F_SERIF_B, 26 if len(big) <= 6 else 20)
        d.text((x + 8, y + 2), big, font=f, fill=INK)
        d.text((x + 8, y + h - 11), sub, font=font(F_SANS_B, 8), fill=GREY)
    elif visual[1] == "chart":
        d.rectangle([x, y, x + w, y + h], fill=(232, 244, 238))
        # Same 3px dark top strip as the "num" cards (Luxon/Antonelli):
        # one segment per card, with paper gaps at the column gutters,
        # matching the divider between the two mid-grid rows.
        d.rectangle([x, y, x + w, y + 3], fill=R_COL["WLD"])
        # Chart is clamped to the inner box: 10px inset on every side, so
        # the 3px stroke stays >=8px from the box edges. The "+2.2%"
        # label owns the top-right corner, so the line stops 8px short
        # of it and can never cross into the hero text above or the
        # Melenchon card on the right.
        f_lab = font(F_SANS_B, 13)
        lab_w = f_lab.getlength("+2.2%")
        ix0, iy0 = x + 10, y + 10
        ix1, iy1 = x + w - 10, y + h - 10
        lab_x = ix1 - lab_w
        vals = [i * 5 + (i % 3) * 4 for i in range(9)]
        vmax = max(vals)
        x_end = lab_x - 8
        pts = [(ix0 + i * (x_end - ix0) / 8.0,
                iy1 - v * (iy1 - iy0) / vmax) for i, v in enumerate(vals)]
        d.line(pts, fill=(14, 124, 107), width=3, joint="curve")
        # Label sits in the top-right corner of the same inner box:
        # right edge at ix1, top at iy0 (>=8px margins on all sides).
        d.text((lab_x, iy0), "+2.2%", font=f_lab, fill=(14, 124, 107))
    elif visual[1] == "podium":
        d.rectangle([x, y, x + w, y + h], fill=(238, 232, 220))
        # Same 3px dark top strip as the "num" cards: one segment per
        # card, with paper gaps at the column gutters.
        d.rectangle([x, y, x + w, y + 3], fill=R_COL["WLD"])
        d.rectangle([x + w // 2 - 30, y + h - 22, x + w // 2 + 30, y + h], fill=(90, 60, 40))
        d.ellipse([x + w // 2 - 9, y + 4, x + w // 2 + 9, y + 22], fill=(30, 30, 34))
        d.line([x + w // 2 + 12, y + 18, x + w // 2 + 26, y + 8], fill=(30, 30, 34), width=2)
        d.ellipse([x + w // 2 + 24, y + 4, x + w // 2 + 30, y + 10], fill=(30, 30, 34))


# simplified world map (coarse equirectangular polygons, lon/lat)
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-60, 60),
     (-55, 47), (-70, 42), (-80, 32), (-90, 21), (-97, 16), (-105, 20),
     (-115, 30), (-125, 40), (-150, 60)],
    [(-80, 10), (-60, 5), (-50, 0), (-40, -5), (-35, -10), (-40, -20),
     (-50, -30), (-60, -40), (-70, -50), (-75, -30), (-80, -15)],
    [(-10, 36), (-5, 44), (0, 50), (5, 55), (10, 58), (20, 60), (30, 60),
     (35, 55), (30, 45), (25, 40), (15, 38), (5, 38)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (50, 10), (45, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -25), (10, -15), (5, 0), (-5, 5)],
    [(35, 55), (50, 70), (70, 72), (100, 75), (130, 72), (160, 70),
     (170, 60), (160, 55), (140, 40), (130, 35), (120, 25), (105, 10),
     (100, 5), (90, 15), (80, 10), (70, 20), (60, 25), (50, 30), (40, 35)],
    [(113, -22), (125, -15), (135, -12), (145, -15), (150, -25),
     (145, -35), (135, -38), (125, -35)],
]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(233, 240, 244))
    def px(lon, lat):
        return (x + (lon + 180) / 360.0 * w, y + (85 - lat) / 145.0 * h)
    for poly in CONTINENTS:
        d.polygon([px(lo, la) for lo, la in poly], fill=(226, 216, 190),
                  outline=(150, 138, 110))
    # NZ dot
    nx, ny = px(167, -41)
    d.ellipse([nx - 3, ny - 3, nx + 3, ny + 3], fill=(226, 216, 190),
              outline=(150, 138, 110))
    for num, lon, lat, _lbl in PINS:
        cx, cy = px(lon, lat)
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED,
                  outline=(255, 255, 255), width=1)
        f = font(F_SANS_B, 8)
        tw = f.getlength(str(num))
        d.text((cx - tw / 2, cy - 4), str(num), font=f, fill=(255, 255, 255))


# ---------------- layout ----------------
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 14
    X0, X1 = M, W - M

    # masthead
    d.text((X0, 8), "THE WORLD IN ONE DAY", font=font(F_SANS_B, 15), fill=RED)
    r = "40 STORIES \u00b7 10 REGIONS \u00b7 FRIDAY 27 NOVEMBER 2026"
    d.text((X1 - font(F_SANS_B, 11).getlength(r), 11), r, font=font(F_SANS_B, 11), fill=INK)
    d.line([X0, 30, X1, 30], fill=INK, width=2)

    # giant date headline
    d.text((X0, 34), "Friday 27 November 2026", font=font(F_SERIF_B, 62), fill=INK)
    d.line([X0, 100, X1, 100], fill=INK, width=1)

    # deck
    d.text((X0, 104),
           "EU summit fails \u00b7 Black Friday $13bn \u00b7 Steelers crush Broncos 27\u20135 "
           "\u2014 a day across the world.",
           font=font(F_SERIF_I, 16), fill=INK)

    # region pills row
    y = 124
    px = X0
    for name, count, code in REGION_COUNTS:
        txt = f"{name} {count}"
        wdt = pill(d, px, y, txt, R_COL[code], fnt=font(F_SANS_B, 10), h=16)
        px += wdt + 5
    d.line([X0, 144, X1, 144], fill=LIGHT_LINE, width=1)

    # stats bar (6 giant numbers)
    y0, y1 = 148, 196
    d.rectangle([X0, y0, X1, y1], fill=INK)
    cell = (X1 - X0) / 6
    for i, (num, lab) in enumerate(STATS):
        cx = X0 + cell * i
        if i:
            d.line([cx, y0 + 8, cx, y1 - 8], fill=(70, 70, 70), width=1)
        f = font(F_SERIF_B, 30)
        tw = f.getlength(num)
        d.text((cx + (cell - tw) / 2, y0 + 4), num, font=f, fill=(255, 255, 255))
        fl = font(F_SANS_B, 9)
        tl = fl.getlength(lab)
        d.text((cx + (cell - tl) / 2, y1 - 15), lab, font=fl, fill=(180, 180, 180))

    # timeline strip
    y0, y1 = 200, 224
    d.rectangle([X0, y0, X1, y1], fill=NAVY)
    d.text((X0 + 6, y0 + 6), "THE DAY IN UTC", font=font(F_SANS_B, 11), fill=GOLD)
    d.text((X0 + 108, y0 + 6), TIMELINE, font=font(F_SANS, 11), fill=(255, 255, 255))

    # ---- heroes ----
    hy, hh = 228, 220
    hw, gap = 324, 12
    hero_draw = [hero_eu, hero_shop, hero_nfl]
    for i, h in enumerate(HEROES):
        num, reg, kicker, status, head, summ, why, src = h
        x = X0 + i * (hw + gap)
        hero_draw[i](d, x, hy, hw, 90)
        yy = hy + 90 + 4
        w1 = pill(d, x, yy, f"{R_NAME[reg][:3]} 0{num} / {kicker}", R_COL[reg],
                  fnt=font(F_SANS_B, 9), h=14)
        pill(d, x + w1 + 4, yy, status, STATUS_COL[status], fnt=font(F_SANS_B, 9), h=14)
        yy += 18
        yy = draw_wrapped(d, x, yy, head, font(F_SERIF_B, 19), hw, leading=21, max_lines=2)
        yy += 2
        yy = draw_wrapped(d, x, yy, summ, font(F_SERIF, 12), hw, leading=13, max_lines=2)
        yy += 3
        yy = draw_wrapped(d, x, yy, "WHY IT MATTERS \u2014 " + why,
                          font(F_SERIF_I, 11), hw, fill=RED, leading=12, max_lines=2)
        d.text((x, hy + hh - 11), src, font=font(F_SANS, 9), fill=GREY)

    # ---- mid stories: 4 x 2 ----
    my = 456
    # The rule above the mid-grid is drawn per card (a 3px strip at the
    # top of each visual box), so it stays segmented with paper gaps at
    # the column gutters — same style as the divider between the two
    # mid-grid rows below. No full-width rule here.
    mw, mh, mgap = 243, 100, 10
    for i, m in enumerate(MIDS):
        num, reg, kicker, status, head, summ, src, visual = m
        col, row = i % 4, i // 4
        x = X0 + col * (mw + mgap)
        y = my + row * (mh + 4)
        mid_visual(d, x, y, mw, 40, visual)
        yy = y + 43
        w1 = pill(d, x, yy, f"{R_NAME[reg][:3]} {num:02d} / {kicker}", R_COL[reg],
                  fnt=font(F_SANS_B, 8), h=12)
        pill(d, x + w1 + 3, yy, status, STATUS_COL[status], fnt=font(F_SANS_B, 8), h=12)
        yy += 15
        yy = draw_wrapped(d, x, yy, head, font(F_SERIF_B, 13), mw, leading=14, max_lines=2)
        d.text((x, y + mh - 10), src, font=font(F_SANS, 8), fill=GREY)

    # ---- ALSO ON ----
    ay = 666
    d.line([X0, ay, X1, ay], fill=INK, width=2)
    d.text((X0, ay + 4),
           "ALSO ON FRIDAY \u2014 29 MORE STORIES, NUMBERED AND COLOUR-MATCHED BY REGION",
           font=font(F_SANS_B, 11), fill=INK)
    ly = ay + 22
    colw = (X1 - X0 - 2 * 12) / 3
    f_city = font(F_SERIF_B, 9.5)
    f_txt = font(F_SERIF, 9.5)
    f_src = font(F_SANS, 8)
    for i, (num, reg, city, text, src) in enumerate(ALSO):
        col, row = i % 3, i // 3
        x = X0 + col * (colw + 12)
        y = ly + row * 14
        d.text((x, y), f"{num:02d}", font=font(F_SANS_B, 10), fill=R_COL[reg])
        fx = x + 24
        # auto-fit: shrink the story text (then the source) so the line
        # never runs into the next column or off the page
        city_t = city + " \u2014 "
        words = text.split()
        while (words and f_city.getlength(city_t) + f_txt.getlength(" ".join(words))
               + 4 + f_src.getlength(src) > colw - 26):
            words = words[:-1]
        txt = " ".join(words)
        if len(words) < len(text.split()):
            txt += "\u2026"
        src_t = src
        while (f_city.getlength(city_t) + f_txt.getlength(txt)
               + 4 + f_src.getlength(src_t) > colw - 26 and " " in src_t):
            src_t = src_t.rsplit(" ", 1)[0] + "\u2026"
        d.text((fx, y), city_t, font=f_city, fill=INK)
        cw = f_city.getlength(city_t)
        d.text((fx + cw, y), txt, font=f_txt, fill=INK)
        tw = f_txt.getlength(txt)
        d.text((fx + cw + tw + 4, y), src_t, font=f_src, fill=GREY)

    # ---- bottom band: map | DATE CHECK | HOW SURE ----
    by = 828
    d.line([X0, by, X1, by], fill=INK, width=1)
    # map
    d.text((X0, by + 6), "WHERE IT HAPPENED \u2014 THE 11 PICTURED STORIES",
           font=font(F_SANS_B, 10), fill=INK)
    draw_map(d, X0, by + 22, 326, 118)
    legs = ["01 Brussels \u00b7 02 New York \u00b7 03 Pittsburgh \u00b7 04 Wellington",
            "05 Doha \u00b7 06 Seoul \u00b7 07 Berlin \u00b7 08 London \u00b7 09 Washington",
            "10 Christchurch \u00b7 11 Callao"]
    yy = by + 144
    for ln in legs:
        d.text((X0, yy), ln, font=font(F_SANS, 9), fill=GREY)
        yy += 12
    # DATE CHECK
    bx = 352
    d.rectangle([bx, by + 6, bx + 322, by + 174], outline=RED, width=2)
    d.text((bx + 8, by + 10), "DATE CHECK", font=font(F_SANS_B, 12), fill=RED)
    yy = by + 28
    for ln in DATE_CHECK:
        yy = draw_wrapped(d, bx + 8, yy, ln, font(F_SERIF, 9.5), 306, leading=11)
        yy += 1
    # HOW SURE
    hx = 688
    d.text((hx, by + 6), "HOW SURE", font=font(F_SANS_B, 11), fill=INK)
    yy = by + 22
    for label, (desc, col) in [
            ("OFFICIAL", ("an authority\u2019s own word", (34, 120, 60))),
            ("CONFIRMED", ("two or more major outlets", (31, 95, 168))),
            ("REPORTED", ("one account, unverified", (198, 110, 20))),
            ("CLAIM", ("one side\u2019s account, unverified", (176, 40, 40))),
            ("ONGOING", ("still developing", (90, 90, 90)))]:
        pill(d, hx, yy, label, col, fnt=font(F_SANS_B, 9), h=13)
        d.text((hx + 82, yy + 1), desc, font=font(F_SANS, 10), fill=INK)
        yy += 17
    yy += 4
    d.line([hx, yy, X1, yy], fill=LIGHT_LINE, width=1)
    yy += 6
    yy = draw_wrapped(d, hx, yy,
                      "Sources: Reuters, AP, AFP, BBC, Al Jazeera, Euronews, PiQ Markets, "
                      "DHN Peru \u2014 every story first reported Fri 27 Nov 2026.",
                      font(F_SANS, 10), X1 - hx, leading=13)

    # footer
    d.line([X0, 1010, X1, 1010], fill=INK, width=1)
    d.text((X0, 1013), "FRIDAY 27 NOVEMBER 2026 \u00b7 40 STORIES \u00b7 DRAWN, NOT PHOTOGRAPHED",
           font=font(F_SANS_B, 9), fill=INK)
    d.text((X1 - font(F_SANS, 9).getlength("Sources are credited beside every story."), 1013),
           "Sources are credited beside every story.", font=font(F_SANS, 9), fill=GREY)
    return img


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    im = render()
    im.save(out, optimize=True)
    data = open(out, "rb").read()
    print(out, im.size, len(data), "bytes, sha256",
          hashlib.sha256(data).hexdigest())
