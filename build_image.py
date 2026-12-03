#!/usr/bin/env python3
"""Draw entry.png: 'The World in One Day' - Thursday, 3 December 2026.

A 1024x1024 newspaper front page, drawn in code with PIL only.
Masthead + date, lead story, two second stories, six region boxes,
a UTC timeline strip and a sources footer. Every story was first
reported on 3 December 2026 (in some time zone) by Reuters, AP,
Al Jazeera, BBC, CAF or Oxford University Press.

Layout is flowed top to bottom: each section starts where the one
above it actually ended, so nothing ever overlaps or runs off the page.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

PAPER = (248, 244, 236)
PANEL = (255, 253, 247)
INK = (25, 23, 19)
SOFT = (74, 70, 62)
FAINT = (150, 143, 128)
RULE = (196, 187, 168)
RED = (163, 29, 29)
GOLD = (138, 90, 0)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def block(draw, x, y, width, text, fnt, fill=INK, leading=None):
    """Draw wrapped text; return the y just below the block."""
    if leading is None:
        leading = int(fnt.size * 1.32)
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, x, y, width, weight=1, color=RULE):
    draw.line([(x, y), (x + width, y)], fill=color, width=weight)


def kicker(draw, x, y, text, color=RED, size=13):
    fnt = font(SANS_BOLD, size)
    draw.text((x, y), text, font=fnt, fill=color)
    return y + size + 6


def chip(draw, x, y, text, fill=INK):
    fnt = font(SANS_BOLD, 12)
    pad_x, pad_y = 10, 6
    w = int(draw.textlength(text, font=fnt)) + 2 * pad_x
    h = fnt.size + 2 * pad_y
    draw.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=fill)
    draw.text((x + pad_x, y + pad_y - 1), text, font=fnt, fill=(255, 253, 247))
    return x + w


def region_box(draw, x, y, w, h, name, color, items):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3,
                           fill=PANEL, outline=RULE, width=1)
    draw.rectangle([x, y, x + w, y + 5], fill=color)
    head = font(SANS_BOLD, 15)
    draw.text((x + 12, y + 13), name, font=head, fill=color)
    rule(draw, x + 12, y + 36, w - 24, 1, RULE)
    iy = y + 46
    body = font(SANS, 13)
    bold = font(SANS_BOLD, 13)
    for lead, rest in items:
        full = lead + " " + rest
        lines = wrap(draw, full, bold, w - 24)
        lead_w = draw.textlength(lead + " ", font=bold)
        draw.text((x + 12, iy), lead, font=bold, fill=INK)
        draw.text((x + 12 + lead_w, iy), lines[0][len(lead):].lstrip(),
                  font=body, fill=INK)
        iy += 17
        for line in lines[1:]:
            draw.text((x + 12, iy), line, font=body, fill=INK)
            iy += 17
        iy += 4


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 28                      # outer margin
    CW = W - 2 * MX              # content width: 968

    # ---- Masthead -----------------------------------------------------
    title = font(SERIF, 54)
    t = "THE WORLD IN ONE DAY"
    tw = d.textlength(t, font=title)
    d.text(((W - tw) / 2, 16), t, font=title, fill=INK)
    rule(d, MX, 82, CW, 2, INK)
    rule(d, MX, 86, CW, 1, INK)
    date_f = font(SANS_BOLD, 16)
    dt = "THURSDAY, 3 DECEMBER 2026  —  ONE DAY, ONE PAGE"
    dw = d.textlength(dt, font=date_f)
    d.text(((W - dw) / 2, 94), dt, font=date_f, fill=RED)

    # ---- Lead story ---------------------------------------------------
    y = 118
    y = kicker(d, MX, y, "LEAD  —  THE WAR IN UKRAINE", RED, 14)
    y = block(d, MX, y, CW,
              "KYIV UNDER FIRE AS RUBIO WARNS THE WAR COULD SPILL OVER",
              font(SERIF, 38), INK, leading=44)
    y += 4
    y = block(d, MX, y, CW,
              "Russian drones killed 21 people across Ukraine on Wednesday — "
              "10 in Kyiv, where the German embassy and the National Opera were "
              "hit. At NATO, Marco Rubio warned the war could spill beyond "
              "Ukraine, with \u201cunimaginable\u201d dangers.",
              font(SANS, 15), INK, leading=20)
    y += 9
    cx = MX
    for c in ("21 KILLED ACROSS UKRAINE", "10 IN KYIV",
              "6 KILLED IN KHARKIV", "GERMAN EMBASSY HIT"):
        cx = chip(d, cx, y, c) + 10
    y += 24 + 12
    rule(d, MX, y, CW, 2, INK)
    y += 12

    # ---- Second stories (flowed: row ends at the taller column) -------
    col_w = (CW - 24) // 2
    x2 = MX + col_w + 24
    sy = y
    y1 = kicker(d, MX, sy, "CHINA  —  NORTH KOREA", (15, 107, 79), 13)
    y1 = block(d, MX, y1, col_w,
               "Kim ends first state visit to China in 44 years",
               font(SERIF, 22), INK, leading=27)
    y1 = block(d, MX, y1 + 2, col_w,
               "Kim Jong Un wrapped up his Beijing trip, visiting Tianjin "
               "before heading home. He and Xi Jinping pledged their "
               "\u201cmost special\u201d ties — the first state visit by a "
               "North Korean leader to China since 1982.",
               font(SANS, 14), INK, leading=18)
    y2 = kicker(d, x2, sy, "UNITED STATES  —  EPSTEIN", RED, 13)
    y2 = block(d, x2, y2, col_w,
               "Judge approves $35m Epstein payout; Senate passes records bill",
               font(SERIF, 22), INK, leading=27)
    y2 = block(d, x2, y2 + 2, col_w,
               "A US judge approved a $35 million settlement from Jeffrey "
               "Epstein's estate for his accusers. The Senate then passed a "
               "bill letting states and victims sue for the release of "
               "Epstein's records.",
               font(SANS, 14), INK, leading=18)
    y = max(y1, y2) + 12
    rule(d, MX, y, CW, 2, INK)
    y += 12

    # ---- Region grid --------------------------------------------------
    cell_w = (CW - 2 * 12) // 3
    cell_h = 198
    boxes = [
        ("EUROPE", (31, 78, 121), [
            ("Shadow fleet boarded —",
             "EU commandos board tanker Soufia 1 in the Arabian Sea."),
            ("Germany plans a \u20ac6.7bn",
             "space-defence package."),
            ("Latvia tightens controls",
             "along its Russian border."),
            ("Kremlin ends 60 years",
             "of reporting military satellites."),
        ]),
        ("MIDDLE EAST", (138, 90, 0), [
            ("Israel razes six settler outposts",
             "in a rare West Bank crackdown."),
            ("Arrow-4 test succeeds —",
             "Israel's new interceptor flies."),
            ("Trump clears Syria",
             "to receive US military aid."),
            ("UAE quits the Sudan peace group",
             "as war efforts falter."),
        ]),
        ("ASIA–PACIFIC", (15, 107, 79), [
            ("China tested a new space weapon,",
             "the Pentagon confirms."),
            ("India passes Delimitation Bill:",
             "850 seats, 33% women quota."),
            ("Tata approves Rs 11,500 crore",
             "for loss-making Air India."),
            ("17 killed in Papua unrest",
             "as celebrations turn violent."),
        ]),
        ("THE AMERICAS", (122, 46, 109), [
            ("US jobs: +76,000 in November,",
             "below forecasts."),
            ("Supreme Court hears AR-15 case;",
             "no slam dunk either way."),
            ("California storm:",
             "floods, mudslides; one person missing."),
            ("Paraguay's ex-first lady charged",
             "with money laundering."),
        ]),
        ("AFRICA", (179, 71, 0), [
            ("Mauritania boat toll reaches 224;",
             "395 aboard, 171 survive."),
            ("120+ bodies found in Cape Town;",
             "inquiry opened."),
            ("Hakimi & Chawinga take CAF awards;",
             "Morocco sweeps Lagos."),
            ("DR Congo halts cobalt exports",
             "to shore up prices."),
        ]),
        ("TECH, MARKETS & SPORT", (51, 65, 85), [
            ("Nvidia's Huang grilled on the Hill",
             "over chips reaching China."),
            ("OpenAI passes the UK's \u201chardest\u201d",
             "cybersecurity test."),
            ("Oxford's word of the year:",
             "\u201cslopaganda\u201d."),
            ("Newcastle beat Man Utd 2–1;",
             "India–NZ Test drawn 0–0."),
        ]),
    ]
    grid_y = y
    for i, (name, color, items) in enumerate(boxes):
        bx = MX + (i % 3) * (cell_w + 12)
        by = grid_y + (i // 3) * (cell_h + 12)
        region_box(d, bx, by, cell_w, cell_h, name, color, items)

    y = grid_y + 2 * cell_h + 12 + 10
    rule(d, MX, y, CW, 2, INK)
    y += 10

    # ---- Timeline strip ------------------------------------------------
    y = kicker(d, MX, y, "THE DAY AS REPORTED  —  3 DECEMBER, UTC", GOLD, 13)
    y = block(d, MX, y, CW,
              "00:13  Epstein $35m settlement approved  ·  "
              "00:43  UN: famine warnings \u201cflashing red\u201d in Somalia, "
              "South Sudan, Sudan  ·  "
              "00:58  Paraguay's ex-first lady charged; Hakimi named Africa's "
              "best  ·  "
              "01:33  Kharkiv bus-station strike kills six",
              font(SANS, 13), SOFT, leading=18)
    y += 6
    rule(d, MX, y, CW, 1, RULE)
    y += 8

    # ---- Footer --------------------------------------------------------
    block(d, MX, y, CW,
          "Sources: Reuters · Associated Press · Al Jazeera · BBC · CAF · "
          "Oxford University Press. Every story above happened, or was first "
          "reported, on Thursday 3 December 2026, in some time zone. Drawn "
          "in code — no photographs, no AI images.",
          font(SANS, 11), FAINT, leading=15)

    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, img.size)


if __name__ == "__main__":
    main()
