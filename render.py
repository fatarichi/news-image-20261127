# render.py — news-image-20261127 "THE WORLD IN ONE DAY"
# Koran 1 halaman, 37 cerita, 10 region. Dibangun dari spek pola juara FINAL
# (50 entri top 10 x 5 hari, 17 gambar juara) + riset 27 Nov 2026.
# Python + PIL + Liberation Serif. Deterministik: tanpa random, tanpa jam/tanggal
# di dalam gambar. Output: entry.png 1024x1024.
import math
import os
import hashlib
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = "#FBF8F0"      # kertas krem
INK = "#12151B"        # tinta hitam
NAVY = "#3C4A73"
NAVY_D = "#243049"
MAROON = "#8D3A45"
GOLD = "#97703B"
GOLD_B = "#F0BB5F"
TAN = "#F2EDE3"
GREY = "#6B7280"
RED = "#C0392B"

FDIR = "/usr/share/fonts/truetype/liberation/"

def F(name, size):
    return ImageFont.truetype(FDIR + name, size)

f_mast = F("LiberationSerif-Bold.ttf", 13)
f_date = F("LiberationSerif-Bold.ttf", 76)
f_deck = F("LiberationSerif-Italic.ttf", 15)
f_pill = F("LiberationSerif-Bold.ttf", 11)
f_stat_n = F("LiberationSerif-Bold.ttf", 38)
f_stat_l = F("LiberationSerif-Regular.ttf", 10)
f_tl = F("LiberationSerif-Bold.ttf", 11)
f_tl_i = F("LiberationSerif-Regular.ttf", 11)
f_kick = F("LiberationSerif-Bold.ttf", 11)
f_htitle = F("LiberationSerif-Bold.ttf", 25)
f_hbody = F("LiberationSerif-Regular.ttf", 12)
f_hwhy = F("LiberationSerif-BoldItalic.ttf", 11)
f_hsrc = F("LiberationSerif-Regular.ttf", 10)
f_mkick = F("LiberationSerif-Bold.ttf", 10)
f_mtitle = F("LiberationSerif-Bold.ttf", 13)
f_mbody = F("LiberationSerif-Regular.ttf", 10)
f_msrc = F("LiberationSerif-Regular.ttf", 9)
f_sect = F("LiberationSerif-Bold.ttf", 13)
f_list = F("LiberationSerif-Regular.ttf", 10)
f_list_b = F("LiberationSerif-Bold.ttf", 10)
f_small = F("LiberationSerif-Regular.ttf", 10)
f_small_b = F("LiberationSerif-Bold.ttf", 10)
f_foot = F("LiberationSerif-Bold.ttf", 9)
f_mapleg = F("LiberationSerif-Regular.ttf", 9)

# ---- region: (label, kode 3 huruf, warna tetap, jumlah cerita) ----
REGIONS = [
    ("EUROPE", "EUR", "#7A5FB0", 7),
    ("EAST ASIA", "EAS", "#2C7A6B", 3),
    ("SE ASIA", "SEA", "#4A9B4F", 2),
    ("SOUTH ASIA", "SAS", "#B7791F", 2),
    ("MIDDLE EAST", "MDE", "#C05621", 2),
    ("N. AMERICA", "AME", "#2B6CB0", 3),
    ("LATIN AMERICA", "LAT", "#B83280", 1),
    ("AFRICA", "AFR", "#9B2C2C", 13),
    ("OCEANIA", "OCE", "#2C5282", 2),
    ("WORLD", "WLD", "#4A5568", 2),
]

def rcol(code):
    for _, c, col, _ in REGIONS:
        if c == code:
            return col
    return INK

STATUS_COL = {
    "CONFIRMED": "#2B6CB0",
    "REPORTED": "#DD6B20",
    "ONGOING": "#718096",
    "CLAIM": "#C53030",
    "OFFICIAL": "#2F855A",
}

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

def tw(text, font):
    return d.textlength(text, font=font)

