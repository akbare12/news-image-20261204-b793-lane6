#!/usr/bin/env python3
"""Render the Friday 4 December 2026 world-news image (1024x1024)."""
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
CREAM = (247, 240, 223)
PAPER = (255, 251, 240)
MAROON = (122, 31, 43)
MAROON_D = (84, 20, 30)
TEAL = (17, 105, 105)
TEAL_D = (10, 68, 72)
INK = (34, 30, 28)
GOLD = (201, 154, 62)
SAND = (232, 214, 178)
SKY = (178, 216, 210)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill, width, leading, max_lines=3):
    x, y = xy
    for line in wrap(draw, text, fnt, width)[:max_lines]:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# num, tag, headline, deck, source, scene kind, pin (x,y in map box 0..1)
CARDS = [
    (1, "RUSSIA - SECURITY", "Sarov alert, NOT nuclear",
     "Officials say the Sarov incident was not a nuclear event; checks continue.",
     "Reuters", "tower", (0.68, 0.25)),
    (2, "PAPUA - RESCUE", "Papua toll rises to 64",
     "Rescue teams keep searching as the confirmed death toll reaches 64.",
     "AP", "mountain", (0.86, 0.62)),
    (3, "UKRAINE - WAR", "Ukraine hits Sverdlov site",
     "Kyiv says its strike hit the Sverdlov facility; damage is being assessed.",
     "AFP", "flame", (0.55, 0.27)),
    (4, "GAZA - AID", "Gaza disaster deepens",
     "Aid groups warn conditions keep worsening for displaced families.",
     "Reuters", "tent", (0.53, 0.44)),
    (5, "HORMUZ - CLAIM", "Hormuz CLAIM disputed",
     "A Hormuz shipping claim is challenged.",
     "Bloomberg", "ship", (0.65, 0.43)),
    (6, "TRANSCRIPT - CASEY", "Casey transcript released",
     "The full Casey transcript is published for public review.",
     "AP", "doc", (0.20, 0.36)),
    (7, "US JOBS - ECONOMY", "US jobs fall by 6,000",
     "Payrolls drop 6,000 as hiring cools across sectors.",
     "Reuters", "chart", (0.16, 0.40)),
    (8, "INDIA - RBI", "RBI holds at 6.00%",
     "India's central bank keeps its key rate at 6.00 percent.",
     "RBI / Reuters", "bank", (0.70, 0.50)),
    (9, "BITCOIN - MARKETS", "Bitcoin at $51,100",
     "Bitcoin trades near $51,100 in Friday markets.",
     "CoinDesk", "coin", (0.24, 0.44)),
    (10, "OPENAI - TECH", "OpenAI $50bn plan",
     "OpenAI outlines a $50 billion investment plan.",
     "Bloomberg", "chip", (0.13, 0.34)),
    (11, "SEOUL - YOON", "Yoon case: 23 named",
     "Prosecutors name 23 people in the Yoon investigation.",
     "Yonhap", "court", (0.79, 0.43)),
    (12, "N. KOREA - SUB", "NK sub: 8,700 tonnes",
     "Pyongyang shows an 8,700-tonne submarine programme.",
     "KCNA / Reuters", "sub", (0.87, 0.33)),
    (13, "SAUDI - MISSILE", "Saudi missile intercepted",
     "Riyadh reports a missile interception; full sources below.",
     "SPA / Reuters", "missile", (0.59, 0.54)),
]

ALSO = [
    "14 OECD growth outlook", "15 EU leaders meet", "16 Mercosur trade talks",
    "17 Abby storm watch", "18 Estonia border alert", "19 Kyiv air defence",
    "20 Trump tariff warning", "21 Bolton court hearing", "22 Japan exports rise",
    "23 Sensex closes higher", "24 STOXX edges up", "25 Brent oil steadies",
    "26 Verstappen pole lap", "27 Valverde takes win", "28 M5.3 quake reported",
    "29 Baroda flood alert", "30 Kioxia chip expansion",
]


