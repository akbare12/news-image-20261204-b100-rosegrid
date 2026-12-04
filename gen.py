#!/usr/bin/env python3
"""Render Friday 4 December 2026 world news as one 1024x1024 image.

Rose-grid geometry: dark rose masthead on top, ALSO column on the left,
world map in the centre, timeline / date-check strip on the right,
three lead cards (stories 10, 6, 3) under the map and ten story cards
below them. 41 stories, 13 illustrated scenes.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
INK = (43, 18, 24)
ROSE = (122, 28, 52)
ROSE_D = (84, 16, 36)
ROSE_M = (168, 50, 79)
PINK = (238, 196, 204)
CREAM = (250, 243, 233)
PAPER = (255, 251, 244)
GOLD = (214, 154, 52)
TEAL = (31, 106, 110)
SLATE = (84, 92, 110)
LINE = (216, 178, 186)

FD = "/usr/share/fonts/truetype/dejavu/"
def font(name, size):
    try:
        return ImageFont.truetype(FD + name, size)
    except OSError:
        return ImageFont.load_default()

def sans(size, bold=False):
    return font("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)

def serif(size):
    return font("DejaVuSerif-Bold.ttf", size)

def wrap(d, text, f, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=f) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def block(d, x, y, text, f, width, fill, leading=None, max_lines=None):
    lines = wrap(d, text, f, width)
    if max_lines:
        lines = lines[:max_lines]
    step = leading or (f.size + 2)
    for i, ln in enumerate(lines):
        d.text((x, y + i * step), ln, font=f, fill=fill)
    return y + len(lines) * step

def card(d, box, fill=PAPER, outline=LINE, width=1, radius=8):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def badge(d, cx, cy, num, fill=ROSE):
    r = 11
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=fill, width=2)
    t = str(num)
    f = sans(11, True)
    d.text((cx - d.textlength(t, font=f) / 2, cy - 7), t, font=f, fill=fill)

# num, tag, headline, deck, source, scene, scene colour
MAIN = [
 (1, "INDONESIA · PAPUA · OFFICIAL", "62 dead in Papua, 2 in Kendari",
  "Police Fri: unrest toll 64, 69 hurt, 11,111 displaced; Wamena 39 dead. Riots mainly 1-2 Dec.",
  "Reuters · AP", "mountain", (146, 64, 44)),
 (2, "RUSSIA · SAROV · OFFICIAL", "5 killed at nuclear-arms centre",
  "Thu-night blast disclosed Fri: gunpowder charge, non-nuclear site, radiation normal.",
  "Reuters · AP", "atom", (70, 74, 120)),
 (3, "UKRAINE · WAR · REPORTED", "Kyiv hits Sverdlov explosives plant",
  "Overnight to Fri, Dzerzhinsk; 53rd GRAU arsenal also targeted, two plants damaged.",
  "Reuters · Ukraine General Staff", "factory", (176, 92, 32)),
 (4, "GAZA · AID · REPORTED", "Camps are 'disaster zones'",
  "Winter committee Fri urges move to higher ground; 22,500 tents flooded or damaged (Thu).",
  "Anadolu · ANTARA", "tent", (52, 110, 96)),
 (5, "IRAN · HORMUZ · CLAIM", "IRGC: 3 tankers hit mines, burned",
  "CLAIM, unverified: 2 north of Khasab, 1 near Musandam overnight; no names or casualties.",
  "AP · Arab News", "tanker", (28, 84, 116)),
 (6, "RUSSIA · UK/FRANCE · CONFIRMED", "Transcript row escalates",
  "Burnham-Macron call: UK envoy Casey says fake Fri; Paris summons Russian official.",
  "Reuters · AP", "phone", (96, 52, 116)),
 (7, "UNITED STATES · JOBS · OFFICIAL", "Payrolls fall 6,000 in November",
  "Released Fri vs +90,000 expected; jobless 4.0% as workforce shrank; Oct revised +144,000.",
  "Reuters · BLS", "chartdown", (44, 96, 140)),
 (8, "INDIA · RATES · OFFICIAL", "RBI hikes repo rate to 6.00%",
  "+50bp Fri, MPC 5-1; Oct inflation 6.09%, above 6% cap; calibrated tightening stays.",
  "RBI · Reuters", "bank", (150, 104, 28)),
 (9, "MARKETS · CRYPTO · TODAY", "Bitcoin tests $50,000",
  "Fri snapshot about $51,100, lowest since Aug 2024; US spot ETFs lost $715.6m Thu.",
  "CoinDesk · Reuters", "coin", (188, 128, 24)),
 (10, "TECH · OPENAI · REPORTED", "OpenAI revenue flat near $50bn",
  "WSJ Fri: flat about 2 months, near 20% under Q4 target; Nvidia -4% early.",
  "WSJ · Investopedia", "chip", (36, 110, 104)),
 (11, "SOUTH KOREA · COURTS", "Yoon sentence cut: 30 to 23 years",
  "Seoul appeals court Fri, North Korea drone case; Kim Yong-hyun 23y, Yeo In-hyung 10y.",
  "Reuters · Yonhap", "scales", (104, 72, 44)),
 (12, "NORTH KOREA · SUBMARINE", "Nuclear sub exterior nearing done",
  "Seoul intel Fri: 8,700-ton boat in final stage; reactor and service date unclear.",
  "Reuters · Yonhap", "sub", (40, 76, 96)),
 (13, "SAUDI ARABIA · HOUTHI", "Saudi intercepts Houthi missile",
  "Cruise missile toward Riyadh Fri, 2nd straight night; 4 hurt by debris was Thu.",
  "Al Jazeera · Gulf News/SPA", "missile", (140, 60, 60)),
]
BY_NUM = {s[0]: s for s in MAIN}
LEADS = [10, 6, 3]
CARDS = [1, 2, 4, 5, 7, 8, 9, 11, 12, 13]
ALSO = [
 "OECD lifts world growth to 3.2% in 2026, 3.3% in 2027-28 - OECD · Reuters",
 "EU anti-subsidy duties: China tyres 23.89-24.01%, thermal paper 28.8-70.5% - Reuters · MLex",
 "Mercosur leaders meet in Montevideo amid Milei-Lula tension - Reuters · CNA",
 "Abby Choi ex-husband and two ex-in-laws jailed for life, Hong Kong - AP · BBC",
 "Ethiopia amended constitution takes effect 8 Dec, proclaimed Fri - Fana · EBC",
 "Paris 'shadow fleet' conference, about 40 countries, led by France/UK - Reuters · Le Monde",
 "Estonia warns it would close Baltic to Russia if Russia attacks EU/NATO - RND · DW",
 "Kyiv day of mourning Fri; sometimes 700MW for 1,600MW need - Reuters · SRN",
 "Bodies of 4 Syrian officers reach Damascus; died Thu in Saudi - SANA · MEE",
 "Trump: Putin unlikely at Florida G20 14-15 Dec, Russia sends senior official - AP · NYP",
 "Bolton sentencing Fri 09:30 EST; prosecutors seek 5 years, $2.25m - Reuters · AP",
 "Japan weighs 5-year defence budget about ¥70tn ($439bn), undecided - Reuters",
 "France to back Tesla assisted-driving authorisation in EU - Reuters",
 "Six EU public banks plan at least €500m defence infrastructure funds - Reuters · Euronext",
 "Tesla sends assisted-driving upgrade to some China models Fri - Reuters · CarNewsChina",
 "Kioxia files draft US listing, buyback up to 25% for ¥2.2tn - Reuters · Morningstar",
 "AirAsia mandatory carbon surcharge RM2-RM15 from 15 Jan - Reuters · AFP",
 "Sensex closes +429.57 (0.52%) at 83,796.94; Nifty 25,698.90 - BusinessLine · TradeBrains",
 "STOXX 600 opens -0.25% at 654.91 after six rising sessions - Reuters · Sharecast",
 "Brent about $93, gold about $3,735/oz in Fri snapshot - Moneycontrol · BusinessLine",
 "Verstappen fastest Abu Dhabi FP1, 1:26.381; Leclerc +0.254 - BBC · F1i",
 "Real Madrid extend captain Valverde to 30 June 2031 - Real Madrid · Reuters",
 "Andhra chase 204/5 to beat Punjab, first SMAT final - IANS · UniqueScores",
 "KL Rahul replaces Shreyas Iyer as India ODI vice-captain - Reuters · ESPNcricinfo",
 "Captain Amarinder Singh quits BJP, rejoins Congress after 5 years - BusinessLine",
 "Kenyan mother home after Saudi lashing sentence voided 28 Nov - People Daily",
 "M5.3 quake 12:47 UTC, 113km NW of Lata, Solomon Islands - USGS",
 "Baroda beat Vidarbha by 7 wickets, face Andhra in Sunday final - Hollywoodbets",
]

TIMELINE = [
 ("OVERNIGHT", "Ukraine strikes Sverdlov plant; IRGC claims 3 Hormuz tankers mined."),
 ("09:30 EST", "John Bolton sentencing hearing; 5 years sought."),
 ("12:47 UTC", "M5.3 earthquake NW of Lata, Solomon Islands."),
 ("FRIDAY", "US payrolls -6,000; RBI +50bp to 6.00%; Bitcoin tests $50,000."),
 ("FRIDAY", "Papua toll updated to 64; Gaza camps called disaster zones."),
 ("NIGHT", "Saudi intercepts Houthi cruise missile, 2nd straight night."),
]

DATE_CHECK = ("NOT Friday news, excluded: Thu 3 Dec Kyiv mall strike (4 dead), "
  "González back in Venezuela, Carney emissions admission, WMO El Niño warning, "
  "22,500 Gaza tents figure, one-tanker Hormuz claim, Houthi debris hurt 4. "
  "Wed 2 Dec: Gaza child drowned. Earlier events above carry their own dates.")

def scene(d, box, kind, colour):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=7, fill=colour)
    for i in range(4):  # rose-grid hatch over the scene
        yy = y0 + 10 + i * max(8, (y1 - y0 - 16) // 3)
        d.line([x0 + 5, yy, x1 - 5, yy], fill=(255, 255, 255), width=1)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    w, h = x1 - x0, y1 - y0
    white, dark, gold = (255, 248, 238), (30, 20, 26), (246, 196, 84)
    d.ellipse([cx - 13, y0 + 6, cx + 13, y0 + 32], fill=gold)  # sun / disc
    if kind == "mountain":
        d.polygon([(x0 + 6, y1 - 8), (cx - 12, cy - 8), (cx + 8, y1 - 8)], fill=dark)
        d.polygon([(cx - 4, y1 - 8), (cx + 16, cy - 16), (x1 - 6, y1 - 8)], fill=white)
        d.polygon([(cx + 9, cy - 6), (cx + 16, cy - 16), (cx + 23, cy - 6)], fill=gold)
    elif kind == "atom":
        for a in (0, 60, 120):
            import math
            pts = []
            for t in range(0, 360, 12):
                r = math.radians(t); s = math.radians(a)
                px, py = 26 * math.cos(r), 10 * math.sin(r)
                pts.append((cx + px * math.cos(s) - py * math.sin(s),
                            cy + 8 + px * math.sin(s) + py * math.cos(s)))
            d.line(pts + [pts[0]], fill=white, width=2)
        d.ellipse([cx - 5, cy + 3, cx + 5, cy + 13], fill=gold)
    elif kind == "factory":
        d.rectangle([x0 + 12, cy + 2, x1 - 12, y1 - 8], fill=dark)
        d.rectangle([x0 + 16, cy - 22, x0 + 26, cy + 4], fill=white)
        d.rectangle([x1 - 28, cy - 16, x1 - 18, cy + 4], fill=white)
        for i in range(3):
            d.rectangle([x0 + 16 + i * 16, cy + 10, x0 + 26 + i * 16, cy + 20], fill=gold)
        d.polygon([(cx, cy - 26), (cx + 7, cy - 12), (cx + 16, cy - 14),
                   (cx + 8, cy - 4), (cx + 12, cy + 6), (cx, cy - 2),
                   (cx - 12, cy + 6), (cx - 8, cy - 4), (cx - 16, cy - 14),
                   (cx - 7, cy - 12)], fill=(255, 120, 40))
    elif kind == "tent":
        for dx in (-24, 2):
            d.polygon([(cx + dx - 14, y1 - 10), (cx + dx, cy - 4), (cx + dx + 14, y1 - 10)], fill=white)
            d.polygon([(cx + dx - 5, y1 - 10), (cx + dx, cy + 6), (cx + dx + 5, y1 - 10)], fill=dark)
        for i in range(6):
            sx = x0 + 10 + i * (w - 20) // 5
            d.line([sx, y0 + 8, sx - 5, y0 + 22], fill=(170, 220, 235), width=2)
    elif kind == "tanker":
        d.polygon([(x0 + 8, cy + 8), (x1 - 8, cy + 8), (x1 - 18, y1 - 12), (x0 + 18, y1 - 12)], fill=dark)
        d.rectangle([x0 + 16, cy - 2, x1 - 24, cy + 8], fill=white)
        d.rectangle([x1 - 30, cy - 16, x1 - 16, cy - 2], fill=gold)
        for i in range(3):
            yy = y1 - 8 + i * 3
            d.line([x0 + 8, yy, x1 - 8, yy], fill=(150, 205, 225), width=2)
        d.ellipse([cx - 6, cy + 16, cx + 6, cy + 28], fill=(255, 90, 60))
    elif kind == "phone":
        d.rounded_rectangle([cx - 15, y0 + 8, cx + 15, y1 - 8], radius=5, fill=white)
        for i in range(4):
            yy = y0 + 20 + i * 11
            d.line([cx - 10, yy, cx + 10 - (i % 2) * 6, yy], fill=dark, width=2)
        d.line([cx - 10, y1 - 16, cx + 2, y1 - 16], fill=ROSE, width=3)
    elif kind == "chartdown":
        d.line([x0 + 10, y1 - 10, x0 + 10, y0 + 10], fill=white, width=2)
        d.line([x0 + 10, y1 - 10, x1 - 8, y1 - 10], fill=white, width=2)
        pts = [(x0 + 14, cy - 18), (cx - 12, cy - 8), (cx + 2, cy - 14), (x1 - 14, cy + 12)]
        d.line(pts, fill=gold, width=4)
        d.polygon([(x1 - 14, cy + 18), (x1 - 22, cy + 6), (x1 - 6, cy + 8)], fill=gold)
    elif kind == "bank":
        d.polygon([(x0 + 10, cy - 12), (cx, y0 + 10), (x1 - 10, cy - 12)], fill=white)
        for i in range(4):
            xx = x0 + 16 + i * (w - 36) // 3
            d.rectangle([xx, cy - 8, xx + 6, y1 - 16], fill=white)
        d.rectangle([x0 + 10, y1 - 14, x1 - 10, y1 - 8], fill=gold)
        d.text((cx - 9, cy - 26), "%", font=sans(17, True), fill=dark)
    elif kind == "coin":
        d.ellipse([cx - 24, cy - 18, cx + 24, cy + 30], fill=gold, outline=white, width=3)
        d.text((cx - 8, cy - 8), "B", font=sans(26, True), fill=dark)
        d.line([x0 + 8, cy - 20, cx - 16, cy - 6, cx + 6, cy - 12, x1 - 8, cy + 16],
               fill=white, width=3)
    elif kind == "chip":
        d.rounded_rectangle([cx - 20, cy - 14, cx + 20, cy + 26], radius=5, fill=dark)
        d.rounded_rectangle([cx - 11, cy - 5, cx + 11, cy + 17], radius=3, outline=gold, width=2)
        for i in range(4):
            xx = cx - 15 + i * 10
            d.line([xx, cy - 22, xx, cy - 14], fill=white, width=3)
            d.line([xx, cy + 26, xx, cy + 34], fill=white, width=3)
            yy = cy - 8 + i * 10
            d.line([cx - 28, yy, cx - 20, yy], fill=white, width=3)
            d.line([cx + 20, yy, cx + 28, yy], fill=white, width=3)
    elif kind == "scales":
        d.line([cx, y0 + 12, cx, y1 - 14], fill=white, width=3)
        d.line([x0 + 14, y0 + 20, x1 - 14, y0 + 20], fill=white, width=3)
        for sx in (x0 + 18, x1 - 18):
            d.line([sx, y0 + 20, sx - 10, cy + 8], fill=white, width=2)
            d.line([sx, y0 + 20, sx + 10, cy + 8], fill=white, width=2)
            d.arc([sx - 13, cy + 2, sx + 13, cy + 20], 0, 180, fill=gold, width=4)
        d.rectangle([cx - 14, y1 - 14, cx + 14, y1 - 8], fill=gold)
    elif kind == "sub":
        d.rounded_rectangle([x0 + 8, cy, x1 - 8, cy + 22], radius=11, fill=dark)
        d.rectangle([cx - 12, cy - 12, cx + 8, cy + 2], fill=dark)
        d.line([cx - 2, cy - 12, cx - 2, cy - 22], fill=white, width=3)
        d.line([cx - 2, cy - 22, cx + 8, cy - 22], fill=white, width=3)
        for i in range(4):
            xx = x0 + 20 + i * 15
            d.ellipse([xx, cy + 7, xx + 7, cy + 14], fill=gold)
        for i in range(3):
            yy = y1 - 10 + i * 3
            d.line([x0 + 8, yy, x1 - 8, yy], fill=(150, 205, 225), width=2)
    elif kind == "missile":
        d.polygon([(x0 + 14, y1 - 12), (cx + 18, cy - 22), (x1 - 10, y0 + 10),
                   (cx + 6, cy - 4)], fill=white)
        d.polygon([(x0 + 14, y1 - 12), (x0 + 26, y1 - 22), (cx - 2, cy + 2)], fill=gold)
        d.ellipse([x1 - 26, y0 + 8, x1 - 8, y0 + 26], fill=(255, 120, 40))
        d.line([x0 + 10, y1 - 8, cx - 6, cy + 16], fill=PINK, width=3)
    else:
        d.ellipse([cx - 18, cy - 14, cx + 18, cy + 22], fill=white)
CONTINENTS = [
 [(3, 28), (7, 16), (16, 10), (25, 11), (29, 17), (26, 25), (23, 31), (19, 38), (15, 35),
  (10, 37), (5, 35)],                                                                             # N America
 [(18, 43), (24, 41), (28, 48), (26, 60), (22, 72), (19, 62), (17, 50)],                         # S America
 [(44, 24), (47, 15), (53, 13), (57, 17), (55, 24), (51, 28), (47, 29), (44, 28)],               # Europe
 [(45, 35), (52, 32), (58, 36), (57, 46), (53, 60), (49, 65), (46, 52), (44, 42)],               # Africa
 [(56, 15), (68, 8), (82, 10), (89, 16), (87, 25), (82, 31), (78, 28), (74, 34), (70, 30),
  (65, 35), (61, 29), (57, 24)],                                                                  # Asia
 [(66, 36), (71, 35), (73, 42), (70, 50), (67, 44)],                                             # India
 [(76, 36), (81, 38), (80, 47), (76, 46)],                                                       # SE Asia
 [(79, 54), (88, 51), (93, 56), (90, 64), (82, 65), (78, 60)],                                   # Australia
 [(86, 45), (94, 43), (97, 47), (90, 50), (85, 48)],                                             # Papua
]
PINS = {1: (92, 46), 2: (64, 16), 3: (56, 21), 4: (54, 34), 5: (63, 41), 6: (47, 19),
        7: (17, 27), 8: (70, 38), 9: (35, 52), 10: (9, 27), 11: (85, 33), 12: (86, 27),
        13: (58, 40)}

def draw_map(d, box):
    x0, y0, x1, y1 = box
    card(d, box, fill=(238, 244, 240), outline=TEAL, width=2, radius=9)
    d.text((x0 + 10, y0 + 6), "WHERE FRIDAY HAPPENED · pins = story numbers",
           font=sans(11, True), fill=TEAL)
    mx0, my0, mx1, my1 = x0 + 8, y0 + 26, x1 - 8, y1 - 8
    for gx in range(1, 10):
        xx = mx0 + (mx1 - mx0) * gx // 10
        d.line([xx, my0, xx, my1], fill=(205, 222, 214), width=1)
    for gy in range(1, 5):
        yy = my0 + (my1 - my0) * gy // 5
        d.line([mx0, yy, mx1, yy], fill=(205, 222, 214), width=1)
    def pt(p):
        return (mx0 + (mx1 - mx0) * p[0] / 100, my0 + (my1 - my0) * p[1] / 76)
    for poly in CONTINENTS:
        d.polygon([pt(p) for p in poly], fill=(196, 160, 140), outline=ROSE_M)
    for num, p in PINS.items():
        px, py = pt(p)
        r = 9
        d.ellipse([px - r, py - r, px + r, py + r], fill=ROSE, outline=(255, 255, 255), width=2)
        t = str(num)
        f = sans(9, True)
        d.text((px - d.textlength(t, font=f) / 2, py - 6), t, font=f, fill=(255, 255, 255))

def story_text(d, x, y, width, story, head_size=13, deck_size=9):
    num, tag, head, deck, src, kind, colour = story
    d.text((x, y), tag, font=sans(8, True), fill=ROSE_M)
    y = block(d, x, y + 11, head, sans(head_size, True), width, INK,
              leading=head_size + 2, max_lines=3)
    y = block(d, x, y + 1, deck, sans(deck_size), width, (70, 52, 58),
              leading=deck_size + 2, max_lines=4)
    d.text((x, y + 1), src, font=sans(8, True), fill=TEAL)
    return y

def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    for gx in range(0, W, 32):  # rose grid under everything
        d.line([gx, 0, gx, H], fill=(242, 226, 216), width=1)
    for gy in range(0, H, 32):
        d.line([0, gy, W, gy], fill=(242, 226, 216), width=1)

    # Masthead
    d.rectangle([0, 0, W, 88], fill=ROSE_D)
    d.rectangle([0, 84, W, 88], fill=GOLD)
    d.text((16, 8), "FRIDAY 4 DECEMBER 2026", font=serif(43), fill=(255, 248, 238))
    d.text((18, 60), "THE WORLD IN ONE PAGE · 41 STORIES · 13 SCENES · EVERY STORY SOURCED",
           font=sans(13, True), fill=PINK)
    d.text((W - 150, 14), "41", font=serif(38), fill=GOLD)
    d.text((W - 150, 56), "stories today", font=sans(12, True), fill=(255, 248, 238))

    # Ticker strip
    d.rectangle([0, 88, W, 114], fill=GOLD)
    ticker = ("PAPUA TOLL 64 · US PAYROLLS -6,000 · RBI 6.00% · BITCOIN TESTS $50,000 · "
              "HORMUZ CLAIM UNVERIFIED · BRENT ~$93 · GOLD ~$3,735")
    f = sans(13, True)
    d.text(((W - d.textlength(ticker, font=f)) / 2, 94), ticker, font=f, fill=INK)

    top, bottom = 118, 994
    # ALSO column, left
    card(d, [10, top, 250, bottom], fill=(74, 20, 38), outline=GOLD, width=2)
    d.rounded_rectangle([10, top, 250, top + 28], radius=8, fill=GOLD)
    d.rectangle([10, top + 18, 250, top + 28], fill=GOLD)
    d.text((18, top + 6), "ALSO FRIDAY · 14-41", font=sans(14, True), fill=INK)
    y = top + 34
    for i, item in enumerate(ALSO):
        num = 14 + i
        d.text((15, y), str(num), font=sans(9, True), fill=GOLD)
        y = block(d, 40, y, item, sans(9), 204, (255, 244, 232), leading=11, max_lines=3)
        y += 3.5
        d.line([16, y - 1, 244, y - 1], fill=(122, 52, 72), width=1)

    # Right strip: timeline, date check, key numbers
    d.rounded_rectangle([774, top, 1014, bottom], radius=9, fill=ROSE_D)
    d.text((786, top + 8), "FRIDAY TIMELINE", font=sans(15, True), fill=GOLD)
    y = top + 32
    for when, what in TIMELINE:
        d.text((786, y), when, font=sans(10, True), fill=PINK)
        y = block(d, 786, y + 12, what, sans(10), 216, (255, 248, 238), leading=11)
        y += 7
    y += 2
    card(d, [784, y, 1004, y + 196], fill=CREAM, outline=GOLD, width=2)
    d.text((792, y + 7), "DATE CHECK", font=sans(15, True), fill=ROSE_D)
    d.text((792, y + 27), "checked, not Friday", font=sans(10, True), fill=ROSE_M)
    block(d, 792, y + 44, DATE_CHECK, sans(10), 204, INK, leading=12)
    y += 208
    d.text((786, y), "KEY NUMBERS", font=sans(15, True), fill=GOLD)
    nums = [("64", "Papua/Kendari toll"), ("-6,000", "US Nov payrolls"),
            ("6.00%", "RBI repo rate"), ("$50k", "Bitcoin test"),
            ("23 yrs", "Yoon sentence"), ("8,700t", "N Korea sub")]
    for i, (big, small) in enumerate(nums):
        nx = 786 + (i % 2) * 112
        ny = y + 24 + (i // 2) * 56
        d.text((nx, ny), big, font=serif(24), fill=(255, 248, 238))
        block(d, nx, ny + 30, small, sans(9, True), 104, PINK, leading=10)
    by = y + 24 + 3 * 56 + 6
    card(d, [784, by, 1004, bottom - 34], fill=(110, 24, 44), outline=PINK, width=1)
    d.text((792, by + 7), "BREADTH", font=sans(13, True), fill=GOLD)
    block(d, 792, by + 27,
          "Asia · Europe · North and South America · Africa · Oceania. "
          "War, diplomacy, jobs, rates, markets, tech, courts, aid, sport.",
          sans(10), 204, (255, 248, 238), leading=12)
    d.text((786, bottom - 24), "Hormuz = CLAIM only", font=sans(11, True), fill=GOLD)

    # Centre: map, leads 10-6-3, ten cards
    draw_map(d, [258, top, 766, 302])
    lead_y, lead_h, lead_w = 308, 162, 164
    for i, num in enumerate(LEADS):
        story = BY_NUM[num]
        x = 258 + i * (lead_w + 8)
        card(d, [x, lead_y, x + lead_w, lead_y + lead_h], outline=ROSE, width=2)
        scene(d, [x + 5, lead_y + 5, x + lead_w - 5, lead_y + 63], story[5], story[6])
        badge(d, x + 18, lead_y + 18, num)
        story_text(d, x + 8, lead_y + 67, lead_w - 16, story, head_size=13, deck_size=9)

    card_y, card_h, card_w = 476, 98, 250
    for i, num in enumerate(CARDS):
        story = BY_NUM[num]
        x = 258 + (i % 2) * (card_w + 8)
        y = card_y + (i // 2) * (card_h + 6)
        card(d, [x, y, x + card_w, y + card_h], outline=LINE, width=1)
        scene(d, [x + 4, y + 4, x + 76, y + card_h - 4], story[5], story[6])
        badge(d, x + 17, y + 17, num)
        story_text(d, x + 82, y + 6, card_w - 88, story, head_size=12, deck_size=9)

    # Footer
    d.rectangle([0, 994, W, H], fill=INK)
    foot = ("Friday developments only; earlier events dated as such · Sources on every card · "
            "Unverified claims labelled CLAIM")
    f = sans(12, True)
    d.text(((W - d.textlength(foot, font=f)) / 2, 1001), foot, font=f, fill=(255, 248, 238))
    img.save("entry.png", optimize=True)

if __name__ == "__main__":
    main()


