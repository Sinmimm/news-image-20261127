#!/usr/bin/env python3
"""compose_frontpage.py — builds entry.png for make.fun news-image-20261127.

Fresh code written in this session (29 Nov 2026). Draws a 1024x1024 front
page with PIL: 50 verified stories from Friday 27 November 2026
(4 heroes + 11 illustrated grid panels + 35 numbered briefs), 11 regions,
24 fields, UTC timeline, day-in-numbers strip, world map with pins,
DATE CHECK box and HOW SURE legend. Deterministic: no network, no random,
no clock; same input bytes -> same output bytes.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (247, 242, 231)
INK = (20, 33, 61)
NAVY = (16, 34, 64)
NAVY2 = (28, 52, 96)
RED = (179, 32, 44)
GOLD = (201, 162, 39)
GREY = (90, 90, 90)
LIGHTGREY = (120, 120, 120)
PANEL_BG = (255, 253, 247)
HAIR = (160, 150, 130)

REGION_COLORS = {
    "EUROPE": (31, 78, 121),
    "E. EUROPE": (46, 117, 182),
    "MIDDLE EAST": (197, 90, 17),
    "AFRICA": (84, 130, 53),
    "SOUTH ASIA": (160, 120, 0),
    "EAST ASIA": (192, 0, 0),
    "SE ASIA": (96, 150, 60),
    "OCEANIA": (47, 85, 151),
    "N. AMERICA": (112, 48, 160),
    "LATIN AMERICA": (0, 140, 190),
    "WORLD": (89, 89, 89),
}

TRUST_COLORS = {
    "OFFICIAL": (34, 110, 60),
    "REPORTED": (31, 78, 121),
    "ON RECORD": (112, 48, 160),
    "CLAIM": (197, 90, 17),
}

FD = "/usr/share/fonts/truetype/dejavu"
FL = "/usr/share/fonts/truetype/liberation"


def font(path, size):
    return ImageFont.truetype(path, size)


F_SERIF_B = lambda s: font(f"{FD}/DejaVuSerif-Bold.ttf", s)
F_SERIF = lambda s: font(f"{FD}/DejaVuSerif.ttf", s)
F_SERIF_I = lambda s: font(f"{FL}/LiberationSerif-Italic.ttf", s)
F_SANS = lambda s: font(f"{FD}/DejaVuSans.ttf", s)
F_SANS_B = lambda s: font(f"{FD}/DejaVuSans-Bold.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Wrap text into lines that fit max_w pixels."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, max_w, max_lines):
    """Wrap and hard-truncate to max_lines (adds ellipsis on last line)."""
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) <= max_lines:
        return lines
    out = lines[:max_lines]
    while out and draw.textlength(out[-1] + "…", font=fnt) > max_w:
        out[-1] = out[-1][:-1]
    out[-1] = out[-1].rstrip() + "…"
    return out


# ---------------------------------------------------------------- stories
# n, kind(hero/grid/brief), headline, deck, region, field, trust, source, badge
STORIES = [
    (1, "hero", "US says it stopped a blockade runner in the Gulf",
     "CENTCOM announced Friday: its strike disabled the Pacific Archer; the crew is safe.",
     "MIDDLE EAST", "War & security", "OFFICIAL", "US Central Command · AP", "SHIP DISABLED"),
    (2, "hero", "Beijing's vow lifts Chinese stocks to a two-year high",
     "The CSI 300 climbed 4.2% and Shanghai 3.7% as the State Council promised more support.",
     "EAST ASIA", "Markets", "OFFICIAL", "State Council via Xinhua · Reuters", "CSI 300 +4.2%"),
    (3, "hero", "Luxon's coalition misses a majority by a single seat",
     "Governing parties took 65 seats of 130; seven Opportunity MPs hold the balance.",
     "OCEANIA", "Elections", "OFFICIAL", "Electoral Commission · RNZ · BBC", "65 OF 130"),
    (4, "hero", "Russia sends 155 drones at Ukraine's rail and power grid",
     "Ukraine's air force says 110 were shot down; attacks hit 27 sites in nine regions.",
     "E. EUROPE", "War & security", "OFFICIAL", "Ukrainian Air Force · Ukrinform", "155 DRONES"),
    (5, "grid", "Israeli strike hits MSF clinic in Gaza, killing two staff",
     "MSF says the clinic was hit directly; Israel says the two dead were Hamas fighters.",
     "MIDDLE EAST", "War & security", "REPORTED", "MSF · Israeli military · BBC", "CLINIC STRUCK"),
    (6, "grid", "Bundestag approves a €556bn budget for 2027",
     "MPs voted 317–260; the plan borrows €210.4bn, behind only 2021.",
     "EUROPE", "Budget", "OFFICIAL", "Bundestag · Reuters · DW", "317–260"),
    (7, "grid", "New York stocks close out their strongest week in 19 months",
     "The S&P 500 gained 1.6% in a short Black Friday session as AI shares bounced back.",
     "N. AMERICA", "Markets", "REPORTED", "AP · Barron's", "S&P +1.60%"),
    (8, "grid", "France is officially in recession after GDP shrinks again",
     "The statistics office cut third-quarter growth to –0.2%; exports dropped 1.6%.",
     "EUROPE", "Economy", "OFFICIAL", "INSEE · Reuters", "Q3 –0.2%"),
    (9, "grid", "Kenya convicts Shakahola cult leader over 123 deaths",
     "A Mombasa court found Paul Mackenzie guilty on 123 manslaughter counts.",
     "AFRICA", "Justice", "OFFICIAL", "Mombasa court · BBC · Al Jazeera", "GUILTY"),
    (10, "grid", "New Delhi approves a parliament half as big again",
     "Lok Sabha seats would grow by half, and a third of them are reserved for women.",
     "SOUTH ASIA", "Politics", "REPORTED", "The Hindu · Reuters", "+50% SEATS"),
    (11, "grid", "Malinin sets a short-programme world record, 114.81",
     "The American topped Nathan Chen's old 113.97 at the NHK Trophy.",
     "EAST ASIA", "Sport", "OFFICIAL", "ISU · AP", "114.81"),
    (12, "grid", "Mexico lodges a formal protest over a US cartel tip line",
     "Sheinbaum: the relationship should be coordination, not subordination.",
     "LATIN AMERICA", "Diplomacy", "ON RECORD", "Mexican presidency · AP", "FORMAL PROTEST"),
    (13, "grid", "Quebec's secularism law mostly survives top-court test",
     "The Supreme Court left most of the religious-symbols ban for public staff in place.",
     "N. AMERICA", "Rights", "OFFICIAL", "Supreme Court of Canada · CBC", "UPHELD"),
    (14, "grid", "Tokyo prices rise 2.9% as the Nikkei climbs 2.11%",
     "Core inflation hit a 16-month high, keeping a December Bank of Japan rise in view.",
     "EAST ASIA", "Economy", "OFFICIAL", "Reuters · Yonhap", "NIKKEI +2.11%"),
    (15, "grid", "Hunger is set to worsen in 16 hotspots, the UN warns",
     "The FAO and WFP say famine could reach Sudan and South Sudan.",
     "WORLD", "Hunger", "OFFICIAL", "FAO · WFP · UN News", "16 HOTSPOTS"),
]

# briefs: n, headline, source
BRIEFS = [
    (16, "Serbia's students name a chemistry professor for president", "AP"),
    (17, "Rights group counts 14 dead in RSF raids in Darfur", "SHRO"),
    (18, "Seoul sends home six North Koreans from a drifting boat", "Reuters"),
    (19, "Ukraine floats a Black Sea ceasefire", "Al Jazeera"),
    (20, "UK benefits websites go offline after a cyber incident", "GOV.UK"),
    (21, "Kuwait calls in Iran's envoy after the deadly strike", "AFP"),
    (22, "NATO jets scrambled as drone alerts sound", "ERR"),
    (23, "Zelensky: Putin 'can't be a friend'", "BBC"),
    (24, "Spain wraps up campaigning before Sunday's vote", "Europe Says"),
    (25, "Adobe expects $12.9bn online on Black Friday", "Adobe"),
    (26, "Brent settles at $95.44, up 3.1% on the week", "WSJ"),
    (27, "Márquez to retire after eighth title", "MotoGP.com"),
    (28, "North Melbourne win AFLW three-peat, 44–18", "AFL"),
    (29, "Antonelli tops the times in Qatar practice", "Formula1.com"),
    (30, "Gold and silver bounce off 15-month lows", "WSJ"),
    (31, "European shares join the global rally", "Squawk"),
    (32, "Anthropic jumps 11%, above $83 IPO price", "Barron's"),
    (33, "Chip stocks lead Wall Street's rebound", "ETF.net"),
    (34, "Nifty slips 1.07% as Asia diverges", "The Edge"),
    (35, "Indonesia ends search for 14 missing miners", "AFP"),
    (36, "Leaders condemn Marseille fan violence", "Reuters"),
    (37, "Top court suspends Madurai temple trustees", "LawStreet"),
    (38, "El Niño floods kill 34 in Ecuador", "SNGR"),
    (39, "Measles deaths hit historic low, WHO says", "WHO"),
    (40, "WHO updates Ebola guidance as DRC passes 12,000 cases", "WHO"),
    (41, "Rights chief asks Costa Rica to let Albanese in", "CNN"),
    (42, "Virginia declares emergency after storm", "Gov. of Virginia"),
    (43, "Fourth cyclone may brew in Bay of Bengal", "IMD"),
    (44, "Kilauea pauses; next lava due 4–14 Dec", "USGS"),
    (45, "Magnitude 4.0 quake rattles the Aegean", "EMSC"),
    (46, "Uganda to withdraw its troops from Lubero", "UPDF"),
    (47, "Hunter trains back to normal", "Transport for NSW"),
    (48, "Chad takes over Central African bloc chair", "QNC News"),
    (49, "Magnitude 5.1 quake off Solomon Islands", "USGS"),
    (50, "Madras HC refuses to halt case against CM Vijay", "Live Law"),
]

# brief region/field (for the counts; must match STORIES regions/fields)
BRIEF_META = {
    16: ("EUROPE", "Politics"), 17: ("AFRICA", "War & security"),
    18: ("EAST ASIA", "Diplomacy"), 19: ("E. EUROPE", "Diplomacy"),
    20: ("EUROPE", "Cyber"), 21: ("MIDDLE EAST", "Diplomacy"),
    22: ("EUROPE", "Defence"), 23: ("E. EUROPE", "Diplomacy"),
    24: ("EUROPE", "Elections"), 25: ("N. AMERICA", "Retail"),
    26: ("WORLD", "Energy"), 27: ("EUROPE", "Motorsport"),
    28: ("OCEANIA", "Sport"), 29: ("MIDDLE EAST", "Motorsport"),
    30: ("WORLD", "Commodities"), 31: ("EUROPE", "Markets"),
    32: ("N. AMERICA", "Tech"), 33: ("N. AMERICA", "Tech"),
    34: ("SOUTH ASIA", "Markets"), 35: ("SE ASIA", "Disasters"),
    36: ("EUROPE", "Justice"), 37: ("SOUTH ASIA", "Courts"),
    38: ("LATIN AMERICA", "Disasters"), 39: ("WORLD", "Health"),
    40: ("AFRICA", "Health"), 41: ("LATIN AMERICA", "Rights"),
    42: ("N. AMERICA", "Weather"), 43: ("SOUTH ASIA", "Weather"),
    44: ("OCEANIA", "Science"), 45: ("EUROPE", "Disasters"),
    46: ("AFRICA", "Defence"), 47: ("OCEANIA", "Transport"),
    48: ("AFRICA", "Politics"), 49: ("OCEANIA", "Disasters"),
    50: ("SOUTH ASIA", "Courts"),
}

UTC_STRIP = [
    ("00:07", "Solomon quake M5.1"),
    ("02:44", "Aegean quake M4.0"),
    ("08:11", "DWP cyber incident"),
    ("13:00", "Bogor search ends"),
    ("13:57", "WHO Ebola update"),
    ("17:47", "Malinin record"),
]

NUMBERS = [
    ("155", "drones fired · 110 downed"),
    ("+4.2%", "CSI 300 in one day"),
    ("65 of 130", "NZ seats; 66 needed"),
    ("€556bn", "Germany 2027 budget"),
    ("16", "hotspots, up from 13"),
    ("114.81", "world-record score"),
    ("123", "Mackenzie verdict"),
]

DATE_CHECK = (
    "Left out, from an earlier day: SAP 10,000 job cuts — first reported Thu 26 Nov · "
    "Niger attack, 13 killed — Thu 26 Nov · Kuwait drone deaths — Thu 26 Nov · "
    "EU budget summit failure — Thu 26 Nov · US storm outages — Thu 26 Nov · "
    "UK budget — Thu 26 Nov · Europa League — Thu 26 Nov.   "
    "Not yet happened: Spain's vote Sun 29 Nov.   "
    "Unverified: IRGC claim of tankers hit by mines in Hormuz — no independent confirmation."
)

# pin positions (lon, lat) for stories 1-15 on the map
PINS = {
    1: (57, 25), 2: (121, 31), 3: (175, -41), 4: (30, 50), 5: (34, 31),
    6: (13, 52), 7: (-80, 38), 8: (2, 49), 9: (40, -4), 10: (77, 29),
    11: (140, 36), 12: (-99, 19), 13: (-76, 45), 14: (134, 31), 15: (30, 13),
}


def count_regions_fields():
    regions, fields = {}, {}
    for s in STORIES:
        regions[s[4]] = regions.get(s[4], 0) + 1
        fields[s[5]] = fields.get(s[5], 0) + 1
    for n, (r, f) in BRIEF_META.items():
        regions[r] = regions.get(r, 0) + 1
        fields[f] = fields.get(f, 0) + 1
    return regions, fields

# ---------------------------------------------------------------- illustrations
# Each draws a flat, specific scene into the box (x, y, w, h) of a panel.

def _sky(d, box, top, bottom):
    x, y, w, h = box
    for i in range(h):
        t = i / max(1, h - 1)
        r = int(top[0] + (bottom[0] - top[0]) * t)
        g = int(top[1] + (bottom[1] - top[1]) * t)
        b = int(top[2] + (bottom[2] - top[2]) * t)
        d.line([(x, y + i), (x + w, y + i)], fill=(r, g, b))


def ill_ship(d, box):
    x, y, w, h = box
    _sky(d, box, (245, 214, 170), (232, 170, 120))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(28, 80, 130))
    d.rectangle([x, y + h * 0.62, x + w, y + h * 0.66], fill=(90, 160, 200))
    # hull + containers
    d.polygon([(x + 8, y + h * 0.52), (x + w - 8, y + h * 0.52), (x + w - 22, y + h * 0.72),
               (x + 22, y + h * 0.72)], fill=(60, 60, 70))
    for i, c in enumerate([(179, 32, 44), (31, 78, 121), (201, 162, 39), (84, 130, 53)]):
        cx = x + 24 + i * 34
        d.rectangle([cx, y + h * 0.30, cx + 30, y + h * 0.50], fill=c)
    d.rectangle([x + w - 46, y + h * 0.28, x + w - 16, y + h * 0.50], fill=(240, 240, 235))
    # plane (drawn larger so it reads as a jet, not a speck)
    px, py = x + w - 96, y + 6
    d.polygon([(px, py + 6), (px + 40, py), (px + 46, py + 5), (px + 18, py + 11),
               (px + 6, py + 12)], fill=(40, 40, 50))
    d.polygon([(px + 14, py + 8), (px + 26, py + 8), (px + 22, py + 14),
               (px + 16, py + 14)], fill=(60, 60, 70))
    d.line([(px - 20, py + 16), (px + 10, py + 9)], fill=(255, 255, 255), width=2)


def ill_chart(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(16, 34, 64))
    # candlesticks rising
    base = y + h - 12
    vals = [0.18, 0.24, 0.22, 0.34, 0.30, 0.44, 0.40, 0.55, 0.50, 0.68, 0.62, 0.82]
    bw = w / len(vals)
    for i, v in enumerate(vals):
        cx = x + i * bw + bw * 0.5
        top = base - v * (h - 22)
        col = (60, 200, 90) if i % 2 == 0 else (30, 170, 70)
        d.rectangle([cx - 4, top, cx + 4, base - v * (h - 22) * 0.55], fill=col)
        d.line([(cx, top - 4), (cx, base)], fill=col, width=1)
    # arrow
    d.line([(x + 8, base - 8), (x + w - 14, y + 10)], fill=(255, 210, 60), width=3)
    d.polygon([(x + w - 14, y + 10), (x + w - 26, y + 10), (x + w - 14, y + 22)], fill=(255, 210, 60))


def ill_hemicycle(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(238, 236, 228))
    cx, cy = x + w * 0.5, y + h * 0.92
    import math
    # 130 seats in arcs: 65 coalition (blue) vs 65 others (red/grey)
    n = 0
    for ring in range(5):
        r = 14 + ring * 9
        cnt = 14 + ring * 6
        for i in range(cnt):
            ang = math.pi * (0.08 + 0.84 * i / max(1, cnt - 1))
            px = cx + r * 2.1 * math.cos(math.pi - ang)
            py = cy - r * math.sin(ang)
            col = (31, 78, 121) if n < 65 else ((179, 32, 44) if n < 72 else (120, 120, 120))
            d.ellipse([px - 2.5, py - 2.5, px + 2.5, py + 2.5], fill=col)
            n += 1
    d.rectangle([x + w * 0.5 - 1, y + 6, x + w * 0.5 + 1, y + h * 0.55], fill=(179, 32, 44))


def ill_drones(d, box):
    x, y, w, h = box
    _sky(d, box, (12, 18, 44), (40, 40, 80))
    for sx, sy in [(20, 8), (60, 14), (120, 6), (170, 12), (210, 8)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 220))
    # drones
    for dx, dy in [(30, 30), (90, 22), (150, 34), (200, 24)]:
        d.polygon([(x + dx, y + dy), (x + dx + 12, y + dy + 4), (x + dx, y + dy + 8)],
                  fill=(180, 180, 190))
        d.ellipse([x + dx + 3, y + dy - 2, x + dx + 9, y + dy + 2], fill=(220, 220, 220))
    # explosions
    for ex, ey, r in [(70, 46, 7), (170, 44, 9)]:
        d.ellipse([x + ex - r, y + ey - r, x + ex + r, y + ey + r], fill=(255, 160, 40))
        d.ellipse([x + ex - r // 2, y + ey - r // 2, x + ex + r // 2, y + ey + r // 2],
                  fill=(255, 220, 120))
    # ground + pylons
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(20, 20, 26))
    for px in [40, 130, 200]:
        d.line([(x + px, y + h - 8), (x + px, y + h - 30)], fill=(150, 150, 160), width=2)
        d.line([(x + px - 8, y + h - 30), (x + px + 8, y + h - 30)], fill=(150, 150, 160), width=2)


def ill_clinic(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 238))
    d.rectangle([x + 30, y + 22, x + w - 30, y + h - 6], fill=(250, 250, 245))
    d.polygon([(x + 24, y + 22), (x + w // 2, y + 6), (x + w - 24, y + 22)], fill=(179, 32, 44))
    d.rectangle([x + w // 2 - 14, y + 28, x + w // 2 + 14, y + h - 6], fill=(120, 170, 200))
    d.rectangle([x + 44, y + 34, x + 62, y + 48], fill=(140, 190, 220))
    d.rectangle([x + w - 62, y + 34, x + w - 44, y + 48], fill=(140, 190, 220))
    # MSF cross
    d.rectangle([x + w // 2 - 3, y + 12, x + w // 2 + 3, y + 22], fill=(255, 255, 255))
    d.rectangle([x + w // 2 - 8, y + 15, x + w // 2 + 8, y + 19], fill=(255, 255, 255))
    # rubble
    for rx, ry, rw in [(10, 52, 14), (30, 54, 10), (w - 40, 52, 12)]:
        d.polygon([(x + rx, y + ry), (x + rx + rw, y + ry), (x + rx + rw // 2, y + ry - 6)],
                  fill=(150, 140, 125))


def ill_bundestag(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(214, 226, 238))
    d.rectangle([x + 20, y + 30, x + w - 20, y + h - 4], fill=(232, 228, 214))
    # dome
    d.pieslice([x + w // 2 - 26, y + 2, x + w // 2 + 26, y + 34], 180, 360, fill=(90, 140, 170))
    d.rectangle([x + w // 2 - 2, y - 2, x + w // 2 + 2, y + 8], fill=(60, 60, 60))
    for i in range(6):
        cx = x + 34 + i * 30
        d.rectangle([cx, y + 38, cx + 8, y + h - 4], fill=(200, 194, 178))
    d.rectangle([x + 14, y + h - 8, x + w - 14, y + h - 4], fill=(120, 110, 90))
    d.text((x + w - 74, y + h - 22), "€556bn", font=F_SANS_B(13), fill=(31, 78, 121))


def ill_wallst(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(250, 244, 224))
    # NYSE pediment
    d.polygon([(x + 30, y + 18), (x + w // 2, y + 2), (x + w - 30, y + 18)], fill=(200, 190, 160))
    d.rectangle([x + 34, y + 18, x + w - 34, y + h - 4], fill=(232, 224, 200))
    for i in range(5):
        cx = x + 48 + i * 32
        d.rectangle([cx, y + 24, cx + 10, y + h - 4], fill=(180, 168, 132))
    # rising arrow
    d.line([(x + w - 90, y + h - 16), (x + w - 12, y + 8)], fill=(34, 139, 60), width=4)
    d.polygon([(x + w - 12, y + 8), (x + w - 26, y + 10), (x + w - 14, y + 22)], fill=(34, 139, 60))


def ill_eiffel(d, box):
    x, y, w, h = box
    _sky(d, box, (190, 210, 235), (240, 240, 235))
    cx = x + w * 0.42
    # tower: two legs, centre spine and cross-bars so it reads as a tower, not "A"
    d.line([(cx - 26, y + h - 4), (cx, y + 6)], fill=(90, 90, 100), width=3)
    d.line([(cx + 26, y + h - 4), (cx, y + 6)], fill=(90, 90, 100), width=3)
    d.line([(cx, y + 6), (cx, y + h - 40)], fill=(90, 90, 100), width=2)
    d.line([(cx - 18, y + h - 22), (cx + 18, y + h - 22)], fill=(90, 90, 100), width=3)
    d.line([(cx - 13, y + h - 31), (cx + 13, y + h - 31)], fill=(90, 90, 100), width=2)
    d.line([(cx - 10, y + h - 40), (cx + 10, y + h - 40)], fill=(90, 90, 100), width=2)
    # falling chart
    pts = [(x + w * 0.62, y + 10), (x + w * 0.72, y + 18), (x + w * 0.82, y + 16),
           (x + w * 0.92, y + 30)]
    d.line(pts, fill=(179, 32, 44), width=3)
    d.polygon([(x + w * 0.92, y + 30), (x + w * 0.92 - 10, y + 28), (x + w * 0.92 - 2, y + 38)],
              fill=(179, 32, 44))


def ill_court(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 210))
    d.rectangle([x + 40, y + 26, x + w - 40, y + h - 4], fill=(250, 248, 240))
    d.polygon([(x + 34, y + 26), (x + w // 2, y + 10), (x + w - 34, y + 26)], fill=(140, 120, 90))
    for i in range(4):
        cx = x + 52 + i * 36
        d.rectangle([cx, y + 32, cx + 8, y + h - 4], fill=(170, 155, 120))
    # gavel
    d.line([(x + w - 66, y + 12), (x + w - 30, y + 30)], fill=(120, 80, 40), width=4)
    d.rectangle([x + w - 34, y + 26, x + w - 18, y + 34], fill=(90, 60, 30))


def ill_parliament(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(240, 232, 214))
    # New Parliament House: triangular roof + columns
    d.polygon([(x + 20, y + 34), (x + w // 2, y + 12), (x + w - 20, y + 34)], fill=(150, 90, 60))
    d.rectangle([x + 24, y + 34, x + w - 24, y + h - 4], fill=(220, 205, 175))
    for i in range(6):
        cx = x + 36 + i * 28
        d.rectangle([cx, y + 40, cx + 8, y + h - 4], fill=(190, 170, 135))
    # seat bars +50%
    for i in range(10):
        col = (31, 78, 121) if i < 5 else (201, 162, 39)
        d.rectangle([x + w - 58 + (i % 5) * 10, y + 8 + (i // 5) * 8,
                     x + w - 50 + (i % 5) * 10, y + 14 + (i // 5) * 8], fill=col)


def ill_skater(d, box):
    x, y, w, h = box
    _sky(d, box, (180, 210, 240), (240, 248, 252))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(215, 230, 242))
    cx, cy = x + w * 0.5, y + h * 0.42
    # skater: head, body leaning, leg extended, arms
    d.ellipse([cx - 7, cy - 26, cx + 7, cy - 12], fill=(40, 40, 50))
    d.line([(cx, cy - 12), (cx - 6, cy + 8)], fill=(179, 32, 44), width=5)
    d.line([(cx - 6, cy + 8), (cx - 26, cy + 16)], fill=(40, 40, 50), width=4)
    d.line([(cx - 6, cy + 8), (cx + 14, cy + 20)], fill=(40, 40, 50), width=4)
    d.line([(cx - 2, cy - 6), (cx - 22, cy - 16)], fill=(179, 32, 44), width=3)
    d.line([(cx - 2, cy - 6), (cx + 18, cy - 14)], fill=(179, 32, 44), width=3)
    d.line([(cx - 26, cy + 16), (cx - 34, cy + 16)], fill=(180, 180, 190), width=2)


def ill_flags(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(238, 238, 230))
    # Mexico flag
    d.rectangle([x + 12, y + 12, x + 92, y + 44], fill=(0, 104, 71))
    d.rectangle([x + 38, y + 12, x + 66, y + 44], fill=(255, 255, 255))
    d.rectangle([x + 66, y + 12, x + 92, y + 44], fill=(206, 17, 38))
    d.ellipse([x + 46, y + 22, x + 58, y + 34], fill=(150, 110, 40))
    # US flag
    d.rectangle([x + w - 92, y + 12, x + w - 12, y + 44], fill=(179, 32, 44))
    for i in range(4):
        d.rectangle([x + w - 92, y + 12 + i * 8, x + w - 12, y + 16 + i * 8],
                    fill=(255, 255, 255))
    d.rectangle([x + w - 92, y + 12, x + w - 52, y + 28], fill=(31, 78, 121))
    # phone / tip line
    d.rounded_rectangle([x + w // 2 - 16, y + h - 26, x + w // 2 + 16, y + h - 4],
                        radius=4, fill=(40, 40, 50))
    d.rectangle([x + w // 2 - 10, y + h - 20, x + w // 2 + 10, y + h - 10], fill=(120, 220, 120))


def ill_canada(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(226, 236, 242))
    # Peace Tower
    d.rectangle([x + w // 2 - 12, y + 6, x + w // 2 + 12, y + h - 4], fill=(150, 140, 120))
    d.polygon([(x + w // 2 - 14, y + 6), (x + w // 2, y - 2), (x + w // 2 + 14, y + 6)],
              fill=(120, 110, 90))
    d.rectangle([x + 16, y + 34, x + w // 2 - 14, y + h - 4], fill=(180, 170, 145))
    d.rectangle([x + w // 2 + 14, y + 34, x + w - 16, y + h - 4], fill=(180, 170, 145))
    # scales (drawn larger, with pans, so they read as scales)
    bx = x + w - 56
    d.line([(bx, y + h - 36), (bx, y + h - 8)], fill=(60, 60, 60), width=3)
    d.line([(bx - 18, y + h - 32), (bx + 18, y + h - 32)], fill=(60, 60, 60), width=3)
    d.polygon([(bx - 18, y + h - 32), (bx - 12, y + h - 22), (bx - 24, y + h - 22)],
              fill=(90, 90, 90))
    d.polygon([(bx + 18, y + h - 32), (bx + 12, y + h - 22), (bx + 24, y + h - 22)],
              fill=(90, 90, 90))


def ill_tokyo(d, box):
    x, y, w, h = box
    _sky(d, box, (250, 230, 200), (240, 240, 235))
    # skyline
    for bx, bh, c in [(10, 26, (90, 90, 110)), (36, 36, (120, 120, 130)),
                      (64, 22, (90, 90, 110)), (150, 30, (120, 120, 130)),
                      (178, 40, (90, 90, 110)), (206, 24, (120, 120, 130))]:
        d.rectangle([x + bx, y + h - 6 - bh, x + bx + 22, y + h - 6], fill=c)
    # rising line
    pts = [(x + 12, y + h - 20), (x + 60, y + h - 30), (x + 110, y + h - 26),
           (x + 160, y + 18), (x + w - 12, y + 8)]
    d.line(pts, fill=(34, 139, 60), width=3)
    d.polygon([(x + w - 12, y + 8), (x + w - 24, y + 8), (x + w - 12, y + 20)], fill=(34, 139, 60))
    # torii
    d.line([(x + w - 46, y + 12), (x + w - 46, y + 34)], fill=(179, 32, 44), width=3)
    d.line([(x + w - 22, y + 12), (x + w - 22, y + 34)], fill=(179, 32, 44), width=3)
    d.line([(x + w - 52, y + 10), (x + w - 16, y + 10)], fill=(179, 32, 44), width=3)


def ill_hunger(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    # globe
    cx, cy, r = x + w * 0.32, y + h * 0.45, 22
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(90, 160, 200))
    d.ellipse([cx - 12, cy - 8, cx + 2, cy + 4], fill=(120, 180, 90))
    d.ellipse([cx + 4, cy + 6, cx + 16, cy + 16], fill=(120, 180, 90))
    # bowl
    d.polygon([(x + w * 0.60, y + h * 0.62), (x + w * 0.94, y + h * 0.62),
               (x + w * 0.88, y + h * 0.88), (x + w * 0.66, y + h * 0.88)], fill=(150, 90, 50))
    for gx in range(5):
        d.ellipse([x + w * 0.63 + gx * 12, y + h * 0.52, x + w * 0.71 + gx * 12, y + h * 0.62],
                  fill=(220, 190, 90))
    d.text((x + w * 0.60, y + 4), "16", font=F_SANS_B(18), fill=(179, 32, 44))


ILLUSTRATIONS = {
    1: ill_ship, 2: ill_chart, 3: ill_hemicycle, 4: ill_drones, 5: ill_clinic,
    6: ill_bundestag, 7: ill_wallst, 8: ill_eiffel, 9: ill_court, 10: ill_parliament,
    11: ill_skater, 12: ill_flags, 13: ill_canada, 14: ill_tokyo, 15: ill_hunger,
}

# ---------------------------------------------------------------- world map
CONTINENTS = {
    "NA": [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 73),
           (-65, 60), (-55, 52), (-60, 47), (-70, 44), (-75, 39), (-80, 32), (-85, 29),
           (-90, 21), (-97, 16), (-105, 20), (-110, 23), (-120, 34), (-125, 40),
           (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    "SA": [(-80, 9), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3), (-35, -8),
           (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -52), (-73, -50),
           (-72, -37), (-70, -20), (-80, -5), (-81, 0)],
    "EU": [(-10, 36), (-9, 43), (-2, 44), (0, 46), (3, 43), (7, 44), (12, 44), (18, 40),
           (20, 40), (23, 36), (26, 38), (30, 36), (28, 41), (23, 40), (19, 42), (12, 45),
           (8, 47), (5, 50), (2, 51), (-2, 50), (-5, 48), (-10, 52), (-8, 55), (-5, 58),
           (-3, 58), (5, 58), (5, 60), (10, 59), (10, 62), (18, 69), (25, 71), (30, 70),
           (32, 68), (28, 65), (24, 60), (21, 55), (18, 54), (14, 54), (8, 55), (8, 57)],
    "AF": [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (35, 28),
           (37, 22), (40, 15), (43, 11), (48, 11), (51, 10), (46, 0), (40, -10),
           (35, -18), (32, -26), (28, -33), (20, -35), (17, -32), (14, -22),
           (12, -10), (9, 4), (4, 6), (-8, 4), (-13, 8), (-17, 15), (-17, 20),
           (-15, 27), (-10, 31)],
    "AS": [(32, 68), (40, 68), (50, 69), (60, 69), (70, 72), (80, 73), (90, 75), (100, 76),
           (110, 76), (120, 73), (130, 72), (140, 72), (150, 70), (160, 69), (170, 66),
           (178, 65), (170, 60), (162, 56), (158, 52), (150, 59), (142, 50), (140, 45),
           (135, 43), (130, 42), (127, 40), (122, 38), (120, 32), (115, 28), (110, 20),
           (108, 18), (105, 10), (103, 8), (100, 13), (98, 10), (95, 16), (92, 21),
           (90, 22), (88, 22), (85, 19), (80, 13), (77, 8), (75, 10), (72, 20),
           (70, 23), (66, 25), (62, 25), (58, 26), (55, 26), (52, 26), (50, 29),
           (48, 30), (44, 29), (42, 27), (40, 21), (39, 21), (36, 24), (35, 28),
           (34, 31), (32, 31), (30, 36), (28, 36), (26, 38), (23, 36), (30, 41),
           (35, 44), (38, 47), (40, 50), (42, 55), (45, 58), (48, 60), (52, 62),
           (55, 64), (58, 66)],
    "AU": [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33), (129, -32),
           (132, -32), (135, -35), (137, -35), (140, -38), (145, -38), (150, -37),
           (153, -32), (153, -27), (150, -22), (146, -19), (142, -11), (142, -15),
           (136, -15), (135, -12), (132, -11), (130, -13), (126, -14), (122, -17),
           (118, -20)],
    "NZ": [(167, -45), (170, -43), (174, -41), (178, -38), (176, -36), (173, -35),
           (170, -41), (167, -46)],
    "UK": [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51), (-2, 51)],
    "JP": [(130, 31), (132, 33), (134, 34), (137, 35), (139, 35), (141, 38), (141, 41),
           (143, 43), (145, 44), (141, 45), (140, 40), (139, 37), (136, 34), (133, 34)],
    "MG": [(44, -16), (47, -15), (50, -16), (50, -22), (47, -25), (44, -22), (43, -18)],
}
LAND = (198, 205, 170)


# display offsets (px) for crowded pins: the circle is drawn at the offset
# position with a hairline back to its true location, so no two pins touch.
PIN_DISPLAY_OFFSET = {
    2: (-16, 12), 3: (-22, -6), 6: (10, -14), 7: (-18, 6), 11: (0, -18),
    13: (14, -16), 14: (14, 12),
}


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 238, 244))
    def px(lon, lat):
        return (x + (lon + 180) / 360.0 * w, y + (75 - lat) / 130.0 * h)
    for poly in CONTINENTS.values():
        d.polygon([px(lon, lat) for lon, lat in poly], fill=LAND,
                  outline=(150, 160, 140))
    # pins 1-15
    for n, (lon, lat) in PINS.items():
        px_, py_ = px(lon, lat)
        dx, dy = PIN_DISPLAY_OFFSET.get(n, (0, 0))
        cx, cy = px_ + dx, py_ + dy
        if (dx, dy) != (0, 0):
            d.line([(px_, py_), (cx, cy)], fill=(120, 120, 120), width=1)
            d.ellipse([px_ - 2, py_ - 2, px_ + 2, py_ + 2], fill=(120, 120, 120))
        r = 7
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
                  outline=(255, 255, 255), width=1)
        t = str(n)
        tw = d.textlength(t, font=F_SANS_B(8))
        d.text((cx - tw / 2, cy - 5), t, font=F_SANS_B(8), fill=(255, 255, 255))

# ---------------------------------------------------------------- layout

def draw_top_strip(d):
    d.rectangle([0, 0, W, 18], fill=NAVY)
    d.text((8, 4), "ONE DAY, THE WHOLE WORLD", font=F_SANS_B(10), fill=GOLD)
    right = "50 STORIES · 11 REGIONS · 24 FIELDS · EVERY ONE FROM FRIDAY 27 NOVEMBER 2026"
    tw = d.textlength(right, font=F_SANS_B(10))
    d.text((W - 8 - tw, 4), right, font=F_SANS_B(10), fill=(255, 255, 255))


def draw_masthead(d):
    t = "Friday 27 November 2026"
    f = F_SERIF_B(48)
    tw = d.textlength(t, font=f)
    d.text(((W - tw) / 2, 20), t, font=f, fill=INK)
    sub = ("Gulf blockade runner stopped · China stocks jump on Beijing's vow · "
           "Luxon one seat short")
    f2 = F_SERIF_I(17)
    tw2 = d.textlength(sub, font=f2)
    d.text(((W - tw2) / 2, 68), sub, font=f2, fill=RED)


def draw_region_bar(d, regions):
    y0, h = 88, 18
    order = ["EUROPE", "E. EUROPE", "MIDDLE EAST", "AFRICA", "SOUTH ASIA",
             "EAST ASIA", "SE ASIA", "OCEANIA", "N. AMERICA", "LATIN AMERICA", "WORLD"]
    cell = (W - 16) / len(order)
    x = 8
    for r in order:
        label = f"{r} {regions.get(r, 0)}"
        f = F_SANS_B(9)
        tw = d.textlength(label, font=f)
        d.rounded_rectangle([x, y0, x + cell - 4, y0 + h], radius=3, fill=REGION_COLORS[r])
        d.text((x + (cell - 4 - tw) / 2, y0 + 4), label, font=f, fill=(255, 255, 255))
        x += cell


def draw_field_strip(d, fields):
    y0 = 108
    items = sorted(fields.items(), key=lambda kv: (-kv[1], kv[0]))
    d.text((8, y0 + 10), "BY FIELD", font=F_SANS_B(9), fill=NAVY)
    x0, w_avail = 86, W - 8 - 86
    cell = w_avail / 12
    for row in range(2):
        y = y0 + row * 16
        for i in range(12):
            name, cnt = items[row * 12 + i]
            label = f"{name} {cnt}"
            f = F_SANS(9)
            d.text((x0 + i * cell + 2, y + 3), label, font=f, fill=INK)
        if row == 0:
            d.line([(8, y + 15), (W - 8, y + 15)], fill=(210, 200, 180), width=1)


def draw_utc_strip(d):
    y0, h = 142, 16
    d.rectangle([0, y0, W, y0 + h], fill=NAVY)
    d.text((8, y0 + 3), "FRIDAY IN UTC", font=F_SANS_B(9), fill=GOLD)
    x = 118
    cell = (W - 8 - x) / len(UTC_STRIP)
    for hh, label in UTC_STRIP:
        d.text((x, y0 + 3), hh, font=F_SANS_B(9), fill=GOLD)
        d.text((x + 34, y0 + 3), label, font=F_SANS(9), fill=(255, 255, 255))
        x += cell


def draw_numbers_strip(d):
    y0, h = 308, 34
    d.rectangle([0, y0, W, y0 + h], fill=NAVY)
    d.text((8, y0 + 11), "THE DAY IN NUMBERS", font=F_SANS_B(10), fill=GOLD)
    x = 150
    cell = (W - 8 - x) / len(NUMBERS)
    for num, label in NUMBERS:
        d.text((x, y0 + 3), num, font=F_SANS_B(13), fill=(255, 255, 255))
        d.text((x, y0 + 19), label, font=F_SANS(8), fill=(200, 210, 230))
        x += cell


def draw_panel(d, x, y, w, h, story):
    n, kind, headline, deck, region, field, trust, source, badge = story
    ill_h = 56 if kind == "hero" else 50
    d.rectangle([x, y, x + w, y + h], fill=PANEL_BG, outline=HAIR, width=1)
    # illustration
    ILLUSTRATIONS[n](d, (x + 1, y + 1, w - 2, ill_h))
    # number badge (top-left of illustration)
    r = 9
    cx, cy = x + 12, y + 12
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=(255, 255, 255), width=1)
    t = str(n)
    tw = d.textlength(t, font=F_SANS_B(10))
    d.text((cx - tw / 2, cy - 7), t, font=F_SANS_B(10), fill=(255, 255, 255))
    # badge pill (top-right of illustration)
    bf = F_SANS_B(8)
    btw = d.textlength(badge, font=bf)
    bx1 = x + w - btw - 14
    d.rounded_rectangle([bx1, y + 4, x + w - 4, y + 17], radius=3, fill=NAVY)
    d.text((bx1 + 5, y + 6), badge, font=bf, fill=(255, 255, 255))
    # kicker + trust
    ty = y + ill_h + 4
    d.text((x + 5, ty), f"{region} · {field.upper()}", font=F_SANS_B(9),
           fill=REGION_COLORS[region])
    tf = F_SANS_B(8)
    ttw = d.textlength(trust, font=tf)
    d.rounded_rectangle([x + w - ttw - 12, ty, x + w - 4, ty + 12], radius=3,
                        fill=TRUST_COLORS[trust])
    d.text((x + w - ttw - 7, ty + 2), trust, font=tf, fill=(255, 255, 255))
    # headline + deck + source
    tx = x + 5
    tw_text = w - 10
    hy = ty + 14
    hf = F_SANS_B(13 if kind == "hero" else 12)
    for i, ln in enumerate(fit_lines(d, headline, hf, tw_text, 2)):
        d.text((tx, hy + i * 15), ln, font=hf, fill=INK)
    dy = hy + 30
    df = F_SANS(10)
    for i, ln in enumerate(fit_lines(d, deck, df, tw_text, 2)):
        d.text((tx, dy + i * 12), ln, font=df, fill=(50, 50, 50))
    sy = y + h - 12
    src = source if d.textlength(source, font=F_SANS(8)) <= tw_text else source
    d.text((tx, sy), src, font=F_SANS(8), fill=LIGHTGREY)


def draw_briefs_map(d):
    y0, y1 = 758, 976
    d.text((8, y0), "ALSO ON FRIDAY 27 NOVEMBER — 35 MORE STORIES",
           font=F_SANS_B(10), fill=INK)
    d.line([(8, y0 + 13), (656, y0 + 13)], fill=HAIR, width=1)
    # two columns of briefs, left 648px
    col_w = 322
    rows = 18
    row_h = (y1 - (y0 + 16)) / rows
    for idx, (n, head, src) in enumerate(BRIEFS):
        col = idx // rows
        row = idx % rows
        bx = 8 + col * (col_w + 4)
        by = y0 + 16 + row * row_h
        d.text((bx, by), str(n), font=F_SANS_B(9), fill=RED)
        nw = d.textlength(str(n), font=F_SANS_B(9))
        d.text((bx + nw + 4, by), head, font=F_SANS(9), fill=INK)
        hw = d.textlength(head, font=F_SANS(9))
        d.text((bx + nw + 4 + hw + 4, by), "· " + src, font=F_SANS(8), fill=LIGHTGREY)
    # map, right side
    mx, mw = 664, W - 8 - 664
    d.text((mx, y0), "WHERE IT HAPPENED", font=F_SANS_B(10), fill=INK)
    d.text((mx + 150, y0 + 1), "pins = pictured stories", font=F_SANS(8), fill=GREY)
    d.line([(mx, y0 + 13), (W - 8, y0 + 13)], fill=HAIR, width=1)
    draw_map(d, mx, y0 + 16, mw, y1 - (y0 + 16))


def draw_date_check(d):
    y0, h = 978, 20
    d.rectangle([8, y0, W - 8, y0 + h], outline=RED, width=1)
    d.rectangle([8, y0, 92, y0 + h], fill=RED)
    d.text((13, y0 + 6), "DATE CHECK", font=F_SANS_B(9), fill=(255, 255, 255))
    lines = fit_lines(d, DATE_CHECK, F_SANS(8), W - 8 - 100, 2)
    for i, ln in enumerate(lines):
        d.text((98, y0 + 1 + i * 9), ln, font=F_SANS(8), fill=INK)


def draw_footer(d):
    y0 = 1000
    # line 1: HOW SURE legend with coloured words
    x = 8
    segs = [
        ("HOW SURE: ", F_SANS_B(8), INK),
        ("OFFICIAL", F_SANS_B(8), TRUST_COLORS["OFFICIAL"]),
        (" = the authority's own words or figures · ", F_SANS(8), INK),
        ("REPORTED", F_SANS_B(8), TRUST_COLORS["REPORTED"]),
        (" = carried by named outlets · ", F_SANS(8), INK),
        ("ON RECORD", F_SANS_B(8), TRUST_COLORS["ON RECORD"]),
        (" = quoted from a named person · ", F_SANS(8), INK),
        ("CLAIM", F_SANS_B(8), TRUST_COLORS["CLAIM"]),
        (" = one side's word, not verified", F_SANS(8), INK),
    ]
    for txt, f, col in segs:
        d.text((x, y0), txt, font=f, fill=col)
        x += d.textlength(txt, font=f)
    d.text((8, y0 + 11),
           "Sources (27 Nov reports): Reuters, AP, AFP, BBC, Al Jazeera, FAO/WFP, WHO, INSEE, GOV.UK, USGS. "
           "All 50 stories: Fri 27 Nov 2026, UTC. Drawn scenes, not photos.",
           font=F_SANS(8), fill=GREY)


def build():
    regions, fields = count_regions_fields()
    assert sum(regions.values()) == 50, regions
    assert sum(fields.values()) == 50, fields
    assert len(regions) == 11, regions
    assert len(fields) == 24, fields
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_top_strip(d)
    draw_masthead(d)
    draw_region_bar(d, regions)
    draw_field_strip(d, fields)
    draw_utc_strip(d)
    # heroes: 4 panels
    xs4 = [8, 261, 514, 767]
    ws4 = [247, 247, 247, 249]
    for s, x, w in zip(STORIES[0:4], xs4, ws4):
        draw_panel(d, x, 160, w, 146, s)
    draw_numbers_strip(d)
    # grid rows A (5-8), B (9-12)
    for row, stories in enumerate([STORIES[4:8], STORIES[8:12]]):
        y = 344 + row * 138
        for s, x, w in zip(stories, xs4, ws4):
            draw_panel(d, x, y, w, 136, s)
    # grid row C (13-15): 3 wider panels
    xs3 = [8, 346, 684]
    for s, x in zip(STORIES[12:15], xs3):
        draw_panel(d, x, 620, 332, 136, s)
    draw_briefs_map(d)
    draw_date_check(d)
    draw_footer(d)
    img.save(OUT, format="PNG", optimize=True)
    return regions, fields


if __name__ == "__main__":
    regions, fields = build()
    print("regions:", dict(sorted(regions.items())))
    print("fields:", dict(sorted(fields.items())))
    print("saved:", OUT)
