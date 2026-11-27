#!/usr/bin/env python3
"""Draw the front page for 27 November 2026 world news.

Run: python3 draw.py   (writes entry.png next to this file)
Deterministic: no clock, no network, fixed palette and layout.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (20, 20, 24)
NAVY = (18, 33, 61)
GOLD = (201, 162, 39)
RED = (178, 34, 34)
GREY = (90, 88, 82)
LINE = (180, 172, 156)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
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


def draw_text_block(draw, x, y, text, fnt, color, max_w, leading):
    lines = wrap(draw, text, fnt, max_w)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=color)
        y += leading
    return y


# ---------------------------------------------------------------- icons
def icon_storm(d, x, y, s):
    # cloud + rain + lightning over a dark blue square
    d.rounded_rectangle([x, y, x + s, y + s], radius=8, fill=(52, 84, 122))
    d.ellipse([x + s * 0.18, y + s * 0.22, x + s * 0.55, y + s * 0.48], fill=(240, 244, 248))
    d.ellipse([x + s * 0.42, y + s * 0.16, x + s * 0.80, y + s * 0.46], fill=(240, 244, 248))
    d.rectangle([x + s * 0.20, y + s * 0.36, x + s * 0.78, y + s * 0.50], fill=(240, 244, 248))
    d.polygon([(x + s * 0.58, y + s * 0.48), (x + s * 0.44, y + s * 0.72),
               (x + s * 0.54, y + s * 0.72), (x + s * 0.46, y + s * 0.90),
               (x + s * 0.64, y + s * 0.62), (x + s * 0.53, y + s * 0.62)],
              fill=(250, 204, 21))
    for i, rx in enumerate((0.28, 0.45, 0.62)):
        d.line([x + s * rx, y + s * 0.78, x + s * (rx - 0.05), y + s * 0.90],
               fill=(180, 210, 235), width=4)


def icon_tanker(d, x, y, s):
    d.rounded_rectangle([x, y, x + s, y + s], radius=8, fill=(14, 90, 110))
    # capsized hull, tilted
    d.polygon([(x + s * 0.18, y + s * 0.42), (x + s * 0.82, y + s * 0.30),
               (x + s * 0.78, y + s * 0.52), (x + s * 0.24, y + s * 0.62)],
              fill=(200, 60, 40))
    d.rectangle([x + s * 0.55, y + s * 0.22, x + s * 0.62, y + s * 0.34], fill=(230, 230, 225))
    for i in range(3):
        wx = x + s * (0.15 + i * 0.28)
        d.arc([wx, y + s * 0.68, wx + s * 0.30, y + s * 0.88], 180, 360, fill=(255, 255, 255), width=5)


def icon_chart(d, x, y, s):
    d.rounded_rectangle([x, y, x + s, y + s], radius=8, fill=(46, 90, 60))
    bars = [(0.20, 0.62), (0.40, 0.45), (0.60, 0.30), (0.78, 0.18)]
    for bx, bh in bars:
        d.rectangle([x + s * bx, y + s * bh, x + s * (bx + 0.12), y + s * 0.82],
                    fill=(240, 244, 238))
    d.line([x + s * 0.16, y + s * 0.18, x + s * 0.30, y + s * 0.30,
            x + s * 0.48, y + s * 0.42, x + s * 0.84, y + s * 0.60],
           fill=(250, 204, 21), width=5)
    d.polygon([(x + s * 0.84, y + s * 0.60), (x + s * 0.72, y + s * 0.56),
               (x + s * 0.80, y + s * 0.70)], fill=(250, 204, 21))


def icon_gavel(d, x, y, s):
    d.rounded_rectangle([x, y, x + s, y + s], radius=8, fill=(88, 52, 44))
    d.rectangle([x + s * 0.22, y + s * 0.26, x + s * 0.78, y + s * 0.42],
                fill=(240, 220, 180))
    d.rectangle([x + s * 0.46, y + s * 0.42, x + s * 0.54, y + s * 0.72],
                fill=(220, 190, 140))
    d.rectangle([x + s * 0.28, y + s * 0.72, x + s * 0.72, y + s * 0.82],
                fill=(240, 220, 180))


def icon_chess(d, x, y, s):
    d.rounded_rectangle([x, y, x + s, y + s], radius=8, fill=(40, 40, 48))
    sq = s / 4
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                d.rectangle([x + c * sq, y + r * sq, x + (c + 1) * sq, y + (r + 1) * sq],
                            fill=(240, 240, 235))
    # pawn silhouette in black on a white square
    d.ellipse([x + s * 0.38, y + s * 0.26, x + s * 0.62, y + s * 0.48], fill=(20, 20, 24))
    d.polygon([(x + s * 0.42, y + s * 0.50), (x + s * 0.58, y + s * 0.50),
               (x + s * 0.68, y + s * 0.72), (x + s * 0.32, y + s * 0.72)],
              fill=(20, 20, 24))
    d.rectangle([x + s * 0.30, y + s * 0.72, x + s * 0.70, y + s * 0.78], fill=(20, 20, 24))


def icon_flame(d, x, y, s):
    d.rounded_rectangle([x, y, x + s, y + s], radius=8, fill=(120, 30, 20))
    d.ellipse([x + s * 0.32, y + s * 0.30, x + s * 0.68, y + s * 0.78], fill=(245, 130, 32))
    d.polygon([(x + s * 0.50, y + s * 0.14), (x + s * 0.62, y + s * 0.42),
               (x + s * 0.38, y + s * 0.42)], fill=(245, 130, 32))
    d.ellipse([x + s * 0.40, y + s * 0.50, x + s * 0.60, y + s * 0.72], fill=(250, 204, 21))


# ---------------------------------------------------------------- lead art
def lead_art(d, x, y, w, h):
    # dusk sky over a Gulf skyline, a drone silhouette above the water
    d.rectangle([x, y, x + w, y + h], fill=(38, 52, 84))
    d.rectangle([x, y + int(h * 0.55), x + w, y + h], fill=(24, 34, 58))
    # sun low on the horizon
    d.ellipse([x + w * 0.62, y + h * 0.28, x + w * 0.80, y + h * 0.58], fill=(232, 140, 60))
    # skyline
    import random
    rnd = random.Random(27)
    bx = x + 8
    while bx < x + w - 20:
        bw = rnd.randint(22, 46)
        bh = rnd.randint(50, 130)
        d.rectangle([bx, y + h - 40 - bh, bx + bw, y + h - 40], fill=(16, 22, 40))
        for wy in range(4):
            for wx in range(max(1, bw // 14)):
                if rnd.random() < 0.5:
                    d.rectangle([bx + 4 + wx * 14, y + h - 40 - bh + 8 + wy * 16,
                                 bx + 9 + wx * 14, y + h - 33 - bh + 8 + wy * 16],
                                fill=(250, 204, 21))
        bx += bw + 6
    # water line
    d.rectangle([x, y + h - 40, x + w, y + h - 36], fill=(232, 140, 60))
    # drone silhouette
    cx, cy = x + int(w * 0.30), y + int(h * 0.26)
    d.ellipse([cx - 26, cy - 8, cx + 26, cy + 8], fill=(12, 12, 16))
    d.ellipse([cx - 40, cy - 16, cx - 18, cy + 2], fill=(12, 12, 16))
    d.ellipse([cx + 18, cy - 16, cx + 40, cy + 2], fill=(12, 12, 16))
    d.line([cx - 30, cy - 6, cx - 46, cy - 18], fill=(12, 12, 16), width=3)
    d.line([cx + 30, cy - 6, cx + 46, cy - 18], fill=(12, 12, 16), width=3)
    # spinning rotors: thin horizontal blur lines above each arm
    d.line([cx - 56, cy - 20, cx - 34, cy - 20], fill=(200, 200, 205), width=3)
    d.line([cx + 34, cy - 20, cx + 56, cy - 20], fill=(200, 200, 205), width=3)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(178, 34, 34))


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.rectangle([0, 118, W, 122], fill=GOLD)
    title = "THE WORLD IN ONE DAY"
    tf = font(SERIF, 56)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 16), title, font=tf, fill=(250, 248, 240))
    df = font(SANS_B, 24)
    date = "FRIDAY  27  NOVEMBER  2026"
    dw = d.textlength(date, font=df)
    d.text(((W - dw) / 2, 80), date, font=df, fill=GOLD)

    # ---- lead story
    lx, ly, lw, lh = 28, 138, 968, 288
    d.rectangle([lx, ly, lx + lw, ly + lh], outline=INK, width=2)
    lead_art(d, lx + 2, ly + 2, 500, lh - 4)
    tx = lx + 522
    kf = font(SANS_B, 17)
    d.text((tx, ly + 14), "LEAD STORY  •  MIDDLE EAST", font=kf, fill=RED)
    hf = font(SERIF, 33)
    y = draw_text_block(d, tx, ly + 44, "Drone strike in Kuwait kills two Italians", hf, INK, 424, 40)
    bf = font(SANS, 18)
    y = draw_text_block(d, tx, y + 8,
                        "Kuwait says an Iranian drone hit a work site, killing two Italian workers. "
                        "Tehran denies any role as Gulf tensions flare.",
                        bf, (50, 50, 55), 424, 24)
    sf = font(SANS, 14)
    d.text((tx, ly + lh - 30), "Sources: New York Times, BBC, NDTV", font=sf, fill=GREY)

    # ---- section divider
    d.line([28, 452, 996, 452], fill=INK, width=2)
    d.text((28, 460), "MORE FROM AROUND THE WORLD", font=font(SANS_B, 19), fill=INK)
    d.line([28, 488, 996, 488], fill=LINE, width=1)

    # ---- story cards
    cards = [
        ("GAZA", icon_flame,
         "Israel kills 10 in Gaza; Hamas weighs its reply",
         "Fresh strikes strain the fragile ceasefire as mediators press both sides."),
        ("UNITED STATES", icon_storm,
         "Thanksgiving storm halts Macy's 100th parade",
         "More than 800,000 homes lose power and 1,000 flights are cancelled."),
        ("SPAIN", icon_tanker,
         "Tanker capsizes off Ibiza; one dead",
         "A diesel tanker carrying up to 7,000 tonnes overturns in the Mediterranean."),
        ("BRITAIN", icon_chart,
         "UK net migration lowest since 1997",
         "Annual net migration falls to its lowest level in nearly three decades."),
        ("FRANCE", icon_gavel,
         "Depardieu to stand trial over 2018 rape claim",
         "A Paris court orders the actor to face trial for alleged rape of an actress."),
        ("CHESS", icon_chess,
         "Gukesh and Sindarov draw marathon Game 3",
         "Nothing separates the two after three games of the world title match."),
    ]
    cw, chh, gap = 312, 196, 16
    x0, y0 = 28, 502
    for i, (kicker, icon, head, summ) in enumerate(cards):
        cx = x0 + (i % 3) * (cw + gap)
        cy = y0 + (i // 3) * (chh + gap)
        d.rectangle([cx, cy, cx + cw, cy + chh], outline=LINE, width=1, fill=(255, 255, 255))
        icon(d, cx + 12, cy + 12, 64)
        d.text((cx + 88, cy + 16), kicker, font=font(SANS_B, 15), fill=RED)
        d.text((cx + 88, cy + 38), "27 NOV 2026", font=font(SANS, 13), fill=GREY)
        y = draw_text_block(d, cx + 12, cy + 88, head, font(SERIF, 20), INK, cw - 24, 25)
        draw_text_block(d, cx + 12, cy + 152, summ, font(SANS, 14), (60, 60, 64), cw - 24, 18)

    # ---- footer ticker (auto-fit so the line never overflows)
    fy = 942
    d.rectangle([0, fy, W, H], fill=NAVY)
    ticker = ("ALSO TODAY:  Congo Ebola passes 12,000 cases  •  Bangkok refinery blast injures nine"
              "  •  Kim vows more nuclear weapons")
    tsize = 16
    while tsize > 10 and d.textlength(ticker, font=font(SANS_B, tsize)) > W - 56:
        tsize -= 1
    d.text((28, fy + 12), ticker, font=font(SANS_B, tsize), fill=(250, 248, 240))
    d.text((28, fy + 40),
           "Sources: BBC, New York Times, Reuters, India Today  •  All events reported on 27 November 2026",
           font=font(SANS, 13), fill=(190, 195, 205))

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
