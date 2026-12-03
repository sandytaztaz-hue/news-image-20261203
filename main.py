#!/usr/bin/env python3
"""news-image-20261203: draws Thursday 3 December 2026's world news as one
broadsheet front page (1024x1024). PIL only, no network, no randomness,
no wall-clock time. Deterministic: two runs produce byte-identical PNGs.
Writes entry.png into MAKEFUN_OUTPUT_DIR (default /output).
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 14                      # side margin
CW = W - 2 * M              # content width = 996

# ---- palette -------------------------------------------------------------
NAVY = (15, 42, 74)
DNAVY = (9, 28, 52)
RED = (200, 16, 46)
GOLD = (176, 124, 0)
INK = (18, 22, 28)
GREY = (90, 96, 104)
LINE = (228, 229, 231)
PAPER = (255, 255, 255)
PANEL = (246, 247, 248)
SKY = (214, 232, 245)
LAND = (198, 214, 190)
SEA = (16, 52, 86)
WHITE = (255, 255, 255)

TAGC = {
    "CONFIRMED": (27, 122, 61),
    "OFFICIAL": (29, 78, 216),
    "REPORTED": (180, 83, 9),
    "CLAIM": (200, 16, 46),
}

# ---- fonts (real TrueType, PIL hinting) ----------------------------------
# The .ttf files live in fonts/ next to this file, so the render works on any
# machine even when no system fonts are installed. System font directories
# are only a fallback. A missing font can never crash the program: the last
# resort is Pillow's built-in default font.
_HERE = os.path.dirname(os.path.abspath(__file__))
_FONT_DIRS = (
    os.path.join(_HERE, "fonts"),
    "/usr/share/fonts/truetype/dejavu/",
    "/usr/share/fonts/truetype/liberation/",
)

def _load(names, size):
    for directory in _FONT_DIRS:
        for name in names:
            try:
                return ImageFont.truetype(os.path.join(directory, name), size)
            except Exception:
                continue
    try:
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()

def serif_b(size):
    return _load(["DejaVuSerif-Bold.ttf"], size)

def serif(size):
    return _load(["DejaVuSerif.ttf"], size)

def sans_b(size):
    return _load(["DejaVuSans-Bold.ttf"], size)

def sans(size):
    return _load(["DejaVuSans.ttf"], size)

def serif_it(size):
    return _load(["LiberationSerif-Italic.ttf", "DejaVuSerif.ttf"], size)

# ---- text helpers --------------------------------------------------------
def tw(text, font):
    """Pixel width of text in font."""
    return font.getlength(text)

def wrap(text, font, max_w):
    """Greedy word wrap; returns list of lines, each <= max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if tw(trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def fit_font(text, make_font, max_w, start, minimum):
    """Largest font size in [minimum, start] whose text fits max_w."""
    size = start
    while size > minimum:
        f = make_font(size)
        if tw(text, f) <= max_w:
            return f, size
        size -= 1
    return make_font(minimum), minimum

def draw_lines(d, x, y, lines, font, color, leading):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=color)
        y += leading
    return y

