#!/usr/bin/env python3
"""Front page builder for make.fun news-image-20261127 — fresh build, 29 Nov 2026.

Draws one 1024x1024 newspaper front page summing up Friday 27 November 2026:
50 verified stories (4 heroes with a "why it matters" line, 11 illustrated grid
panels, 35 numbered briefs), 11 regions, 24 fields, a UTC timeline, a
day-in-numbers strip, a world map with leader-line pins, a DATE CHECK box and a
trust legend. Everything is drawn with Pillow from data in this file — no photos,
no downloads, no network, no randomness, no clock — so two runs produce
byte-identical PNGs. Run: python3 compose_frontpage.py
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

PAGE_W, PAGE_H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(HERE, "entry.png")

# ---- palette ---------------------------------------------------------------
PAPER = (247, 242, 231)
CARD = (255, 253, 247)
INK = (20, 33, 61)
NAVY = (16, 34, 64)
NAVY_SOFT = (28, 52, 96)
CRIMSON = (179, 32, 44)
GOLD = (201, 162, 39)
MUTED = (90, 90, 90)
FAINT = (120, 120, 120)
RULE = (160, 150, 130)
BODY = (50, 50, 50)

REGION_FILL = {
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

TRUST_FILL = {
    "OFFICIAL": (34, 110, 60),
    "REPORTED": (31, 78, 121),
    "ON RECORD": (112, 48, 160),
    "CLAIM": (197, 90, 17),
}

_DEJAVU = "/usr/share/fonts/truetype/dejavu"
_LIBER = "/usr/share/fonts/truetype/liberation"


def _load(path, size):
    return ImageFont.truetype(path, size)


def serif_b(size):
    return _load(f"{_DEJAVU}/DejaVuSerif-Bold.ttf", size)


def serif(size):
    return _load(f"{_DEJAVU}/DejaVuSerif.ttf", size)


def serif_i(size):
    return _load(f"{_LIBER}/LiberationSerif-Italic.ttf", size)


def sans(size):
    return _load(f"{_DEJAVU}/DejaVuSans.ttf", size)


def sans_b(size):
    return _load(f"{_DEJAVU}/DejaVuSans-Bold.ttf", size)


# ---- text helpers ----------------------------------------------------------
def wrap_text(d, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def clamp_text(d, text, fnt, max_w, max_lines):
    lines = wrap_text(d, text, fnt, max_w)
    if len(lines) <= max_lines:
        return lines
    out = lines[:max_lines]
    while out and d.textlength(out[-1] + "…", font=fnt) > max_w:
        out[-1] = out[-1][:-1]
    out[-1] = out[-1].rstrip() + "…"
    return out


# ---- stories: the 15 illustrated panels -----------------------------------
# why: one-line "why it matters" shown under the deck on heroes only.
PANELS = [
    dict(n=1, kind="hero",
         head="US says it stopped a blockade runner in the Gulf",
         deck="CENTCOM announced Friday: its strike disabled the Pacific Archer; the crew is safe.",
         why="Why it matters: the blockade, enforced ship by ship.",
         region="MIDDLE EAST", field="War & security", trust="OFFICIAL",
         src="US Central Command · AP", tag="SHIP DISABLED"),
    dict(n=2, kind="hero",
         head="Beijing's vow lifts Chinese stocks to a two-year high",
         deck="The CSI 300 climbed 4.2% and Shanghai 3.7% as the State Council promised more support.",
         why="Why it matters: state money is now behind the rally.",
         region="EAST ASIA", field="Markets", trust="OFFICIAL",
         src="State Council via Xinhua · Reuters", tag="CSI 300 +4.2%"),
    dict(n=3, kind="hero",
         head="Luxon's coalition misses a majority by a single seat",
         deck="Governing parties took 65 seats of 130; seven Opportunity MPs hold the balance.",
         why="Why it matters: seven newcomers now pick the government.",
         region="OCEANIA", field="Elections", trust="OFFICIAL",
         src="Electoral Commission · RNZ · BBC", tag="65 OF 130"),
    dict(n=4, kind="hero",
         head="Russia sends 155 drones at Ukraine's rail and power grid",
         deck="Ukraine's air force says 110 were shot down; attacks hit 27 sites in nine regions.",
         why="Why it matters: the grid is the target, night after night.",
         region="E. EUROPE", field="War & security", trust="OFFICIAL",
         src="Ukrainian Air Force · Ukrinform", tag="155 DRONES"),
    dict(n=5, kind="grid",
         head="Israeli strike hits MSF clinic in Gaza, killing two staff",
         deck="MSF says the clinic was hit directly; Israel says the two dead were Hamas fighters.",
         region="MIDDLE EAST", field="War & security", trust="REPORTED",
         src="MSF · Israeli military · BBC", tag="CLINIC STRUCK"),
    dict(n=6, kind="grid",
         head="Bundestag approves a €556bn budget for 2027",
         deck="MPs voted 317–260; the plan borrows €210.4bn, behind only 2021.",
         region="EUROPE", field="Budget", trust="OFFICIAL",
         src="Bundestag · Reuters · DW", tag="317–260"),
    dict(n=7, kind="grid",
         head="New York stocks close out their strongest week in 19 months",
         deck="The S&P 500 gained 1.6% in a short Black Friday session as AI shares bounced back.",
         region="N. AMERICA", field="Markets", trust="REPORTED",
         src="AP · Barron's", tag="S&P +1.60%"),
    dict(n=8, kind="grid",
         head="France is officially in recession after GDP shrinks again",
         deck="The statistics office cut third-quarter growth to –0.2%; exports dropped 1.6%.",
         region="EUROPE", field="Economy", trust="OFFICIAL",
         src="INSEE · Reuters", tag="Q3 –0.2%"),
    dict(n=9, kind="grid",
         head="Kenya convicts Shakahola cult leader over 123 deaths",
         deck="A Mombasa court found Paul Mackenzie guilty on 123 manslaughter counts.",
         region="AFRICA", field="Justice", trust="OFFICIAL",
         src="Mombasa court · BBC · Al Jazeera", tag="GUILTY"),
    dict(n=10, kind="grid",
         head="New Delhi approves a parliament half as big again",
         deck="Lok Sabha seats would grow by half, and a third of them are reserved for women.",
         region="SOUTH ASIA", field="Politics", trust="REPORTED",
         src="The Hindu · Reuters", tag="+50% SEATS"),
    dict(n=11, kind="grid",
         head="Malinin sets a short-programme world record, 114.81",
         deck="The American topped Nathan Chen's old 113.97 at the NHK Trophy.",
         region="EAST ASIA", field="Sport", trust="OFFICIAL",
         src="ISU · AP", tag="114.81"),
    dict(n=12, kind="grid",
         head="Mexico lodges a formal protest over a US cartel tip line",
         deck="Sheinbaum: the relationship should be coordination, not subordination.",
         region="LATIN AMERICA", field="Diplomacy", trust="ON RECORD",
         src="Mexican presidency · AP", tag="FORMAL PROTEST"),
    dict(n=13, kind="grid",
         head="Quebec's secularism law mostly survives top-court test",
         deck="The Supreme Court left most of the religious-symbols ban for public staff in place.",
         region="N. AMERICA", field="Rights", trust="OFFICIAL",
         src="Supreme Court of Canada · CBC", tag="UPHELD"),
    dict(n=14, kind="grid",
         head="Tokyo prices rise 2.9% as the Nikkei climbs 2.11%",
         deck="Core inflation hit a 16-month high, keeping a December Bank of Japan rise in view.",
         region="EAST ASIA", field="Economy", trust="OFFICIAL",
         src="Reuters · Yonhap", tag="NIKKEI +2.11%"),
    dict(n=15, kind="grid",
         head="Hunger is set to worsen in 16 hotspots, the UN warns",
         deck="The FAO and WFP say famine could reach Sudan and South Sudan.",
         region="WORLD", field="Hunger", trust="OFFICIAL",
         src="FAO · WFP · UN News", tag="16 HOTSPOTS"),
]

# ---- briefs 16-50 ----------------------------------------------------------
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

UTC_EVENTS = [
    ("00:07", "Solomon quake M5.1"),
    ("02:44", "Aegean quake M4.0"),
    ("08:11", "DWP cyber incident"),
    ("13:00", "Bogor search ends"),
    ("13:57", "WHO Ebola update"),
    ("17:47", "Malinin record"),
]

DAY_NUMBERS = [
    ("155", "drones fired · 110 downed"),
    ("+4.2%", "CSI 300 in one day"),
    ("65 of 130", "NZ seats; 66 needed"),
    ("€556bn", "Germany 2027 budget"),
    ("16", "hotspots, up from 13"),
    ("114.81", "world-record score"),
    ("123", "Mackenzie verdict"),
]

DATE_CHECK = (
    "Set aside — reported on an earlier day: SAP 10,000 job cuts — first reported Thu 26 Nov · "
    "Niger attack, 13 killed — Thu 26 Nov · Kuwait drone deaths — Thu 26 Nov · "
    "EU budget summit failure — Thu 26 Nov · US storm outages — Thu 26 Nov · "
    "UK budget — Thu 26 Nov · Europa League — Thu 26 Nov.   "
    "Not yet happened: Spain's vote Sun 29 Nov.   "
    "Unverified: IRGC claim of tankers hit by mines in Hormuz — no independent confirmation."
)


def tally_regions_fields():
    regions, fields = {}, {}
    for p in PANELS:
        regions[p["region"]] = regions.get(p["region"], 0) + 1
        fields[p["field"]] = fields.get(p["field"], 0) + 1
    for n, (r, f) in BRIEF_META.items():
        regions[r] = regions.get(r, 0) + 1
        fields[f] = fields.get(f, 0) + 1
    return regions, fields


# ---- world map: coarse hand-drawn outlines (lon, lat) ----------------------
# Simplified shapes on purpose — the map is a small locator, not an atlas.
LAND_FILL = (198, 205, 170)
LAND_EDGE = (150, 160, 140)

CONTINENTS = {
    "NA": [(-166, 66), (-150, 70), (-130, 71), (-112, 68), (-96, 68), (-84, 66),
           (-78, 71), (-64, 60), (-56, 50), (-64, 45), (-74, 40), (-80, 32),
           (-84, 30), (-90, 21), (-96, 16), (-104, 20), (-110, 23), (-118, 33),
           (-124, 42), (-126, 49), (-140, 60), (-156, 58), (-166, 60)],
    "SA": [(-79, 9), (-74, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
           (-36, -8), (-40, -20), (-48, -28), (-58, -35), (-66, -41), (-70, -52),
           (-73, -48), (-72, -36), (-70, -20), (-79, -5), (-81, 1)],
    "EU": [(-10, 36), (-9, 43), (-2, 44), (1, 42), (8, 44), (12, 44), (18, 40),
           (23, 36), (27, 38), (30, 36), (28, 41), (23, 40), (19, 42), (12, 45),
           (8, 47), (4, 50), (0, 51), (-4, 48), (-9, 52), (-7, 55), (-4, 58),
           (2, 58), (6, 59), (11, 60), (18, 66), (26, 71), (31, 70), (30, 65),
           (24, 60), (21, 55), (16, 54), (9, 55)],
    "AF": [(-6, 35), (1, 36), (10, 37), (12, 33), (20, 32), (30, 31), (32, 31),
           (36, 27), (38, 21), (41, 14), (44, 11), (48, 11), (51, 10), (46, 0),
           (40, -10), (35, -18), (32, -26), (28, -33), (19, -35), (17, -31),
           (14, -22), (12, -10), (9, 4), (4, 6), (-8, 4), (-13, 8), (-17, 15),
           (-17, 21), (-15, 27), (-10, 31)],
    "AS": [(32, 68), (42, 68), (52, 69), (62, 69), (72, 72), (82, 73), (92, 75),
           (102, 76), (112, 76), (122, 73), (132, 72), (142, 72), (152, 70),
           (162, 69), (172, 66), (178, 65), (170, 60), (162, 56), (158, 52),
           (150, 59), (142, 50), (140, 44), (135, 43), (130, 41), (127, 40),
           (122, 38), (120, 32), (115, 27), (110, 20), (108, 16), (105, 10),
           (103, 8), (100, 13), (98, 10), (95, 16), (92, 21), (89, 22), (86, 20),
           (80, 13), (77, 8), (75, 11), (72, 20), (70, 23), (66, 25), (62, 25),
           (58, 26), (54, 26), (51, 28), (48, 30), (44, 29), (41, 25), (39, 21),
           (36, 24), (35, 28), (34, 31), (32, 31), (30, 36), (27, 37), (24, 36),
           (30, 41), (35, 44), (38, 47), (41, 51), (44, 55), (47, 59), (50, 61),
           (54, 64), (58, 66)],
    "AU": [(113, -22), (114, -31), (116, -35), (121, -34), (125, -33), (129, -32),
           (133, -32), (136, -35), (139, -37), (145, -38), (150, -37), (153, -31),
           (153, -27), (150, -22), (146, -19), (142, -11), (142, -15), (136, -15),
           (135, -12), (132, -11), (130, -13), (126, -14), (122, -17), (118, -20)],
    "NZ": [(167, -45), (171, -43), (174, -41), (178, -38), (176, -36), (173, -35),
           (170, -41), (167, -46)],
    "UK": [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
           (-2, 51)],
    "JP": [(130, 31), (132, 33), (135, 34), (138, 35), (140, 36), (141, 39),
           (141, 42), (143, 43), (145, 44), (141, 45), (140, 40), (138, 36),
           (135, 34)],
    "MG": [(44, -16), (47, -15), (50, -16), (50, -22), (47, -25), (44, -22),
           (43, -18)],
}

# True pin locations (lon, lat) for stories 1-15. Pin 7 is New York City
# (-74, 40.7); pins 11 and 14 are both Tokyo and share one true spot.
PIN_SPOTS = {
    1: (57, 25), 2: (121.5, 31.2), 3: (174.8, -41.3), 4: (30.5, 50.4),
    5: (34.5, 31.5), 6: (13.4, 52.5), 7: (-74.0, 40.7), 8: (2.3, 48.9),
    9: (39.7, -4.0), 10: (77.2, 28.6), 11: (139.7, 35.7), 12: (-99.1, 19.4),
    13: (-75.7, 45.4), 14: (139.7, 35.7), 15: (30.1, 13.0),
}

# Display shifts (px) so crowded pins never touch: the circle moves, a thin
# hairline joins it back to its true dot.
PIN_SHIFT = {
    2: (-18, 14), 3: (-24, -8), 6: (12, -16), 7: (-20, 8), 11: (2, -20),
    13: (16, -18), 14: (16, 14),
}

# ---- illustrations ---------------------------------------------------------
# Every scene draws into (x, y, w, h). Flat vector style, no images.

def _vgrad(d, box, top, bottom):
    x, y, w, h = box
    for i in range(h):
        t = i / max(1, h - 1)
        col = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        d.line([(x, y + i), (x + w, y + i)], fill=col)


def scene_ship(d, box):
    x, y, w, h = box
    _vgrad(d, box, (246, 216, 172), (233, 172, 122))
    d.rectangle([x, y + h * 0.64, x + w, y + h], fill=(28, 80, 130))
    d.rectangle([x, y + h * 0.64, x + w, y + h * 0.68], fill=(96, 164, 202))
    # containers + hull
    for i, c in enumerate([(179, 32, 44), (31, 78, 121), (201, 162, 39), (84, 130, 53)]):
        cx = x + 22 + i * 34
        d.rectangle([cx, y + h * 0.32, cx + 30, y + h * 0.52], fill=c)
    d.rectangle([x + w - 48, y + h * 0.30, x + w - 18, y + h * 0.52], fill=(240, 240, 235))
    d.polygon([(x + 8, y + h * 0.54), (x + w - 8, y + h * 0.54),
               (x + w - 24, y + h * 0.74), (x + 24, y + h * 0.74)], fill=(60, 60, 70))
    # jet, drawn big enough to read
    jx, jy = x + w - 100, y + 8
    d.polygon([(jx, jy + 6), (jx + 42, jy), (jx + 48, jy + 5), (jx + 18, jy + 11),
               (jx + 6, jy + 12)], fill=(40, 40, 50))
    d.polygon([(jx + 14, jy + 8), (jx + 28, jy + 8), (jx + 24, jy + 15),
               (jx + 16, jy + 15)], fill=(70, 70, 80))
    d.line([(jx - 22, jy + 17), (jx + 10, jy + 10)], fill=(255, 255, 255), width=2)


def scene_chart(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(16, 34, 64))
    base = y + h - 12
    vals = [0.16, 0.24, 0.22, 0.34, 0.30, 0.44, 0.40, 0.56, 0.50, 0.68, 0.62, 0.84]
    step = w / len(vals)
    for i, v in enumerate(vals):
        cx = x + i * step + step * 0.5
        top = base - v * (h - 22)
        col = (60, 200, 90) if i % 2 == 0 else (30, 170, 70)
        d.rectangle([cx - 4, top, cx + 4, base - v * (h - 22) * 0.5], fill=col)
        d.line([(cx, top - 4), (cx, base)], fill=col, width=1)
    d.line([(x + 8, base - 8), (x + w - 16, y + 10)], fill=(255, 210, 60), width=3)
    d.polygon([(x + w - 16, y + 10), (x + w - 28, y + 10), (x + w - 16, y + 22)],
              fill=(255, 210, 60))


def scene_hemicycle(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(238, 236, 228))
    cx, cy = x + w * 0.5, y + h * 0.94
    n = 0
    for ring in range(5):
        r = 13 + ring * 9
        cnt = 14 + ring * 6
        for i in range(cnt):
            ang = math.pi * (0.08 + 0.84 * i / max(1, cnt - 1))
            px = cx + r * 2.1 * math.cos(math.pi - ang)
            py = cy - r * math.sin(ang)
            col = (31, 78, 121) if n < 65 else ((179, 32, 44) if n < 72 else (120, 120, 120))
            d.ellipse([px - 2.5, py - 2.5, px + 2.5, py + 2.5], fill=col)
            n += 1
    d.rectangle([x + w * 0.5 - 1, y + 6, x + w * 0.5 + 1, y + h * 0.55], fill=(179, 32, 44))


def scene_drones(d, box):
    x, y, w, h = box
    _vgrad(d, box, (12, 18, 44), (42, 42, 82))
    for sx, sy in [(20, 8), (62, 14), (120, 6), (170, 12), (210, 8)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 220))
    for dx, dy in [(30, 30), (90, 22), (150, 34), (200, 24)]:
        d.polygon([(x + dx, y + dy), (x + dx + 12, y + dy + 4), (x + dx, y + dy + 8)],
                  fill=(180, 180, 190))
        d.ellipse([x + dx + 3, y + dy - 2, x + dx + 9, y + dy + 2], fill=(220, 220, 220))
    for ex, ey, r in [(70, 46, 7), (170, 44, 9)]:
        d.ellipse([x + ex - r, y + ey - r, x + ex + r, y + ey + r], fill=(255, 160, 40))
        d.ellipse([x + ex - r // 2, y + ey - r // 2, x + ex + r // 2, y + ey + r // 2],
                  fill=(255, 220, 120))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(20, 20, 26))
    for px in [40, 130, 200]:
        d.line([(x + px, y + h - 8), (x + px, y + h - 30)], fill=(150, 150, 160), width=2)
        d.line([(x + px - 8, y + h - 30), (x + px + 8, y + h - 30)], fill=(150, 150, 160), width=2)


def scene_clinic(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 238))
    d.rectangle([x + 30, y + 22, x + w - 30, y + h - 6], fill=(250, 250, 245))
    d.polygon([(x + 24, y + 22), (x + w // 2, y + 6), (x + w - 24, y + 22)], fill=(179, 32, 44))
    d.rectangle([x + w // 2 - 14, y + 28, x + w // 2 + 14, y + h - 6], fill=(120, 170, 200))
    d.rectangle([x + 44, y + 34, x + 62, y + 48], fill=(140, 190, 220))
    d.rectangle([x + w - 62, y + 34, x + w - 44, y + 48], fill=(140, 190, 220))
    d.rectangle([x + w // 2 - 3, y + 12, x + w // 2 + 3, y + 22], fill=(255, 255, 255))
    d.rectangle([x + w // 2 - 8, y + 15, x + w // 2 + 8, y + 19], fill=(255, 255, 255))
    for rx, ry, rw in [(10, 52, 14), (30, 54, 10), (w - 40, 52, 12)]:
        d.polygon([(x + rx, y + ry), (x + rx + rw, y + ry), (x + rx + rw // 2, y + ry - 6)],
                  fill=(150, 140, 125))


def scene_bundestag(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(214, 226, 238))
    d.rectangle([x + 20, y + 30, x + w - 20, y + h - 4], fill=(232, 228, 214))
    d.pieslice([x + w // 2 - 26, y + 2, x + w // 2 + 26, y + 34], 180, 360,
               fill=(90, 140, 170))
    d.rectangle([x + w // 2 - 2, y - 2, x + w // 2 + 2, y + 8], fill=(60, 60, 60))
    for i in range(6):
        cx = x + 34 + i * 30
        d.rectangle([cx, y + 38, cx + 8, y + h - 4], fill=(200, 194, 178))
    d.rectangle([x + 14, y + h - 8, x + w - 14, y + h - 4], fill=(120, 110, 90))
    d.text((x + w - 76, y + h - 22), "€556bn", font=sans_b(13), fill=(31, 78, 121))


def scene_wallst(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(250, 244, 224))
    d.polygon([(x + 30, y + 18), (x + w // 2, y + 2), (x + w - 30, y + 18)],
              fill=(200, 190, 160))
    d.rectangle([x + 34, y + 18, x + w - 34, y + h - 4], fill=(232, 224, 200))
    for i in range(5):
        cx = x + 48 + i * 32
        d.rectangle([cx, y + 24, cx + 10, y + h - 4], fill=(180, 168, 132))
    d.line([(x + w - 92, y + h - 16), (x + w - 12, y + 8)], fill=(34, 139, 60), width=4)
    d.polygon([(x + w - 12, y + 8), (x + w - 26, y + 10), (x + w - 14, y + 22)],
              fill=(34, 139, 60))


def scene_eiffel(d, box):
    x, y, w, h = box
    _vgrad(d, box, (190, 210, 235), (240, 240, 235))
    cx = x + w * 0.42
    # tower legs + centre spine + cross-bars, so it reads as a tower, not "A"
    d.line([(cx - 26, y + h - 4), (cx, y + 6)], fill=(90, 90, 100), width=3)
    d.line([(cx + 26, y + h - 4), (cx, y + 6)], fill=(90, 90, 100), width=3)
    d.line([(cx, y + 6), (cx, y + h - 40)], fill=(90, 90, 100), width=2)
    d.line([(cx - 18, y + h - 22), (cx + 18, y + h - 22)], fill=(90, 90, 100), width=3)
    d.line([(cx - 13, y + h - 31), (cx + 13, y + h - 31)], fill=(90, 90, 100), width=2)
    d.line([(cx - 10, y + h - 40), (cx + 10, y + h - 40)], fill=(90, 90, 100), width=2)
    pts = [(x + w * 0.62, y + 10), (x + w * 0.72, y + 18), (x + w * 0.82, y + 16),
           (x + w * 0.92, y + 30)]
    d.line(pts, fill=(179, 32, 44), width=3)
    d.polygon([(x + w * 0.92, y + 30), (x + w * 0.92 - 10, y + 28),
               (x + w * 0.92 - 2, y + 38)], fill=(179, 32, 44))

def scene_court(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 210))
    d.rectangle([x + 40, y + 26, x + w - 40, y + h - 4], fill=(250, 248, 240))
    d.polygon([(x + 34, y + 26), (x + w // 2, y + 10), (x + w - 34, y + 26)],
              fill=(140, 120, 90))
    for i in range(4):
        cx = x + 52 + i * 36
        d.rectangle([cx, y + 32, cx + 8, y + h - 4], fill=(170, 155, 120))
    d.line([(x + w - 66, y + 12), (x + w - 30, y + 30)], fill=(120, 80, 40), width=4)
    d.rectangle([x + w - 34, y + 26, x + w - 18, y + 34], fill=(90, 60, 30))


def scene_parliament(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(240, 232, 214))
    d.polygon([(x + 20, y + 34), (x + w // 2, y + 12), (x + w - 20, y + 34)],
              fill=(150, 90, 60))
    d.rectangle([x + 24, y + 34, x + w - 24, y + h - 4], fill=(220, 205, 175))
    for i in range(6):
        cx = x + 36 + i * 28
        d.rectangle([cx, y + 40, cx + 8, y + h - 4], fill=(190, 170, 135))
    for i in range(10):
        col = (31, 78, 121) if i < 5 else (201, 162, 39)
        d.rectangle([x + w - 58 + (i % 5) * 10, y + 8 + (i // 5) * 8,
                     x + w - 50 + (i % 5) * 10, y + 14 + (i // 5) * 8], fill=col)


def scene_skater(d, box):
    x, y, w, h = box
    _vgrad(d, box, (180, 210, 240), (240, 248, 252))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(215, 230, 242))
    cx, cy = x + w * 0.5, y + h * 0.42
    d.ellipse([cx - 7, cy - 26, cx + 7, cy - 12], fill=(40, 40, 50))
    d.line([(cx, cy - 12), (cx - 6, cy + 8)], fill=(179, 32, 44), width=5)
    d.line([(cx - 6, cy + 8), (cx - 26, cy + 16)], fill=(40, 40, 50), width=4)
    d.line([(cx - 6, cy + 8), (cx + 14, cy + 20)], fill=(40, 40, 50), width=4)
    d.line([(cx - 2, cy - 6), (cx - 22, cy - 16)], fill=(179, 32, 44), width=3)
    d.line([(cx - 2, cy - 6), (cx + 18, cy - 14)], fill=(179, 32, 44), width=3)
    d.line([(cx - 26, cy + 16), (cx - 34, cy + 16)], fill=(180, 180, 190), width=2)


def scene_flags(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(238, 238, 230))
    d.rectangle([x + 12, y + 12, x + 92, y + 44], fill=(0, 104, 71))
    d.rectangle([x + 38, y + 12, x + 66, y + 44], fill=(255, 255, 255))
    d.rectangle([x + 66, y + 12, x + 92, y + 44], fill=(206, 17, 38))
    d.ellipse([x + 46, y + 22, x + 58, y + 34], fill=(150, 110, 40))
    d.rectangle([x + w - 92, y + 12, x + w - 12, y + 44], fill=(179, 32, 44))
    for i in range(4):
        d.rectangle([x + w - 92, y + 12 + i * 8, x + w - 12, y + 16 + i * 8],
                    fill=(255, 255, 255))
    d.rectangle([x + w - 92, y + 12, x + w - 52, y + 28], fill=(31, 78, 121))
    d.rounded_rectangle([x + w // 2 - 16, y + h - 26, x + w // 2 + 16, y + h - 4],
                        radius=4, fill=(40, 40, 50))
    d.rectangle([x + w // 2 - 10, y + h - 20, x + w // 2 + 10, y + h - 10],
                fill=(120, 220, 120))


def scene_canada(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(226, 236, 242))
    d.rectangle([x + w // 2 - 12, y + 6, x + w // 2 + 12, y + h - 4], fill=(150, 140, 120))
    d.polygon([(x + w // 2 - 14, y + 6), (x + w // 2, y - 2), (x + w // 2 + 14, y + 6)],
              fill=(120, 110, 90))
    d.rectangle([x + 16, y + 34, x + w // 2 - 14, y + h - 4], fill=(180, 170, 145))
    d.rectangle([x + w // 2 + 14, y + 34, x + w - 16, y + h - 4], fill=(180, 170, 145))
    # scales, drawn large with pans so they read as scales
    bx = x + w - 56
    d.line([(bx, y + h - 36), (bx, y + h - 8)], fill=(60, 60, 60), width=3)
    d.line([(bx - 18, y + h - 32), (bx + 18, y + h - 32)], fill=(60, 60, 60), width=3)
    d.polygon([(bx - 18, y + h - 32), (bx - 12, y + h - 22), (bx - 24, y + h - 22)],
              fill=(90, 90, 90))
    d.polygon([(bx + 18, y + h - 32), (bx + 12, y + h - 22), (bx + 24, y + h - 22)],
              fill=(90, 90, 90))


def scene_tokyo(d, box):
    x, y, w, h = box
    _vgrad(d, box, (250, 230, 200), (240, 240, 235))
    for bx, bh, c in [(10, 26, (90, 90, 110)), (36, 36, (120, 120, 130)),
                      (64, 22, (90, 90, 110)), (150, 30, (120, 120, 130)),
                      (178, 40, (90, 90, 110)), (206, 24, (120, 120, 130))]:
        d.rectangle([x + bx, y + h - 6 - bh, x + bx + 22, y + h - 6], fill=c)
    pts = [(x + 12, y + h - 20), (x + 60, y + h - 30), (x + 110, y + h - 26),
           (x + 160, y + 18), (x + w - 12, y + 8)]
    d.line(pts, fill=(34, 139, 60), width=3)
    d.polygon([(x + w - 12, y + 8), (x + w - 24, y + 8), (x + w - 12, y + 20)],
              fill=(34, 139, 60))
    d.line([(x + w - 46, y + 12), (x + w - 46, y + 34)], fill=(179, 32, 44), width=3)
    d.line([(x + w - 22, y + 12), (x + w - 22, y + 34)], fill=(179, 32, 44), width=3)
    d.line([(x + w - 52, y + 10), (x + w - 16, y + 10)], fill=(179, 32, 44), width=3)


def scene_hunger(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    cx, cy, r = x + w * 0.32, y + h * 0.45, 22
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(90, 160, 200))
    d.ellipse([cx - 12, cy - 8, cx + 2, cy + 4], fill=(120, 180, 90))
    d.ellipse([cx + 4, cy + 6, cx + 16, cy + 16], fill=(120, 180, 90))
    d.polygon([(x + w * 0.60, y + h * 0.62), (x + w * 0.94, y + h * 0.62),
               (x + w * 0.88, y + h * 0.88), (x + w * 0.66, y + h * 0.88)],
              fill=(150, 90, 50))
    for gx in range(5):
        d.ellipse([x + w * 0.63 + gx * 12, y + h * 0.52, x + w * 0.71 + gx * 12,
                   y + h * 0.62], fill=(220, 190, 90))
    d.text((x + w * 0.60, y + 4), "16", font=sans_b(18), fill=(179, 32, 44))


SCENES = {
    1: scene_ship, 2: scene_chart, 3: scene_hemicycle, 4: scene_drones,
    5: scene_clinic, 6: scene_bundestag, 7: scene_wallst, 8: scene_eiffel,
    9: scene_court, 10: scene_parliament, 11: scene_skater, 12: scene_flags,
    13: scene_canada, 14: scene_tokyo, 15: scene_hunger,
}


# ---- world map -------------------------------------------------------------
def draw_world_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 238, 244))

    def to_px(lon, lat):
        return (x + (lon + 180) / 360.0 * w, y + (75 - lat) / 130.0 * h)

    for poly in CONTINENTS.values():
        d.polygon([to_px(lon, lat) for lon, lat in poly], fill=LAND_FILL,
                  outline=LAND_EDGE)
    for n, (lon, lat) in PIN_SPOTS.items():
        tx, ty = to_px(lon, lat)
        dx, dy = PIN_SHIFT.get(n, (0, 0))
        cx, cy = tx + dx, ty + dy
        if (dx, dy) != (0, 0):
            d.line([(tx, ty), (cx, cy)], fill=(120, 120, 120), width=1)
            d.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=(120, 120, 120))
        r = 7
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CRIMSON,
                  outline=(255, 255, 255), width=1)
        t = str(n)
        tw = d.textlength(t, font=sans_b(8))
        d.text((cx - tw / 2, cy - 5), t, font=sans_b(8), fill=(255, 255, 255))

# ---- page layout -----------------------------------------------------------
REGION_ORDER = ["EUROPE", "E. EUROPE", "MIDDLE EAST", "AFRICA", "SOUTH ASIA",
                "EAST ASIA", "SE ASIA", "OCEANIA", "N. AMERICA", "LATIN AMERICA",
                "WORLD"]


def paint_top_bar(d):
    d.rectangle([0, 0, PAGE_W, 18], fill=NAVY)
    d.text((8, 4), "ONE DAY, THE WHOLE WORLD", font=sans_b(10), fill=GOLD)
    right = "50 STORIES · 11 REGIONS · 24 FIELDS · EVERY ONE FROM FRIDAY 27 NOVEMBER 2026"
    tw = d.textlength(right, font=sans_b(10))
    d.text((PAGE_W - 8 - tw, 4), right, font=sans_b(10), fill=(255, 255, 255))


def paint_masthead(d):
    title = "Friday 27 November 2026"
    f = serif_b(48)
    tw = d.textlength(title, font=f)
    d.text(((PAGE_W - tw) / 2, 20), title, font=f, fill=INK)
    sub = ("Gulf blockade runner stopped · China stocks jump on Beijing's vow · "
           "Luxon one seat short")
    f2 = serif_i(17)
    tw2 = d.textlength(sub, font=f2)
    d.text(((PAGE_W - tw2) / 2, 68), sub, font=f2, fill=CRIMSON)


def paint_region_row(d, regions):
    y0, h = 88, 18
    cell = (PAGE_W - 16) / len(REGION_ORDER)
    x = 8
    for r in REGION_ORDER:
        label = f"{r} {regions.get(r, 0)}"
        f = sans_b(9)
        tw = d.textlength(label, font=f)
        d.rounded_rectangle([x, y0, x + cell - 4, y0 + h], radius=3, fill=REGION_FILL[r])
        d.text((x + (cell - 4 - tw) / 2, y0 + 4), label, font=f, fill=(255, 255, 255))
        x += cell


def paint_field_grid(d, fields):
    y0 = 108
    items = sorted(fields.items(), key=lambda kv: (-kv[1], kv[0]))
    d.text((8, y0 + 10), "BY FIELD", font=sans_b(9), fill=NAVY)
    x0, avail = 86, PAGE_W - 8 - 86
    cell = avail / 12
    # Display-only shortenings: one label ran 2 px from its neighbour.
    DISPLAY_FIELD = {"War & security": "War & sec."}
    for row in range(2):
        yy = y0 + row * 16
        for i in range(12):
            name, cnt = items[row * 12 + i]
            d.text((x0 + i * cell + 2, yy + 3), f"{DISPLAY_FIELD.get(name, name)} {cnt}", font=sans(9), fill=INK)
        if row == 0:
            d.line([(8, yy + 15), (PAGE_W - 8, yy + 15)], fill=(210, 200, 180), width=1)


def paint_utc_bar(d):
    y0, h = 142, 16
    d.rectangle([0, y0, PAGE_W, y0 + h], fill=NAVY)
    d.text((8, y0 + 3), "FRIDAY IN UTC", font=sans_b(9), fill=GOLD)
    x = 118
    cell = (PAGE_W - 8 - x) / len(UTC_EVENTS)
    for hh, label in UTC_EVENTS:
        d.text((x, y0 + 3), hh, font=sans_b(9), fill=GOLD)
        d.text((x + 34, y0 + 3), label, font=sans(9), fill=(255, 255, 255))
        x += cell


def paint_numbers_bar(d):
    y0, h = 308, 34
    d.rectangle([0, y0, PAGE_W, y0 + h], fill=NAVY)
    d.text((8, y0 + 11), "THE DAY IN NUMBERS", font=sans_b(10), fill=GOLD)
    x = 150
    cell = (PAGE_W - 8 - x) / len(DAY_NUMBERS)
    for num, label in DAY_NUMBERS:
        d.text((x, y0 + 3), num, font=sans_b(13), fill=(255, 255, 255))
        d.text((x, y0 + 19), label, font=sans(8), fill=(200, 210, 230))
        x += cell


def paint_panel(d, x, y, w, h, p):
    hero = p["kind"] == "hero"
    ill_h = 46 if hero else 50
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=RULE, width=1)
    SCENES[p["n"]](d, (x + 1, y + 1, w - 2, ill_h))
    # number badge, top-left of the picture
    cx, cy, r = x + 12, y + 12, 9
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CRIMSON,
              outline=(255, 255, 255), width=1)
    t = str(p["n"])
    tw = d.textlength(t, font=sans_b(10))
    d.text((cx - tw / 2, cy - 7), t, font=sans_b(10), fill=(255, 255, 255))
    # tag pill, top-right of the picture
    bf = sans_b(8)
    btw = d.textlength(p["tag"], font=bf)
    bx1 = x + w - btw - 14
    d.rounded_rectangle([bx1, y + 4, x + w - 4, y + 17], radius=3, fill=NAVY)
    d.text((bx1 + 5, y + 6), p["tag"], font=bf, fill=(255, 255, 255))
    # kicker + trust pill
    ty = y + ill_h + 4
    d.text((x + 5, ty), f"{p['region']} · {p['field'].upper()}", font=sans_b(9),
           fill=REGION_FILL[p["region"]])
    tf = sans_b(8)
    ttw = d.textlength(p["trust"], font=tf)
    d.rounded_rectangle([x + w - ttw - 12, ty, x + w - 4, ty + 12], radius=3,
                        fill=TRUST_FILL[p["trust"]])
    d.text((x + w - ttw - 7, ty + 2), p["trust"], font=tf, fill=(255, 255, 255))
    # headline + deck (+ why line on heroes) + source
    tx, tw_text = x + 5, w - 10
    hy = ty + 14
    hf = sans_b(13 if hero else 12)
    for i, ln in enumerate(clamp_text(d, p["head"], hf, tw_text, 2)):
        d.text((tx, hy + i * 15), ln, font=hf, fill=INK)
    dy = hy + 30
    df = sans(10)
    for i, ln in enumerate(clamp_text(d, p["deck"], df, tw_text, 2)):
        d.text((tx, dy + i * 12), ln, font=df, fill=BODY)
    if hero and p.get("why"):
        wy = dy + 24
        for i, ln in enumerate(clamp_text(d, p["why"], serif_i(9), tw_text, 1)):
            d.text((tx, wy + i * 11), ln, font=serif_i(9), fill=CRIMSON)
    d.text((tx, y + h - 12), p["src"], font=sans(8), fill=FAINT)


def paint_briefs_and_map(d):
    y0, y1 = 758, 976
    d.text((8, y0), "ALSO ON FRIDAY 27 NOVEMBER — 35 MORE STORIES",
           font=sans_b(10), fill=INK)
    d.line([(8, y0 + 13), (656, y0 + 13)], fill=RULE, width=1)
    col_w, rows = 322, 18
    row_h = (y1 - (y0 + 16)) / rows
    for idx, (n, head, src) in enumerate(BRIEFS):
        col, row = idx // rows, idx % rows
        bx = 8 + col * (col_w + 4)
        by = y0 + 16 + row * row_h
        d.text((bx, by), str(n), font=sans_b(9), fill=CRIMSON)
        nw = d.textlength(str(n), font=sans_b(9))
        d.text((bx + nw + 4, by), head, font=sans(9), fill=INK)
        hw = d.textlength(head, font=sans(9))
        d.text((bx + nw + 4 + hw + 4, by), "· " + src, font=sans(8), fill=FAINT)
    mx, mw = 664, PAGE_W - 8 - 664
    d.text((mx, y0), "WHERE IT HAPPENED", font=sans_b(10), fill=INK)
    d.text((mx + 150, y0 + 1), "pins = pictured stories", font=sans(8), fill=MUTED)
    d.line([(mx, y0 + 13), (PAGE_W - 8, y0 + 13)], fill=RULE, width=1)
    draw_world_map(d, mx, y0 + 16, mw, y1 - (y0 + 16))


def paint_date_check(d):
    y0, h = 978, 20
    d.rectangle([8, y0, PAGE_W - 8, y0 + h], outline=CRIMSON, width=1)
    d.rectangle([8, y0, 92, y0 + h], fill=CRIMSON)
    d.text((13, y0 + 6), "DATE CHECK", font=sans_b(9), fill=(255, 255, 255))
    lines = clamp_text(d, DATE_CHECK, sans(8), PAGE_W - 8 - 100, 2)
    for i, ln in enumerate(lines):
        d.text((98, y0 + i * 8), ln, font=sans(8), fill=INK)


def paint_footer(d):
    y0 = 1000
    x = 8
    segs = [
        ("HOW SURE: ", sans_b(8), INK),
        ("OFFICIAL", sans_b(8), TRUST_FILL["OFFICIAL"]),
        (" = the authority's own words or figures · ", sans(8), INK),
        ("REPORTED", sans_b(8), TRUST_FILL["REPORTED"]),
        (" = carried by named outlets · ", sans(8), INK),
        ("ON RECORD", sans_b(8), TRUST_FILL["ON RECORD"]),
        (" = quoted from a named person · ", sans(8), INK),
        ("CLAIM", sans_b(8), TRUST_FILL["CLAIM"]),
        (" = one side's word, not verified", sans(8), INK),
    ]
    for txt, f, col in segs:
        d.text((x, y0), txt, font=f, fill=col)
        x += d.textlength(txt, font=f)
    d.text((8, y0 + 11),
           "Drawn from reporting on 27 Nov: Reuters, AP, AFP, BBC, Al Jazeera, FAO/WFP, WHO, "
           "INSEE, GOV.UK, USGS. All 50 stories date to Fri 27 Nov 2026, UTC. "
           "All scenes drawn, no photos.",
           font=sans(8), fill=MUTED)


def build_page():
    regions, fields = tally_regions_fields()
    assert sum(regions.values()) == 50, regions
    assert sum(fields.values()) == 50, fields
    assert len(regions) == 11, regions
    assert len(fields) == 24, fields
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    d = ImageDraw.Draw(img)
    paint_top_bar(d)
    paint_masthead(d)
    paint_region_row(d, regions)
    paint_field_grid(d, fields)
    paint_utc_bar(d)
    xs4 = [8, 261, 514, 767]
    ws4 = [247, 247, 247, 249]
    for p, x, w in zip(PANELS[0:4], xs4, ws4):
        paint_panel(d, x, 160, w, 146, p)
    paint_numbers_bar(d)
    for row, group in enumerate([PANELS[4:8], PANELS[8:12]]):
        yy = 344 + row * 138
        for p, x, w in zip(group, xs4, ws4):
            paint_panel(d, x, yy, w, 136, p)
    xs3 = [8, 346, 684]
    for p, x in zip(PANELS[12:15], xs3):
        paint_panel(d, x, 620, 332, 136, p)
    paint_briefs_and_map(d)
    paint_date_check(d)
    paint_footer(d)
    img.save(OUT_PATH, format="PNG", optimize=True)
    return regions, fields


if __name__ == "__main__":
    regs, flds = build_page()
    print("regions:", dict(sorted(regs.items())))
    print("fields:", dict(sorted(flds.items())))
    print("saved:", OUT_PATH)