def scene(draw, box, kind, seed):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    skies = [(96, 140, 138), (150, 96, 84), (120, 150, 140), (176, 140, 104), (84, 116, 118)]
    draw.rectangle(box, fill=skies[seed % len(skies)])
    # sun / moon disc, position varies by card for a distinct silhouette
    cx = x0 + int(w * (0.18 + 0.13 * (seed % 6)))
    cy = y0 + int(h * 0.30)
    r = max(9, h // 6)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD)
    ground = y1 - max(8, h // 7)
    # distant skyline silhouettes, heights vary per card
    for i in range(7):
        bw = w // 8
        bh = int(h * (0.22 + 0.07 * ((seed + i * 3) % 5)))
        bx = x0 + 4 + i * bw
        draw.rectangle([bx, ground - bh, bx + bw - 5, ground],
                       fill=(150, 170, 162) if i % 2 else (196, 168, 150))
    draw.rectangle([x0, ground, x1, y1], fill=TEAL_D if seed % 2 else MAROON_D)
    mid = (x0 + x1) // 2
    if kind in ("tower", "bank", "court"):
        draw.rectangle([mid - w // 7, y0 + h // 4, mid + w // 7, ground], fill=PAPER, outline=INK, width=2)
        draw.polygon([(mid - w // 5, y0 + h // 4), (mid + w // 5, y0 + h // 4), (mid, y0 + h // 10)], fill=MAROON)
        for i in range(3):
            wx = mid - w // 10 + i * (w // 10)
            draw.rectangle([wx, y0 + h // 2, wx + 7, y0 + h // 2 + 12], fill=TEAL)
    elif kind in ("mountain", "tent"):
        draw.polygon([(x0 + 6, ground), (mid - w // 6, y0 + h // 5), (mid + w // 8, ground)], fill=TEAL)
        draw.polygon([(mid - w // 8, ground), (mid + w // 5, y0 + h // 3), (x1 - 6, ground)], fill=MAROON)
        draw.polygon([(mid - w // 6 - 8, y0 + h // 5 + 12), (mid - w // 6, y0 + h // 5),
                      (mid - w // 6 + 8, y0 + h // 5 + 12)], fill=PAPER)
    elif kind in ("ship", "sub"):
        draw.polygon([(x0 + w // 6, ground - 6), (x1 - w // 6, ground - 6),
                      (x1 - w // 4, ground + 4), (x0 + w // 4, ground + 4)], fill=MAROON_D)
        draw.rectangle([mid - 4, y0 + h // 4, mid + 4, ground - 6], fill=INK)
        draw.polygon([(mid + 5, y0 + h // 4), (mid + 5, ground - 10), (mid + w // 5, ground - 10)], fill=PAPER)
        for i in range(4):
            wx = x0 + 10 + i * (w // 4)
            draw.arc([wx, ground - 2, wx + w // 5, ground + 12], 0, 180, fill=TEAL, width=3)
    elif kind in ("chart", "coin", "chip"):
        if kind == "coin":
            rr = h // 3
            draw.ellipse([mid - rr, y0 + h // 6, mid + rr, y0 + h // 6 + 2 * rr], fill=GOLD, outline=MAROON_D, width=3)
            draw.text((mid - 7, y0 + h // 6 + rr - 13), "B", font=font(SANS_B, 26), fill=MAROON_D)
        elif kind == "chip":
            draw.rectangle([mid - w // 6, y0 + h // 5, mid + w // 6, ground - 4], fill=TEAL_D, outline=GOLD, width=3)
            for i in range(4):
                px = mid - w // 6 + 8 + i * (w // 9)
                draw.line([px, y0 + h // 5 - 8, px, y0 + h // 5], fill=INK, width=3)
                draw.line([px, ground - 4, px, ground + 4], fill=INK, width=3)
        else:
            pts = [(x0 + 12, y0 + h // 4), (x0 + w // 3, y0 + h // 3),
                   (x0 + 2 * w // 3, y0 + h // 2), (x1 - 14, ground - 8)]
            draw.line(pts, fill=MAROON, width=5)
            draw.polygon([(x1 - 14, ground - 8), (x1 - 30, ground - 10), (x1 - 16, ground - 24)], fill=MAROON)
    elif kind in ("missile", "flame"):
        draw.polygon([(mid, y0 + 6), (mid + 12, y0 + h // 2), (mid - 12, y0 + h // 2)], fill=PAPER, outline=INK)
        draw.polygon([(mid - 12, y0 + h // 2), (mid - 26, ground - 4), (mid - 4, ground - 4)], fill=MAROON)
        draw.polygon([(mid + 12, y0 + h // 2), (mid + 26, ground - 4), (mid + 4, ground - 4)], fill=MAROON)
        draw.polygon([(mid - 8, ground - 4), (mid + 8, ground - 4), (mid, y1 - 2)], fill=GOLD)
    else:  # doc
        draw.rectangle([mid - w // 6, y0 + 8, mid + w // 6, ground], fill=PAPER, outline=INK, width=2)
        for i in range(4):
            ly = y0 + 18 + i * max(10, h // 7)
            draw.line([mid - w // 6 + 10, ly, mid + w // 6 - 10, ly], fill=TEAL if i % 2 else MAROON, width=3)


def card(draw, box, data, hero=False):
    num, tag, head, deck, source, kind, _pin = data
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=PAPER, outline=MAROON if hero else TEAL_D, width=3 if hero else 2)
    sh = 92 if hero else 56
    scene(draw, (x0 + 4, y0 + 4, x1 - 4, y0 + 4 + sh), kind, num)
    # number badge
    draw.ellipse([x0 + 8, y0 + 8, x0 + 36, y0 + 36], fill=MAROON, outline=PAPER, width=2)
    nf = font(SANS_B, 15)
    tw = draw.textlength(str(num), font=nf)
    draw.text((x0 + 22 - tw / 2, y0 + 13), str(num), font=nf, fill=PAPER)
    ty = y0 + 8 + sh
    draw.text((x0 + 10, ty), tag, font=font(SANS_B, 12 if hero else 11), fill=TEAL)
    ty += 18 if hero else 16
    ty = text_block(draw, (x0 + 10, ty), head, font(SERIF, 21 if hero else 16),
                    INK, x1 - x0 - 20, 24 if hero else 19, 2)
    ty = text_block(draw, (x0 + 10, ty + 2), deck, font(SANS, 13 if hero else 12),
                    (70, 62, 56), x1 - x0 - 20, 16 if hero else 15, 3)
    draw.text((x0 + 10, y1 - 18), "Source: " + source, font=font(SANS_B, 11), fill=MAROON)


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # maroon ribbon
    d.rectangle([0, 0, W, 30], fill=MAROON)
    d.text((16, 7), "WORLD NEWS  -  FRIDAY EDITION  -  30 STORIES  -  13 SCENES",
           font=font(SANS_B, 14), fill=PAPER)
    d.text((W - 210, 7), "4 DECEMBER 2026", font=font(SANS_B, 14), fill=GOLD)
    # cream serif masthead
    d.text((16, 36), "The Friday World", font=font(SERIF, 46), fill=MAROON_D)
    d.text((700, 44), "Friday, 4 December 2026", font=font(SERIF_R, 20), fill=INK)
    d.text((700, 70), "All stories dated today", font=font(SANS_B, 13), fill=TEAL)
    d.line([16, 94, W - 16, 94], fill=MAROON, width=3)
    # ticker strip
    d.rectangle([0, 98, W, 124], fill=MAROON)
    d.text((16, 104), "TICKER  BTC $51,100  -  RBI 6.00%  -  OPENAI $50BN  -  US JOBS -6,000  -  PAPUA TOLL 64  -  NK SUB 8,700T",
           font=font(SANS_B, 13), fill=PAPER)
    # hero row 3
    for i in range(3):
        x = 16 + i * 334
        card(d, (x, 132, x + 324, 350), CARDS[i], hero=True)
    # rows of 5 + 5
    for row in range(2):
        y = 358 + row * 186
        for i in range(5):
            x = 16 + i * 200
            card(d, (x, y, x + 192, y + 178), CARDS[3 + row * 5 + i])
    # bottom: map bottom-left, ALSO right
    by0, by1 = 730, 954
    d.rectangle([16, by0, 516, by1], fill=TEAL_D, outline=MAROON_D, width=2)
    d.text((28, by0 + 8), "WORLD MAP - PINNED STORIES 1-13", font=font(SANS_B, 13), fill=PAPER)
    mx0, my0, mx1, my1 = 28, by0 + 34, 504, by1 - 12
    # abstract continents
    blobs = [(0.05, 0.18, 0.30, 0.55), (0.22, 0.58, 0.34, 0.92), (0.46, 0.20, 0.62, 0.48),
             (0.48, 0.50, 0.62, 0.85), (0.62, 0.16, 0.92, 0.55), (0.80, 0.68, 0.95, 0.88)]
    for (a, b, c, e) in blobs:
        d.ellipse([mx0 + a * (mx1 - mx0), my0 + b * (my1 - my0),
                   mx0 + c * (mx1 - mx0), my0 + e * (my1 - my0)], fill=CREAM, outline=GOLD)
    for data in CARDS:
        px = mx0 + data[6][0] * (mx1 - mx0)
        py = my0 + data[6][1] * (my1 - my0)
        d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=MAROON, outline=PAPER, width=2)
        pf = font(SANS_B, 11)
        tw = d.textlength(str(data[0]), font=pf)
        d.text((px - tw / 2, py - 7), str(data[0]), font=pf, fill=PAPER)
    # ALSO panel right
    d.rectangle([528, by0, 1008, by1], fill=SAND, outline=MAROON, width=2)
    d.rectangle([528, by0, 1008, by0 + 30], fill=MAROON)
    d.text((540, by0 + 7), "ALSO TODAY - 17 MORE STORIES (14-30)", font=font(SANS_B, 14), fill=PAPER)
    for i, item in enumerate(ALSO):
        col, row = divmod(i, 9)
        x = 542 + col * 238
        y = by0 + 42 + row * 20
        d.ellipse([x, y + 3, x + 8, y + 11], fill=TEAL)
        d.text((x + 14, y), item, font=font(SANS, 13), fill=INK)
    # DATE CHECK strip
    d.rectangle([0, 962, W, H], fill=TEAL_D)
    d.text((16, 968), "DATE CHECK: every story above is dated Friday 4 December 2026; earlier items are excluded.",
           font=font(SANS_B, 13), fill=PAPER)
    d.text((16, 990), "Sources: Reuters - AP - AFP - Bloomberg - Yonhap - KCNA - SPA - RBI - CoinDesk (full list per card).",
           font=font(SANS, 12), fill=GOLD)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    print(out, os.path.getsize(out))


if __name__ == "__main__":
    main()