def chip(d, x, y, text, fill, size=8, pad_x=5, h=13):
    """Tag chip: coloured rounded rect + white bold text. Returns right x."""
    f = sans_b(size)
    w = int(tw(text, f)) + 2 * pad_x
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=fill)
    d.text((x + pad_x, y + (h - size) // 2 - 1), text, font=f, fill=WHITE)
    return x + w

def num_circle(d, cx, cy, n, r=12):
    """White number circle with navy ring."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE,
              outline=NAVY, width=2)
    f = sans_b(13 if len(str(n)) == 1 else 11)
    t = str(n)
    d.text((cx - tw(t, f) / 2, cy - (13 if len(t) == 1 else 11) / 2 - 1),
           t, font=f, fill=NAVY)

def hline(d, x0, x1, y, color=LINE, width=1):
    d.line([(x0, y), (x1, y)], fill=color, width=width)

def vline(d, x, y0, y1, color=LINE, width=1):
    d.line([(x, y0), (x, y1)], fill=color, width=width)

# ---- top bands -----------------------------------------------------------
def draw_top(d):
    # top bar y0-24 navy
    d.rectangle([0, 0, W, 24], fill=NAVY)
    d.text((M, 5), "THE WORLD ON ONE PAGE", font=sans_b(11), fill=WHITE)
    right = "45 DATED STORIES \u00b7 10 REGIONS + SPACE \u00b7 THURSDAY 3 DEC 2026, UTC"
    d.text((W - M - tw(right, sans(10)), 6), right, font=sans(10), fill=WHITE)
    # masthead y24-110
    title = "Thursday 3 December 2026"
    f = serif_b(46)
    d.text(((W - tw(title, f)) / 2, 34), title, font=f, fill=INK)
    d.rectangle([M, 104, W - M, 106], fill=RED)
    # red subhead y110-138, red italic serif, centred
    sub = ("Kim makes his first state visit to Beijing \u00b7 Kyiv toll rises "
           "after deadly strikes \u00b7 India expands parliament to 850 seats")
    f2 = serif_it(16)
    if tw(sub, f2) > CW:
        f2 = serif_it(14)
    d.text(((W - tw(sub, f2)) / 2, 114), sub, font=f2, fill=RED)
    # UTC timeline strip y138-162 navy
    d.rectangle([0, 138, W, 162], fill=NAVY)
    tl = ("THURSDAY IN UTC   EARLY \u2014 Kim wraps up state visit "
          "\u00b7 MORNING \u2014 Lok Sabha passes Bill \u00b7 MIDDAY "
          "\u2014 Kyiv toll rises to 25 \u00b7 AFTERNOON \u2014 Sensex down "
          "852 \u00b7 EVENING \u2014 OpenAI sues Apple \u00b7 LATE \u2014 UN: "
          "Israel war crimes")
    f3, _ = fit_font(tl, sans, CW - 8, 10, 8)
    d.text((M + 4, 145), tl, font=f3, fill=WHITE)

# ---- hero ----------------------------------------------------------------
def hero_scene(d, x, y, w, h):
    """Beijing at dawn: pale gold sky, Tiananmen gate, armoured train."""
    # sky
    d.rectangle([x, y, x + w, y + h], fill=(240, 220, 170))
    # sun
    d.ellipse([x + w - 52, y + 14, x + w - 16, y + 50], fill=(244, 196, 90))
    # distant rooftops
    d.rectangle([x, y + 148, x + w, y + 168], fill=(196, 160, 110))
    # Tiananmen gate: red base, arches, gold double roof
    gx0, gx1 = x + 34, x + w - 34
    # roof tier 2 (top)
    d.polygon([(gx0 + 26, y + 84), (gx1 - 26, y + 84),
               (gx1 - 12, y + 100), (gx0 + 12, y + 100)], fill=GOLD)
    d.rectangle([gx0 + 44, y + 76, gx1 - 44, y + 84], fill=GOLD)
    # roof tier 1
    d.polygon([(gx0 + 8, y + 104), (gx1 - 8, y + 104),
               (gx1 + 4, y + 122), (gx0 - 4, y + 122)], fill=GOLD)
    # red body
    d.rectangle([gx0, y + 122, gx1, y + 168], fill=(178, 32, 40))
    d.rectangle([gx0, y + 122, gx1, y + 128], fill=(140, 20, 28))
    # five arches
    for i in range(5):
        ax = gx0 + 12 + i * ((gx1 - gx0 - 24) // 5)
        d.rectangle([ax, y + 140, ax + 16, y + 168], fill=DNAVY)
    # small red flags on poles at the gate
    for fx in (x + 8, x + w - 14):
        d.line([(fx, y + 120), (fx, y + 168)], fill=INK, width=2)
        d.polygon([(fx, y + 120), (fx + 14, y + 126), (fx, y + 132)],
                  fill=RED)
    # armoured train crossing the foreground (dark green, gold trim)
    ty = y + 172
    d.rectangle([x, y + 168, x + w, ty + 26], fill=(26, 68, 48))
    d.rectangle([x, y + 168, x + w, y + 172], fill=GOLD)
    for i in range(6):
        wx = x + 10 + i * 36
        d.rectangle([wx, ty + 5, wx + 22, ty + 17], fill=(244, 214, 110))
    for i in range(8):
        wx = x + 16 + i * 28
        d.ellipse([wx, ty + 24, wx + 10, ty + 30], fill=INK)
    # dark band at the bottom with the big number
    d.rectangle([x, y + h - 56, x + w, y + h], fill=DNAVY)
    f15 = serif_b(36)
    d.text((x + 14, y + h - 52), "15", font=f15, fill=WHITE)
    d.text((x + 62, y + h - 46), "YEARS IN POWER", font=sans_b(10), fill=WHITE)
    d.text((x + 62, y + h - 30), "FIRST STATE VISIT", font=sans_b(10),
           fill=(244, 196, 90))

def draw_hero(d):
    x0, y0, x1, y1 = M, 162, 628, 416
    d.rectangle([x0, y0, x1, y1], outline=NAVY, width=1)
    hero_scene(d, x0, y0, 230, y1 - y0)
    tx = x0 + 238
    twd = x1 - 8 - tx
    # kicker + tag chip
    d.text((tx, y0 + 8), "BEIJING, CHINA \u00b7 DIPLOMACY",
           font=sans_b(10), fill=RED)
    chip(d, x1 - 8 - 74, y0 + 7, "CONFIRMED", TAGC["CONFIRMED"], size=8)
    # headline, 2 lines
    hl = wrap("Kim makes his first state visit to Beijing", serif_b(26), twd)
    y = draw_lines(d, tx, y0 + 26, hl, serif_b(26), INK, 31)
    # deck, 3 lines
    deck = ("North Korea\u2019s leader is in Beijing on his first state visit "
            "to China, at Xi Jinping\u2019s invitation \u2014 the first by a "
            "North Korean leader in 44 years.")
    y = draw_lines(d, tx, y + 4, wrap(deck, serif(13), twd), serif(13),
                   INK, 17) + 2
    # why it matters
    d.text((tx, y), "WHY IT MATTERS", font=sans_b(9), fill=RED)
    y += 13
    why = ("A rare public embrace that puts Pyongyang at the centre of "
           "Beijing\u2019s diplomacy as US\u2013China rivalry deepens.")
    y = draw_lines(d, tx, y, wrap(why, serif(12), twd), serif(12), INK, 15)
    # sources
    d.text((tx, y + 3), "Thu 3 Dec \u00b7 Reuters \u00b7 Xinhua",
           font=serif_it(11), fill=GREY)
    # stat cells, 3 across, anchored at the bottom of the hero box
    cy = y1 - 50
    hline(d, tx, x1 - 8, cy - 6)
    cells = [("15", "years in power"), ("1st", "state visit to China"),
             ("Xi", "host, at his invitation")]
    cw = (x1 - 8 - tx) // 3
    for i, (num, lab) in enumerate(cells):
        cx = tx + i * cw
        if i:
            vline(d, cx - 4, cy, y1 - 8)
        d.text((cx, cy), num, font=serif_b(18), fill=NAVY)
        d.text((cx, cy + 24), lab, font=sans(9), fill=GREY)

# ---- map -----------------------------------------------------------------
def lonlat(lon, lat):
    """Map lon/lat to pixels inside the map area."""
    mx0, my0, mx1, my1 = 644, 192, 1002, 378
    x = mx0 + (lon + 170.0) * (mx1 - mx0) / 360.0
    y = my0 + (78.0 - lat) * (my1 - my0) / 136.0
    return (x, y)

NA = [(-168, 66), (-150, 70), (-135, 69), (-125, 71), (-120, 60),
      (-125, 49), (-124, 40), (-117, 33), (-110, 24), (-105, 20),
      (-97, 16), (-90, 14), (-83, 9), (-79, 9), (-81, 13), (-81, 25),
      (-84, 30), (-80, 32), (-76, 35), (-74, 39), (-70, 42), (-65, 44),
      (-60, 47), (-55, 52), (-60, 55), (-65, 60), (-72, 62), (-80, 62),
      (-85, 66), (-95, 69), (-110, 68), (-125, 70), (-145, 70),
      (-162, 68), (-168, 66)]
SA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-71, -18),
      (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -52),
      (-68, -55), (-65, -54), (-65, -45), (-62, -41), (-58, -35),
      (-52, -32), (-48, -28), (-41, -23), (-39, -17), (-35, -9),
      (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-53, 4), (-58, 6),
      (-62, 9), (-68, 11), (-75, 10), (-79, 9)]
EU = [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
      (0, 50), (2, 51), (5, 53), (8, 55), (8, 57), (10, 59), (6, 60),
      (5, 62), (10, 64), (13, 66), (18, 69), (25, 71), (30, 70),
      (32, 68), (28, 66), (24, 64), (21, 60), (24, 58), (21, 57),
      (18, 56), (14, 54), (10, 54), (8, 54), (3, 53), (0, 51),
      (-2, 50), (-5, 48), (-2, 47), (-1, 44), (-2, 43), (-6, 39),
      (-9, 37), (-10, 36)]
AF = [(-17, 15), (-17, 21), (-12, 26), (-10, 31), (-5, 35), (0, 36),
      (10, 37), (11, 34), (16, 33), (20, 32), (25, 32), (30, 31),
      (32, 31), (34, 28), (35, 28), (37, 24), (39, 21), (41, 16),
      (43, 12), (48, 11), (51, 11), (51, 6), (51, 2), (48, -2),
      (44, -5), (40, -10), (40, -16), (38, -22), (36, -26), (33, -29),
      (29, -32), (26, -34), (20, -35), (18, -33), (16, -29), (14, -24),
      (12, -18), (13, -12), (12, -8), (9, -1), (9, 4), (4, 6),
      (-8, 5), (-13, 8), (-16, 12), (-17, 15)]
AS = [(30, 70), (40, 68), (50, 69), (60, 69), (68, 69), (75, 72),
      (85, 73), (95, 75), (105, 77), (115, 76), (125, 73), (135, 72),
      (145, 72), (155, 70), (158, 66), (162, 60), (158, 56), (156, 51),
      (150, 48), (142, 50), (140, 45), (138, 43), (132, 43), (129, 40),
      (127, 38), (124, 38), (121, 36), (120, 32), (121, 28), (118, 25),
      (114, 22), (110, 20), (108, 18), (105, 10), (103, 8), (100, 7),
      (98, 10), (97, 14), (94, 17), (92, 21), (89, 22), (86, 20),
      (83, 18), (80, 15), (77, 8), (76, 10), (74, 14), (72, 20),
      (70, 21), (66, 25), (62, 25), (58, 26), (56, 27), (54, 27),
      (52, 28), (50, 29), (48, 30), (46, 30), (44, 29), (42, 28),
      (40, 26), (39, 21), (38, 18), (36, 22), (35, 28), (36, 33),
      (36, 36), (33, 40), (30, 44), (28, 48), (30, 52), (32, 56),
      (30, 60), (30, 65), (30, 70)]
AU = [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33),
      (129, -32), (132, -32), (136, -35), (140, -38), (145, -38),
      (150, -37), (153, -32), (153, -27), (150, -23), (146, -19),
      (142, -15), (142, -11), (137, -12), (135, -15), (132, -12),
      (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53),
      (1, 51), (-2, 50), (-5, 50)]
JP = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 36), (140, 38),
      (141, 40), (142, 42), (144, 44), (142, 44), (140, 41), (139, 38),
      (137, 36), (134, 34), (131, 33), (130, 31)]

PINS = [  # (number, lon, lat, dx, dy) — dx/dy nudge crowded pins apart
    (1, 116.4, 39.9, 0, 0), (2, -96.0, 41.3, -6, -6), (3, 30.5, 50.4, 0, 0),
    (4, 77.2, 28.6, 0, 0), (5, 34.5, 31.5, 0, 0), (6, -16.0, 18.1, 0, 0),
    (7, -0.1, 51.5, -10, -8), (8, 56.5, 26.5, 0, 0), (9, 80.2, 13.7, 0, 0),
    (10, -77.0, 38.9, 7, 5), (11, -118.2, 34.0, 0, 0),
    (12, 2.35, 48.85, 12, 8), (13, -68.1, -16.5, 0, 0),
]

def draw_map(d):
    x0, y0, x1, y1 = 636, 162, 1010, 416
    d.rectangle([x0, y0, x1, y1], outline=NAVY, width=1)
    d.text((x0 + 8, y0 + 6), "WHERE IT HAPPENED", font=sans_b(11), fill=RED)
    d.text((x1 - 8 - tw("pins = story numbers", serif_it(9)), y0 + 8),
           "pins = story numbers", font=serif_it(9), fill=GREY)
    hline(d, x0 + 8, x1 - 8, y0 + 26)
    # ocean + land
    d.rectangle([x0 + 1, y0 + 28, x1 - 1, y1 - 34], fill=SKY)
    for poly in (NA, SA, EU, AF, AS, AU, UK, JP):
        d.polygon([lonlat(lo, la) for lo, la in poly], fill=LAND,
                  outline=(150, 170, 145))
    # pins
    for n, lo, la, dx, dy in PINS:
        px, py = lonlat(lo, la)
        px += dx
        py += dy
        r = 8 if n < 10 else 9
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=WHITE, width=1)
        f = sans_b(8 if n < 10 else 7)
        t = str(n)
        d.text((px - tw(t, f) / 2, py - 5), t, font=f, fill=WHITE)
    # legend, two wrapped lines
    leg1 = ("1 Beijing \u00b7 2 Omaha \u00b7 3 Kyiv \u00b7 4 New Delhi \u00b7 "
            "5 Gaza \u00b7 6 Nouakchott \u00b7 7 London")
    leg2 = ("8 Hormuz \u00b7 9 Sriharikota \u00b7 10 Washington \u00b7 "
            "11 Los Angeles \u00b7 12 Paris \u00b7 13 La Paz")
    lf = sans(8)
    d.text((x0 + 8, y1 - 30), leg1, font=lf, fill=INK)
    d.text((x0 + 8, y1 - 19), leg2, font=lf, fill=INK)

# ---- card scenes (simple flat drawings) ----------------------------------
def _sky(d, x, y, w, h, top, bot=None):
    d.rectangle([x, y, x + w, y + h], fill=top)

def _stars(d, x, y, w, h, n=14, seed=7):
    # deterministic pseudo-random star field from a fixed seed sequence
    s = seed
    for _ in range(n):
        s = (s * 1103515245 + 12345) & 0x7FFFFFFF
        sx = x + 4 + s % (w - 8)
        s = (s * 1103515245 + 12345) & 0x7FFFFFFF
        sy = y + 3 + s % (h - 6)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)

def scene_2(d, x, y, w, h):   # Omaha night skyline, gold chart, big 96
    _sky(d, x, y, w, h, DNAVY)
    _stars(d, x, y, w, 26)
    for i, bh in enumerate((16, 24, 20, 28, 14)):
        bx = x + 8 + i * 46
        d.rectangle([bx, y + h - bh, bx + 34, y + h], fill=(40, 62, 96))
        for wy in range(2):
            d.rectangle([bx + 5, y + h - bh + 4 + wy * 8, bx + 12,
                         y + h - bh + 9 + wy * 8], fill=(244, 214, 110))
    d.line([(x + 10, y + 34), (x + 70, y + 26), (x + 130, y + 28),
            (x + 190, y + 14), (x + w - 8, y + 8)], fill=GOLD, width=3)
    d.polygon([(x + w - 16, y + 4), (x + w - 8, y + 8), (x + w - 16, y + 12)],
              fill=GOLD)
    d.text((x + w - 62, y + h - 26), "96", font=serif_b(24), fill=GOLD)

def scene_3(d, x, y, w, h):   # Kyiv night, drone dots, moon, searchlights
    _sky(d, x, y, w, h, (10, 20, 40))
    d.ellipse([x + w - 40, y + 4, x + w - 18, y + 26], fill=(240, 238, 210))
    for i, bh in enumerate((18, 26, 14, 30, 20)):
        bx = x + 6 + i * 47
        d.rectangle([bx, y + h - bh, bx + 36, y + h], fill=(30, 44, 66))
        d.rectangle([bx + 6, y + h - bh + 4, bx + 12, y + h - bh + 9],
                    fill=(244, 214, 110))
    for bx, by in ((x + 40, y + 8), (x + 110, y + 14), (x + 170, y + 6)):
        d.line([(bx, by + 18), (bx - 26, y + h)], fill=(200, 210, 235),
               width=2)
        d.ellipse([bx - 2, by, bx + 4, by + 6], fill=WHITE)
    d.text((x + 8, y + h - 24), "24", font=serif_b(22), fill=WHITE)

def scene_4(d, x, y, w, h):   # Parliament, sandstone columns + dome, ballot
    _sky(d, x, y, w, h, (232, 214, 178))
    d.rectangle([x + 30, y + 22, x + w - 30, y + h - 6], fill=(206, 164, 110))
    d.pieslice([x + w // 2 - 26, y + 2, x + w // 2 + 26, y + 34],
               180, 360, fill=(176, 124, 0))
    for i in range(5):
        cx = x + 48 + i * 36
        d.rectangle([cx, y + 24, cx + 12, y + h - 6], fill=(232, 204, 160))
    d.rectangle([x + w - 58, y + h - 26, x + w - 14, y + h - 4],
                fill=(120, 60, 40))
    d.line([(x + w - 54, y + h - 14), (x + w - 44, y + h - 8),
            (x + w - 20, y + h - 22)], fill=WHITE, width=3)
    d.text((x + 8, y + h - 24), "850", font=serif_b(20), fill=NAVY)

def scene_5(d, x, y, w, h):   # white clinic + red cross + ambulance
    _sky(d, x, y, w, h, (214, 232, 245))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(120, 140, 120))
    d.rectangle([x + 60, y + 12, x + w - 60, y + h - 8], fill=WHITE)
    d.rectangle([x + w // 2 - 14, y + 18, x + w // 2 - 6, y + 34], fill=RED)
    d.rectangle([x + w // 2 - 18, y + 22, x + w // 2 - 2, y + 30], fill=RED)
    d.rectangle([x + 78, y + 30, x + w - 140, y + h - 8], fill=(70, 110, 180))
    d.rectangle([x + 8, y + h - 22, x + 62, y + h - 6], fill=WHITE)
    d.rectangle([x + 14, y + h - 18, x + 20, y + h - 10], fill=RED)
    d.ellipse([x + 16, y + h - 6, x + 24, y + h], fill=INK)
    d.ellipse([x + 46, y + h - 6, x + 54, y + h], fill=INK)

def scene_6(d, x, y, w, h):   # small boat on big dark waves, grey sky
    _sky(d, x, y, w, h, (150, 158, 164))
    d.rectangle([x, y + 26, x + w, y + h], fill=(16, 52, 86))
    for wy in (30, 40):
        d.arc([x - 20, y + wy, x + 60, y + wy + 14], 200, 340,
              fill=(120, 170, 210), width=2)
        d.arc([x + 120, y + wy, x + 200, y + wy + 14], 200, 340,
              fill=(120, 170, 210), width=2)
    d.polygon([(x + 96, y + 18), (x + 150, y + 18), (x + 140, y + 30),
               (x + 106, y + 30)], fill=(120, 80, 50))
    d.line([(x + 122, y + 18), (x + 122, y + 2)], fill=INK, width=2)
    d.polygon([(x + 122, y + 2), (x + 138, y + 12), (x + 122, y + 12)],
              fill=WHITE)
    d.text((x + w - 62, y + h - 24), "224", font=serif_b(20), fill=WHITE)

def scene_7(d, x, y, w, h):   # vintage film camera + spotlight + film strip
    _sky(d, x, y, w, h, (40, 36, 44))
    d.polygon([(x + 150, y + 4), (x + 200, y + 4), (x + w, y + h),
               (x + 150, y + h)], fill=(90, 84, 100))
    d.polygon([(x + 60, y + 4), (x + 110, y + 4), (x + 90, y + h),
               (x + 40, y + h)], fill=(70, 64, 80))
    d.rectangle([x + 96, y + 16, x + 150, y + 34], fill=(60, 58, 66))
    d.ellipse([x + 150, y + 18, x + 170, y + 32], fill=(180, 180, 190))
    d.ellipse([x + 154, y + 22, x + 166, y + 28], fill=(40, 40, 48))
    d.line([(x + 122, y + 34), (x + 110, y + h)], fill=INK, width=3)
    d.line([(x + 122, y + 34), (x + 136, y + h)], fill=INK, width=3)
    d.rectangle([x + 6, y + h - 12, x + 70, y + h - 2], fill=INK)
    for i in range(4):
        d.rectangle([x + 12 + i * 15, y + h - 10, x + 20 + i * 15,
                     y + h - 4], fill=WHITE)
    d.text((x + w - 48, y + h - 26), "93", font=serif_b(20), fill=GOLD)

def scene_8(d, x, y, w, h):   # satellite, orbit ring, small flash
    _sky(d, x, y, w, h, (8, 14, 30))
    _stars(d, x, y, w, h, n=18, seed=21)
    d.ellipse([x + 10, y + 6, x + 190, y + 46], outline=(120, 160, 210),
              width=2)
    d.rectangle([x + 96, y + 12, x + 126, y + 24], fill=(150, 160, 175))
    d.rectangle([x + 60, y + 15, x + 96, y + 21], fill=(30, 80, 160))
    d.rectangle([x + 126, y + 15, x + 162, y + 21], fill=(30, 80, 160))
    d.ellipse([x + 106, y + 26, x + 116, y + 32], fill=GOLD)
    d.ellipse([x + 176, y + 30, x + 184, y + 38], fill=(255, 220, 120))
    d.line([(x + 176, y + 26), (x + 184, y + 42)], fill=(255, 220, 120),
           width=2)
    d.line([(x + 184, y + 26), (x + 176, y + 42)], fill=(255, 220, 120),
           width=2)

def scene_9(d, x, y, w, h):   # tanker on blue sea, barrel, rising arrow
    _sky(d, x, y, w, h, (150, 190, 220))
    d.rectangle([x, y + 28, x + w, y + h], fill=(30, 90, 150))
    d.rectangle([x + 20, y + 22, x + 150, y + 36], fill=(40, 40, 48))
    d.rectangle([x + 120, y + 12, x + 140, y + 22], fill=(40, 40, 48))
    d.rectangle([x + 160, y + 26, x + 182, y + 44], fill=(176, 124, 0))
    d.rectangle([x + 160, y + 32, x + 182, y + 34], fill=(120, 80, 0))
    d.line([(x + 192, y + 34), (x + 222, y + 10)], fill=RED, width=3)
    d.polygon([(x + 222, y + 6), (x + 228, y + 16), (x + 214, y + 16)],
              fill=RED)
    d.text((x + 60, y + 2), "$96", font=serif_b(20), fill=NAVY)

def scene_10(d, x, y, w, h):  # rocket lifting off, flame + smoke, stars
    _sky(d, x, y, w, h, (12, 18, 40))
    _stars(d, x, y, w, 30, n=16, seed=33)
    d.ellipse([x + 70, y + h - 22, x + 170, y + h + 6], fill=(200, 200, 205))
    d.polygon([(x + 108, y + 2), (x + 118, y + 14), (x + 108, y + 14)],
              fill=RED)
    d.rectangle([x + 108, y + 14, x + 132, y + 34], fill=WHITE)
    d.polygon([(x + 108, y + 34), (x + 100, y + 42), (x + 108, y + 42)],
              fill=RED)
    d.polygon([(x + 132, y + 34), (x + 140, y + 42), (x + 132, y + 42)],
              fill=RED)
    d.polygon([(x + 112, y + 42), (x + 128, y + 42), (x + 120, y + h - 8)],
              fill=(255, 170, 40))
    d.polygon([(x + 116, y + 42), (x + 124, y + 42), (x + 120, y + h - 14)],
              fill=(255, 230, 120))
    d.text((x + 148, y + 28), "NVS-03", font=sans_b(11), fill=WHITE)

def scene_11(d, x, y, w, h):  # Capitol dome silhouette + gavel
    _sky(d, x, y, w, h, (232, 220, 200))
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(120, 130, 120))
    d.rectangle([x + 70, y + 26, x + 170, y + h - 10], fill=(240, 238, 230))
    d.pieslice([x + 100, y + 2, x + 140, y + 34], 180, 360,
               fill=(200, 200, 195))
    d.rectangle([x + 116, y - 2, x + 124, y + 6], fill=(200, 200, 195))
    for i in range(4):
        cx = x + 80 + i * 22
        d.rectangle([cx, y + 30, cx + 8, y + h - 10], fill=(200, 200, 195))
    d.rectangle([x + w - 52, y + 10, x + w - 12, y + 18], fill=(120, 80, 50))
    d.line([(x + w - 32, y + 18), (x + w - 32, y + 40)], fill=(120, 80, 50),
           width=3)
    d.text((x + 8, y + h - 24), "$1.5tn", font=serif_b(18), fill=NAVY)

def scene_12(d, x, y, w, h):  # courthouse columns + scales + smartphone
    _sky(d, x, y, w, h, (214, 222, 232))
    d.rectangle([x + 20, y + 10, x + 150, y + h - 6], fill=(240, 238, 230))
    d.polygon([(x + 14, y + 10), (x + 85, y - 2), (x + 156, y + 10)],
              fill=(200, 200, 195))
    for i in range(4):
        cx = x + 32 + i * 28
        d.rectangle([cx, y + 14, cx + 10, y + h - 6], fill=(210, 208, 200))
    d.line([(x + 190, y + 8), (x + 190, y + 34)], fill=INK, width=2)
    d.line([(x + 172, y + 12), (x + 208, y + 12)], fill=INK, width=2)
    d.line([(x + 172, y + 12), (x + 166, y + 24)], fill=INK, width=1)
    d.line([(x + 172, y + 12), (x + 178, y + 24)], fill=INK, width=1)
    d.line([(x + 208, y + 12), (x + 202, y + 24)], fill=INK, width=1)
    d.line([(x + 208, y + 12), (x + 214, y + 24)], fill=INK, width=1)
    d.rectangle([x + 196, y + 34, x + 214, y + h - 4], fill=INK)
    d.rectangle([x + 199, y + 37, x + 211, y + h - 8], fill=(120, 200, 240))

def scene_13(d, x, y, w, h):  # storm clouds, rain, flooded street, palm
    _sky(d, x, y, w, h, (60, 70, 84))
    d.ellipse([x + 6, y + 2, x + 90, y + 22], fill=(40, 46, 58))
    d.ellipse([x + 70, y - 2, x + 160, y + 18], fill=(30, 36, 48))
    d.ellipse([x + 150, y + 4, x + 230, y + 22], fill=(40, 46, 58))
    for i in range(10):
        rx = x + 12 + i * 22
        d.line([(rx, y + 24), (rx - 4, y + 36)], fill=(150, 180, 220),
               width=2)
    d.rectangle([x, y + 36, x + w, y + h], fill=(70, 110, 140))
    d.line([(x + 40, y + 30), (x + 40, y + 44)], fill=(60, 50, 40), width=3)
    for dx, dy in ((-14, -8), (12, -10), (-6, -14), (16, -4)):
        d.line([(x + 40, y + 30), (x + 40 + dx, y + 30 + dy)],
               fill=(50, 110, 60), width=2)
    d.polygon([(x + w - 34, y + 8), (x + w - 16, y + 26), (x + w - 52, y + 26)],
              fill=GOLD)
    d.text((x + w - 30, y + 12), "!", font=sans_b(14), fill=INK)

SCENES = {2: scene_2, 3: scene_3, 4: scene_4, 5: scene_5, 6: scene_6,
          7: scene_7, 8: scene_8, 9: scene_9, 10: scene_10, 11: scene_11,
          12: scene_12, 13: scene_13}

CARDS = [
    dict(n=2, kicker="OMAHA, AMERICA \u00b7 OBITUARY", tag="CONFIRMED",
         head="Warren Buffett dies at 96",
         deck="Tributes pour in for the \u2018Oracle of Omaha\u2019. Berkshire: "
              "he died peacefully.",
         src="Died Tue 1 Dec \u00b7 Berkshire \u00b7 Reuters \u00b7 AP"),
    dict(n=3, kicker="KYIV, UKRAINE \u00b7 WAR", tag="REPORTED",
         head="Russian strikes kill 24 across Ukraine",
         deck="German embassy hit in Kyiv; Zelensky decries strikes. "
              "Germany vows support.",
         src="Wed 2 Dec \u00b7 Reuters \u00b7 BBC"),
    dict(n=4, kicker="NEW DELHI \u00b7 POLITICS", tag="CONFIRMED",
         head="Lok Sabha passes Delimitation Bill",
         deck="363 votes. Parliament grows 790 to 850 seats, with a "
              "33% women\u2019s quota.",
         src="Thu 3 Dec \u00b7 Reuters \u00b7 Jagran Josh"),
    dict(n=5, kicker="GAZA \u00b7 WAR", tag="REPORTED",
         head="Israeli strike kills two MSF staff at Gaza clinic",
         deck="MSF confirms the deaths; UN says Israel committed war "
              "crimes in Lebanon.",
         src="Thu 3 Dec \u00b7 MSF \u00b7 UN"),
    dict(n=6, kicker="OFF MAURITANIA \u00b7 MIGRATION", tag="REPORTED",
         head="Migrant boat sinks; 224 dead",
         deck="Hundreds feared dead in one of the year\u2019s worst boat "
              "disasters.",
         src="Thu 3 Dec \u00b7 AFP \u00b7 Reuters"),
    dict(n=7, kicker="LONDON \u00b7 OBITUARY", tag="CONFIRMED",
         head="Michael Caine dies at 93",
         deck="Two-time Oscar winner, close to 200 films. Nolan leads "
              "the tributes.",
         src="Died Tue 1 Dec \u00b7 BBC \u00b7 AP \u00b7 People"),
    dict(n=8, kicker="LOW EARTH ORBIT \u00b7 SPACE", tag="REPORTED",
         head="China tested a space weapon in orbit, Pentagon confirms",
         deck="Reuters: four sources. Late-October test, a few hundred "
              "km up, alarmed the US.",
         src="Thu 3 Dec \u00b7 Reuters \u00b7 Pentagon"),
    dict(n=9, kicker="STRAIT OF HORMUZ \u00b7 ENERGY", tag="REPORTED",
         head="Brent crude tops $96 on Hormuz fears",
         deck="Shipping anxiety after last week\u2019s mine claims; threat "
              "stays \u2018severe\u2019.",
         src="Thu 3 Dec \u00b7 Reuters \u00b7 JMIC"),
    dict(n=10, kicker="SRIHARIKOTA, INDIA \u00b7 SPACE", tag="CONFIRMED",
         head="ISRO launches GSLV-F18 with NVS-03",
         deck="Nav satellite strengthens India\u2019s indigenous NavIC "
              "system across South Asia.",
         src="Thu 3 Dec \u00b7 ISRO"),
    dict(n=11, kicker="WASHINGTON \u00b7 POLITICS", tag="REPORTED",
         head="Trump urges $1.5tn military budget",
         deck="Also: no Iran deal needed, blockade stays; court hears "
              "the AR-15 ban case.",
         src="Thu 3 Dec \u00b7 Reuters \u00b7 AP"),
    dict(n=12, kicker="NEW YORK \u00b7 TECH", tag="REPORTED",
         head="OpenAI countersues Apple over trade secrets",
         deck="Countersuit alleges trade-secret theft; Big Tech\u2019s "
              "legal fight widens.",
         src="Thu 3 Dec \u00b7 Reuters"),
    dict(n=13, kicker="LOS ANGELES \u00b7 WEATHER", tag="OFFICIAL",
         head="Flash-flood warnings as storm nears",
         deck="Life-threatening floods feared as a powerful winter storm "
              "nears California.",
         src="Thu 3 Dec \u00b7 NWS"),
]

def draw_card(d, card, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=LINE, width=1)
    sh = 50
    SCENES[card["n"]](d, x + 1, y + 1, w - 2, sh)
    num_circle(d, x + 15, y + 15, card["n"])
    chip_w = int(tw(card["tag"], sans_b(8))) + 10
    chip(d, x + w - chip_w - 6, y + 8, card["tag"], TAGC[card["tag"]],
         size=8)
    ty = y + sh + 5
    d.text((x + 8, ty), card["kicker"], font=sans_b(9), fill=RED)
    ty += 12
    ty = draw_lines(d, x + 8, ty,
                    wrap(card["head"], serif_b(13), w - 16),
                    serif_b(13), INK, 15)
    ty = draw_lines(d, x + 8, ty + 1,
                    wrap(card["deck"], serif(10), w - 16),
                    serif(10), INK, 12)
    d.text((x + 8, y + h - 13), card["src"], font=serif_it(9), fill=GREY)

def draw_cards(d):
    cw, ch, gx, gy = 243, 135, 8, 5
    for i, card in enumerate(CARDS):
        row, col = divmod(i, 4)
        x = M + col * (cw + gx)
        y = 422 + row * (ch + gy)
        draw_card(d, card, x, y, cw, ch)

# ---- ALSO list -----------------------------------------------------------
ALSO = [
    (14, "Kyiv", "UN report \u2014 Israel committed war crimes in Lebanon", "UN"),
    (15, "Washington", "Schumer survives leadership challenge", "AP"),
    (16, "Jerusalem", "Eisenkot close to forming coalition as PM", "Haaretz"),
    (17, "London", "BBC reviews its Israel-Palestine coverage", "BBC"),
    (18, "Turin", "Sinner to have knee surgery, out of Australian Open", "ATP"),
    (19, "Oxford", "Word of the Year 2026 is \u2018slopaganda\u2019", "OUP"),
    (20, "New York", "Pantone names \u2018Aqua Splash\u2019 2027 Colour", "Pantone"),
    (21, "Reading", "November first month over 2\u00b0C pre-industrial", "Copernicus"),
    (22, "Washington", "Hackers breach USAF Cloud One platform", "USAF"),
    (23, "Guwahati", "India\u2013NZ 2nd Test drawn, series 0\u20130", "BCCI"),
    (24, "Mumbai", "Sensex falls 852 to 83,630; Nifty 25,670", "BSE"),
    (25, "Mumbai", "Tata Sons in \u20b911,500 cr Air India infusion", "Tata"),
    (26, "Tel Aviv", "Nvidia plans 200,000+ GPU buildout in Israel", "Nvidia"),
    (27, "Kinshasa", "DR Congo halts cobalt exports to lift prices", "Reuters"),
    (28, "Kalahari", "41 elephants die in Botswana reserve", "BBC"),
    (29, "California", "World\u2019s largest wildlife ecoduct opens", "Caltrans"),
    (30, "Myanmar", "Bus crash kills 24, incl. students", "AFP"),
    (31, "Dhaka", "Hasina sets 16 Dec for Bangladesh return", "Dhaka"),
    (32, "Sanaa", "Saudi coalition destroys missile launch pad", "SPA"),
    (33, "Paris", "Assad adviser extradited over chemical case", "Paris"),
    (34, "Paris", "France poverty rate highest since 1996", "INSEE"),
    (35, "Sacramento", "California sues Kalshi over betting", "AG"),
    (36, "Dallas", "Dire-wolf pups Baer and Ghost; pack now five", "Colossal"),
    (37, "Paris", "Gaia data release 4 unveiled by ESA", "ESA"),
    (38, "Washington", "US weighs new Arctic strategy", "Reuters"),
    (39, "Washington", "Rubio warns Ukraine war may spread", "State Dept"),
    (40, "Santiago", "Chile frees French athletes in geoglyph case", "Santiago"),
    (41, "Orange County", "John Wayne name stripped from airport", "County"),
    (42, "Washington", "House sends permitting overhaul to president", "House"),
    (43, "Washington", "Trump \u2014 no Iran deal needed, blockade stays", "W.House"),
    (44, "Colombia", "British runner critical after road crash", "BBC"),
    (45, "La Paz", "Tear gas on third day of drivers\u2019 strike", "AFP"),
]

def draw_also(d):
    d.text((M, 846), "ALSO ON THURSDAY 3 DECEMBER", font=sans_b(11),
           fill=RED)
    right = "32 more dated stories, each with its outlet"
    d.text((W - M - tw(right, sans(9)), 848), right, font=sans(9),
           fill=GREY)
    hline(d, M, W - M, 863)
    col_w = 326
    col_x = [M, M + col_w + 10, M + 2 * (col_w + 10)]
    f_num, f_pl, f_tx, f_src = sans_b(8), sans_b(8), sans(8), sans(8)
    for ci in range(3):
        items = ALSO[ci * 11:(ci + 1) * 11]
        for ri, (n, place, head, src) in enumerate(items):
            y = 867 + ri * 8.75
            x = col_x[ci]
            d.text((x, y), str(n), font=f_num, fill=RED)
            x += tw(str(n), f_num) + 3
            d.text((x, y), place + ":", font=f_pl, fill=INK)
            x += tw(place + ":", f_pl) + 3
            d.text((x, y), head, font=f_tx, fill=INK)
            x += tw(head, f_tx) + 3
            d.text((x, y), "(" + src + ")", font=f_src, fill=GREY)

# ---- DATE CHECK + footer ---------------------------------------------------
def draw_datecheck(d):
    d.rectangle([M, 966, W - M, 1000], outline=RED, width=2)
    lines = [
        ("DATE CHECK \u2014 Buffett died Tue 1 Dec; Caine died Tue 1 Dec "
         "\u2014 the tributes, not the deaths, lead Thu 3 Dec."),
        ("Kyiv strikes were Wed 2 Dec; the toll update came Thu 3 Dec. "
         "Everything else here happened or was first reported Thu 3 Dec."),
        ("Left out: Aleutian quake 29 Nov \u00b7 Mexico quake 30 Nov \u00b7 "
         "Canada cyberattack 1 Dec \u00b7 S. Africa funeral fraud 2 Dec. "
         "Unproven: Iran\u2013Starlink claim; space-weapon details rest on "
         "four unnamed sources."),
    ]
    y = 968
    for ln in lines:
        f, _ = fit_font(ln, sans, W - 2 * M - 16, 9, 8)
        d.text((M + 8, y), ln, font=f, fill=INK)
        y += 10.5

def draw_footer(d):
    d.rectangle([0, 1000, W, H], fill=NAVY)
    parts = [("OFFICIAL", "an authority\u2019s own word or count"),
             ("CONFIRMED", "two or more outlets"),
             ("REPORTED", "one outlet or monitor"),
             ("CLAIM", "one side\u2019s word, unverified")]
    x = M
    f = sans(8)
    for tag, desc in parts:
        x = chip(d, x, 1008, tag, TAGC[tag], size=7, pad_x=4, h=11)
        x += 4
        d.text((x, 1009), desc, font=f, fill=WHITE)
        x += int(tw(desc, f)) + 8
        if tag != "CLAIM":
            d.text((x, 1009), "\u00b7", font=f, fill=WHITE)
            x += int(tw("\u00b7", f)) + 8
    tail = "times UTC \u00b7 drawings made in code"
    d.text((W - M - tw(tail, f), 1009), tail, font=f, fill=WHITE)

# ---- main ------------------------------------------------------------------
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_top(d)
    draw_hero(d)
    draw_map(d)
    draw_cards(d)
    draw_also(d)
    draw_datecheck(d)
    draw_footer(d)
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    img.save(os.path.join(out, "entry.png"))

if __name__ == "__main__":
    main()