def wrap(text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if tw(t, font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines

def trunc(text, font, max_w):
    if tw(text, font) <= max_w:
        return text
    while text and tw(text + "…", font) > max_w:
        text = text[:-1]
    return text + "…"

def draw_lines(x, y, lines, font, fill, leading):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y

def pill(x, y, text, bg, fg, font):
    w_ = tw(text, font) + 12
    h_ = font.size + 8
    d.rounded_rectangle([x, y, x + w_, y + h_], radius=3, fill=bg)
    d.text((x + 6, y + 4), text, font=font, fill=fg)
    return w_

# ================= 1. MASTHEAD =================
d.rectangle([0, 0, W, 26], fill=NAVY)
d.text((8, 5), "THE WORLD IN ONE DAY", font=f_mast, fill="white")
rt = "37 STORIES  ·  10 REGIONS  ·  FRIDAY 27 NOVEMBER 2026"
d.text((W - 8 - tw(rt, f_mast), 5), rt, font=f_mast, fill=GOLD_B)

# ================= 2. JUDUL TANGGAL RAKSASA =================
d.text((8, 28), "Friday 27 November 2026", font=f_date, fill=INK)
d.line([8, 112, W - 8, 112], fill=INK, width=2)

# ================= 3. DECK =================
d.text((8, 118), "EU budget talks collapse  ·  Luxon one seat short  ·  Black Friday opens — a day across the world.",
       font=f_deck, fill=INK)

# ================= 4. HITUNGAN REGION =================
rx, ry = 8, 140
for label, code, col, cnt in REGIONS:
    t = "%s %d" % (label, cnt)
    w_ = tw(t, f_pill) + 12
    d.rounded_rectangle([rx, ry, rx + w_, ry + 20], radius=3, fill=col)
    d.text((rx + 6, ry + 4), t, font=f_pill, fill="white")
    rx += w_ + 5

# ================= 5. BAR ANGKA BESAR (bar hitam, 6 angka putih) =================
STATS = [
    ("€45bn", "EU loan stuck"),
    ("65/130", "NZ seats, 1 short"),
    ("+2.2%", "KOSPI Friday"),
    ("$96.19", "Brent per barrel"),
    ("96", "Peru ports shut"),
    ("$300", "Apple gift card max"),
]
sx, sy, sw, sh = 8, 166, 1008, 52
d.rectangle([sx, sy, sx + sw, sy + sh], fill=INK)
cw = sw // 6
for i, (num, lab) in enumerate(STATS):
    cx = sx + i * cw
    if i:
        d.line([cx, sy + 7, cx, sy + sh - 7], fill="#3A3F4A", width=1)
    d.text((cx + (cw - tw(num, f_stat_n)) / 2, sy + 3), num, font=f_stat_n, fill="white")
    d.text((cx + (cw - tw(lab, f_stat_l)) / 2, sy + 37), lab, font=f_stat_l, fill="#C9CDD6")

# ================= 6. TIMELINE =================
d.rectangle([8, 224, W - 8, 248], fill=NAVY_D)
d.text((14, 229), "THE DAY IN UTC", font=f_tl, fill=GOLD_B)
tl = ("01:40 Brent $96.19  ·  03:07 NZ final count  ·  08:00 Apple event opens  ·  "
      "13:30 F1 Qatar FP1  ·  16:30 Nuremberg market opens  ·  18:00 US markets close  ·  "
      "20:00 NFL kickoff")
d.text((14 + tw("THE DAY IN UTC  ", f_tl), 229), tl, font=f_tl_i, fill="white")

# ================= ADEGAN HERO (vektor datar 2-3 lapis + 1 aksen) =================
def star(cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill)

def scene_eu(x, y, w, h):
    # Langit navy + lingkaran bintang UE, satu bintang jatuh + meja sidang
    d.rectangle([x, y, x + w, y + h], fill=NAVY_D)
    cx, cy, rr = x + w // 2, y + 52, 44
    for i in range(12):
        ang = -math.pi / 2 + i * math.pi / 6
        sx_, sy_ = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
        if i == 4:
            star(sx_ + 30, sy_ + 36, 7, GOLD_B)
            for k in range(4):
                dx = sx_ + 30 - (k + 1) * 8
                dy = sy_ + 36 - (k + 1) * 8
                d.ellipse([dx - 2, dy - 2, dx + 2, dy + 2], fill=GOLD_B)
        else:
            star(sx_, sy_, 7, GOLD_B)
    # meja sidang terang + 4 kursi gelap + kertas putih
    for i in range(4):
        chx = x + 52 + i * 72
        d.rounded_rectangle([chx, y + h - 68, chx + 26, y + h - 52], radius=4, fill="#12151B")
    d.rectangle([x + 24, y + h - 52, x + w - 24, y + h - 26], fill="#D9C9A3")
    for i in range(4):
        chx = x + 52 + i * 72
        d.rectangle([chx + 4, y + h - 50, chx + 22, y + h - 42], fill="white")
    d.rectangle([x, y + h - 18, x + w, y + h], fill=MAROON)
    d.text((x + 8, y + h - 16), "BRUSSELS  ·  4 WALK OUT  ·  NO DEAL", font=f_msrc, fill="white")

def scene_nz(x, y, w, h):
    # Angka besar 65/130 + hemicycle parlemen (busur kursi)
    d.rectangle([x, y, x + w, y + h], fill=TAN)
    big = F("LiberationSerif-Bold.ttf", 32)
    d.text((x + (w - tw("65 / 130", big)) / 2, y + 4), "65 / 130", font=big, fill=NAVY_D)
    d.text((x + (w - tw("SEATS  ·  ONE SHORT", f_msrc)) / 2, y + 40), "SEATS  ·  ONE SHORT", font=f_msrc, fill=MAROON)
    cx, cy = x + w // 2, y + h + 2
    n = 0
    for rad, cnt in [(110, 44), (94, 43), (78, 43)]:
        for i in range(cnt):
            ang = math.pi + (i + 0.5) * math.pi / cnt
            px = cx + rad * math.cos(ang)
            py = cy + rad * math.sin(ang) * 0.85
            col = "#2B6CB0" if n < 65 else "#9AA3AD"
            if n == 65:
                col = RED
            d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=col)
            n += 1
    d.rectangle([x, y + h - 18, x + w, y + h], fill=NAVY)
    d.text((x + 8, y + h - 16), "WELLINGTON  ·  65 / 130  ·  ONE SEAT SHORT", font=f_msrc, fill="white")

def scene_bf(x, y, w, h):
    # Toko Black Friday: atap awning merah-putih, pintu, antrean, tanda SALE
    d.rectangle([x, y, x + w, y + h], fill="#EFE6D2")
    d.rectangle([x, y, x + w, y + 30], fill="#8A6D3B")
    for i in range(12):
        ax = x + i * (w // 12)
        d.rectangle([ax, y + 30, ax + w // 24, y + 48], fill=RED if i % 2 == 0 else "white")
    d.rectangle([x + w // 2 - 34, y + 48, x + w // 2 + 34, y + h - 20], fill=NAVY_D)
    d.rectangle([x + w // 2 - 22, y + 58, x + w // 2 + 22, y + h - 20], fill="#D9C9A3")
    d.ellipse([x + 24, y + 54, x + 78, y + 88], fill=RED)
    d.text((x + 30, y + 62), "SALE", font=F("LiberationSerif-Bold.ttf", 16), fill="white")
    for i in range(5):
        px = x + 118 + i * 38
        d.ellipse([px, y + h - 52, px + 12, y + h - 40], fill=INK)
        d.rectangle([px + 1, y + h - 40, px + 11, y + h - 20], fill=INK)
    d.rectangle([x, y + h - 18, x + w, y + h], fill=MAROON)
    d.text((x + 8, y + h - 16), "NEW YORK  ·  GIFT CARDS UP TO $300", font=f_msrc, fill="white")

# ================= 7. TIGA HERO =================
HEROES = [
    dict(code="EUR", num="01", beat="SUMMIT", status="CONFIRMED",
         title="EU budget summit collapses as four walk out",
         body="Leaders leave the seven-year budget talks in Brussels with no deal; the €45bn Ukraine loan is stuck.",
         why="WHY IT MATTERS — Without a budget, Ukraine funding, European defence and farm subsidies all hang in the balance.",
         src="PiQ Markets; Euronews", scene=scene_eu),
    dict(code="OCE", num="02", beat="ELECTION", status="CONFIRMED",
         title="Luxon coalition one seat short of a majority",
         body="New Zealand's final count gives Luxon's coalition 65 of 130 seats; the Opportunity Party becomes kingmaker.",
         why="WHY IT MATTERS — A minority government must be negotiated from scratch; the NZ dollar fell on the uncertainty.",
         src="Reuters; Daily Maverick", scene=scene_nz),
    dict(code="AME", num="03", beat="SHOPPING", status="ONGOING",
         title="Black Friday opens: stores, gift cards, short session",
         body="Walmart and Target open at 06:00; Apple gives gift cards up to $300; US markets close early at 13:00 ET.",
         why="WHY IT MATTERS — The biggest US shopping day is a barometer of consumer strength under new tariffs.",
         src="9to5Mac; TLDR Daily News", scene=scene_bf),
]

HX = [8, 342, 676]
HW = 328
HY = 254
for hi, hero in enumerate(HEROES):
    x = HX[hi]
    col = rcol(hero["code"])
    hero["scene"](x, HY, HW, 150)
    y = HY + 156
    kx = x
    kx += pill(kx, y, "%s %s / %s" % (hero["code"], hero["num"], hero["beat"]), col, "white", f_kick) + 5
    pill(kx, y, hero["status"], STATUS_COL[hero["status"]], "white", f_kick)
    y += 22
    y = draw_lines(x, y, wrap(hero["title"], f_htitle, HW)[:2], f_htitle, INK, 27)
    y += 2
    y = draw_lines(x, y, wrap(hero["body"], f_hbody, HW)[:2], f_hbody, INK, 14)
    y += 2
    y = draw_lines(x, y, wrap(hero["why"], f_hwhy, HW)[:2], f_hwhy, MAROON, 13)
    y += 2
    d.text((x, y), hero["src"], font=f_hsrc, fill=GREY)

# ================= 8. CERITA MENENGAH (04-11) =================
def scene_chart(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=TAN)
    bars = [("+2.2%", 0.95, "#2F855A"), ("+0.7%", 0.55, "#2F855A"),
            ("+0.4%", 0.40, "#2F855A"), ("-0.1%", 0.15, RED)]
    bw = w // 5
    for i, (lab, frac, col) in enumerate(bars):
        bx = x + 10 + i * bw
        bh = int((h - 16) * frac * 0.8)
        d.rectangle([bx, y + h - 16 - bh, bx + bw - 12, y + h - 16], fill=col)
    d.line([x + 6, y + h - 16, x + w - 6, y + h - 16], fill=INK, width=1)
    for i, (lab, frac, col) in enumerate(bars):
        bx = x + 10 + i * bw
        d.text((bx, y + h - 13), lab, font=f_msrc, fill=INK)

def scene_waves(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill="#DCE9F2")
    for yy in [y + 2, y + 13, y + 24]:
        for i in range(6):
            wx = x + 8 + i * 40
            d.arc([wx, yy, wx + 34, yy + 12], 180, 360, fill="#2B6CB0", width=3)

def mid_num(x, y, w, h, num, lab):
    d.rectangle([x, y, x + w, y + h], fill=TAN)
    nf = F("LiberationSerif-Bold.ttf", 24)
    d.text((x + (w - tw(num, nf)) / 2, y + 2), num, font=nf, fill=NAVY_D)
    d.text((x + (w - tw(lab, f_msrc)) / 2, y + h - 12), lab, font=f_msrc, fill=INK)

MIDS = [
    dict(code="EAS", num="04", beat="MARKETS", status="CONFIRMED",
         title="Asia rallies as KOSPI leads +2.2%",
         body="KOSPI 4,812.65; Nikkei +0.7% to 57,919.",
         src="AP; Al Jazeera", kind="scene", scene=scene_chart),
    dict(code="LAT", num="05", beat="WEATHER", status="ONGOING",
         title="Peru's abnormal waves close ~96 ports",
         body="Waves 2–3× normal; sea anomaly +6.22°C.",
         src="DHN Peru", kind="scene", scene=scene_waves),
    dict(code="WLD", num="06", beat="ENERGY", status="CONFIRMED",
         title="Brent $96.19, near a one-month high",
         body="Brent at $96.19 at 01:40 GMT after a near-$2 rise.",
         src="Reuters", kind="num", bignum="$96.19", lab="BRENT / BARREL"),
    dict(code="WLD", num="07", beat="MARKETS", status="CONFIRMED",
         title="Dollar heads for a third monthly gain",
         body="Dollar index 103.8, up 1.8% on safe-haven demand.",
         src="HK Business Wire", kind="num", bignum="103.8", lab="DOLLAR INDEX"),
    dict(code="EAS", num="08", beat="ECONOMY", status="CONFIRMED",
         title="Tokyo core inflation hits a 16-month high",
         body="November data backs a Bank of Japan hike next month.",
         src="Reuters", kind="text"),
    dict(code="EAS", num="09", beat="ECONOMY", status="CONFIRMED",
         title="Bank of Korea hikes rates, lifts growth outlook",
         body="The hike comes as chip stocks rebound and KOSPI rallies.",
         src="HK Business Wire", kind="text"),
    dict(code="MDE", num="10", beat="POLITICS", status="REPORTED",
         title="Iran accuses Zelenskyy of Kuwait 'false flag'",
         body="Tehran blames Kyiv for the drone attack on Kuwait.",
         src="Fox News", kind="text"),
    dict(code="AME", num="11", beat="SPORT", status="ONGOING",
         title="NFL Black Friday: Steelers host Broncos",
         body="Mason Rudolph starts at quarterback for Pittsburgh.",
         src="NFL", kind="text"),
]

MX = [8, 262, 516, 770]
MW = 246
MY = [554, 664]
for mi, mid in enumerate(MIDS):
    row, col_i = divmod(mi, 4)
    x, y0 = MX[col_i], MY[row]
    col = rcol(mid["code"])
    y = y0
    kx = x
    kx += pill(kx, y, "%s %s / %s" % (mid["code"], mid["num"], mid["beat"]), col, "white", f_mkick) + 4
    pill(kx, y, mid["status"], STATUS_COL[mid["status"]], "white", f_mkick)
    y += 22
    if mid["kind"] == "scene":
        mid["scene"](x, y, MW, 38)
        y += 42
    elif mid["kind"] == "num":
        mid_num(x, y, MW, 38, mid["bignum"], mid["lab"])
        y += 42
    else:
        y += 2
    y = draw_lines(x, y, wrap(mid["title"], f_mtitle, MW)[:2], f_mtitle, INK, 13)
    d.text((x, y), trunc(mid["body"], f_mbody, MW), font=f_mbody, fill=INK)
    y += 11
    d.text((x, y), mid["src"], font=f_msrc, fill=GREY)
    if col_i < 3:
        d.line([x + MW + 4, y0 + 2, x + MW + 4, y0 + 106], fill="#D8D2C4", width=1)

# ================= 9. DAFTAR "ALSO ON THE DAY" (12-37) =================
d.line([8, 780, W - 8, 780], fill=INK, width=1)
d.text((8, 784), "ALSO ON FRIDAY — 26 MORE STORIES, NUMBERED AND COLOUR-MATCHED BY REGION",
       font=f_sect, fill=INK)
LIST = [
    ("EUR", "12", "Berlin", "Mélenchon speaks to a cold reception", "Le Monde"),
    ("EUR", "13", "Nuremberg", "Christkindlesmarkt opens at 17:30", "Nuremberg.de"),
    ("EUR", "14", "Yerevan", "Armenia replaces Russian border guards", "PiQ Markets"),
    ("EUR", "15", "Warsaw", "Poland signs Palantir AI software deal", "PiQ Markets"),
    ("EUR", "16", "London", "Schroders warns pension rules burden providers", "PiQ Markets"),
    ("EUR", "17", "Madrid", "Spain heads for snap election on Sunday", "BBC"),
    ("OCE", "18", "Brisbane", "Queensland ambulance chief resigns", "7NEWS"),
    ("SEA", "19", "Singapore", "Singapore urges ASEAN to deepen integration", "ASEAN Coverage"),
    ("SEA", "20", "Jakarta", "SE Asian bourses join the regional rally", "Al Jazeera"),
    ("SAS", "21", "Guwahati", "India–NZ 2nd Test: NZ 77/1 at lunch", "PTI"),
    ("SAS", "22", "Doha", "Pakistan Shaheens meet Bangladesh A in semi", "Raj Global"),
    ("MDE", "23", "Lusail", "Qatar GP: FP1 16:30, FP2 20:00 local", "Visit Qatar"),
    ("AME", "24", "New York", "US markets open for a short session", "MarketLedger"),
    ("AFR", "25", "Accra", "Twifo Praso clash kills one; 100 police sent", "MyJoyOnline"),
    ("AFR", "26", "Abuja", "Nigeria clears pension arrears since 2013", "Punch"),
    ("AFR", "27", "Asaba", "PANDEF seeks probe into Delta killing", "Punch"),
    ("AFR", "28", "Lagos", "Lagos road crash: 6 burned dead, 12 hurt", "Vanguard"),
    ("AFR", "29", "Nairobi", "Two KWS officers guilty of abduction", "The Standard"),
    ("AFR", "30", "Luanda", "Marconi residents protest water, power cuts", "Hold On Angola"),
    ("AFR", "31", "Porto-Novo", "Benin CES seeks 2027 budget of 5.295bn FCFA", "La Nouvelle Tribune"),
    ("AFR", "32", "Bujumbura", "Burundi moves prison chiefs after scandal", "SOS Médias"),
    ("AFR", "33", "Praia", "Cabo Verde prosecutor case tests guarantees", "Notícias do Norte"),
    ("AFR", "34", "N'Djamena", "Chad women trained to protect children's rights", "Alwihda"),
    ("AFR", "35", "Abidjan", "Ivory Coast PM pushes cashew processing past 57%", "Linfodrome"),
    ("AFR", "36", "Kinshasa", "DR Congo PM opens Makutano Mining 2026", "Radio Okapi"),
    ("AFR", "37", "Maputo", "Mozambique–China debt deal saves $196.4m", "Club of Mozambique"),
]
LX = [8, 348, 688]
LW = 328
for li, (code, num, city, story, src) in enumerate(LIST):
    col_i, row_i = divmod(li, 9)
    x = LX[col_i]
    y = 802 + row_i * 12
    col = rcol(code)
    d.text((x, y), num, font=f_list_b, fill=col)
    tx = x + 18
    head = city + " — "
    d.text((tx, y), head, font=f_list_b, fill=INK)
    tx += tw(head, f_list_b)
    d.text((tx, y), trunc(story, f_list, x + LW - tx), font=f_list, fill=INK)

# ================= 10. BAWAH: PETA + DATE CHECK + HOW SURE =================
LAND = [
    (0, 27, 43),
    (1, 2, 14), (1, 15, 19), (1, 21, 26), (1, 27, 43),
    (2, 1, 14), (2, 15, 19), (2, 21, 26), (2, 27, 43),
    (3, 2, 13), (3, 21, 26), (3, 27, 42),
    (4, 3, 12), (4, 21, 25), (4, 27, 41),
    (5, 4, 11), (5, 21, 25), (5, 27, 40),
    (6, 5, 10), (6, 20, 28), (6, 29, 38),
    (7, 6, 9), (7, 20, 28), (7, 30, 37),
    (8, 6, 8), (8, 20, 27), (8, 30, 36),
    (9, 12, 17), (9, 20, 28), (9, 33, 35),
    (10, 12, 17), (10, 20, 27),
    (11, 12, 16), (11, 21, 26),
    (12, 12, 16), (12, 22, 25), (12, 36, 40),
    (13, 13, 15), (13, 22, 24), (13, 36, 40), (13, 42, 43),
    (14, 13, 15), (14, 37, 39), (14, 42, 43),
    (15, 13, 14), (15, 42, 43),
    (16, 13, 14),
]
MAP_X0, MAP_Y0, DS = 108, 931, 3
d.text((8, 916), "WHERE IT HAPPENED — the 11 pictured stories", font=f_sect, fill=INK)
for (r, c1, c2) in LAND:
    for c in range(c1, c2 + 1):
        cx = MAP_X0 + c * DS + 1
        cy = MAP_Y0 + r * DS + 1
        d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], fill="#B9B2A0")
PINS = [
    ("01", "EUR", 22, 3), ("02", "OCE", 43, 15), ("03", "AME", 13, 5),
    ("04", "EAS", 37, 5), ("05", "LAT", 13, 12), ("08", "EAS", 39, 5),
    ("09", "EAS", 38, 6), ("10", "MDE", 28, 5), ("11", "AME", 11, 6),
]
f_pin = F("LiberationSerif-Bold.ttf", 7)
for num, code, c, r in PINS:
    cx = MAP_X0 + c * DS + 1
    cy = MAP_Y0 + r * DS + 1
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=rcol(code), outline="white", width=1)
    d.text((cx - tw(num, f_pin) / 2, cy - 4), num, font=f_pin, fill="white")
d.text((8, 985), "01 Brussels · 02 Wellington · 03 New York · 04 Seoul · 05 Callao", font=f_mapleg, fill=INK)
d.text((8, 994), "06–07 Global · 08 Tokyo · 09 Seoul · 10 Tehran · 11 Pittsburgh", font=f_mapleg, fill=INK)

# DATE CHECK (kotak garis merah)
d.rectangle([348, 916, 688, 1010], outline=MAROON, width=2)
d.text((358, 922), "DATE CHECK", font=f_sect, fill=MAROON)
dc = ("Left out as other days' news: the Cairo fuel tanker fire (Wed 25 Nov) · "
      "Russia's Kyiv missile strikes (26 Nov) · the Kuwait drone strike (Thu 26 Nov — "
      "27 Nov was only Iran's denial) · UK migration figures (released 26 Nov) · "
      "Ebola in DR Congo passes 12,000 cases (26 Nov) · COP31 Antalya collapse (26 Nov). "
      "This page carries only Friday 27 November's own news.")
draw_lines(358, 940, wrap(dc, f_small, 320), f_small, INK, 11)

# HOW SURE + sumber
d.text((700, 916), "HOW SURE", font=f_sect, fill=INK)
hs = [
    ("OFFICIAL", "#2F855A", "an authority's own word"),
    ("CONFIRMED", "#2B6CB0", "two or more major outlets"),
    ("REPORTED", "#DD6B20", "one outlet so far"),
    ("CLAIM", "#C53030", "one side's account, unverified"),
    ("ONGOING", "#718096", "still happening"),
]
hy = 928
for name, col, desc in hs:
    d.text((700, hy), name, font=f_small_b, fill=col)
    d.text((700 + tw(name + "  ", f_small_b), hy), "— " + desc, font=f_small, fill=INK)
    hy += 10
hy += 4
srcs = ("Sources: Reuters, AP, AFP, BBC, Al Jazeera, Euronews, PiQ Markets, DHN Peru — "
        "every story first reported Fri 27 Nov 2026.")
draw_lines(700, hy, wrap(srcs, f_small, 316), f_small, INK, 11)

# ================= FOOTER =================
ft = "FRIDAY 27 NOVEMBER 2026  ·  37 STORIES  ·  DRAWN, NOT PHOTOGRAPHED"
d.text((8, 1014), ft, font=f_foot, fill=INK)
fr = "Sources are credited beside every story."
d.text((W - 8 - tw(fr, f_foot), 1014), fr, font=f_foot, fill=GREY)

# ================= SIMPAN (deterministik) =================
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out)
with open(out, "rb") as fh:
    data = fh.read()
print("entry.png", img.size, os.path.getsize(out), "bytes, sha256",
      hashlib.sha256(data).hexdigest())
