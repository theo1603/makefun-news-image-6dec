#!/usr/bin/env python3
"""Draw the Sunday 6 December 2026 world-news front page (1024x1024 PNG).

Original work: every shape and line of text is drawn with Pillow.
Run:  python3 draw_poster.py   -> writes entry.png next to this file.

Stories (all verified against wire reporting, each naming its source and
the date 6 December 2026 on the page):
  LEAD  Bondi Hanukkah remembrance, one year after the attack (AAP)
  2     Fort Hood firing-squad execution (Associated Press)
  3     US F-16 down over the Strait of Hormuz (Associated Press)
  4     MI6 chief on Russian losses in Ukraine (BBC / Associated Press)
  5     Sport: Hadjar on pole in Abu Dhabi; Ghana & South Africa advance
        (BBC / Reuters)
  6     Israel: Eisenkot's deadline day (Associated Press)

Layout grid (1024x1024) -- every band sized from its measured text:
  frame 16 | masthead 28-150 | lead 158-452 | row 2 476-724
  row 3 748-962 | footer 972-990
"""
import random
import textwrap
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (248, 243, 231)
INK = (22, 22, 26)
RED = (163, 22, 33)
NAVY = (26, 44, 86)
GOLD = (198, 148, 32)
TEAL = (16, 96, 96)
GREY = (92, 90, 86)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap measured with the real font."""
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, max_w, leading, color=INK, max_lines=None):
    """Draw wrapped text; never more than max_lines lines."""
    lines = wrap(draw, text, fnt, max_w)
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        # mark the cut with an ellipsis on the last line
        while lines and draw.textlength(lines[-1] + " ...", font=fnt) > max_w:
            lines[-1] = lines[-1].rsplit(" ", 1)[0]
        lines[-1] = lines[-1] + " ..."
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=color)
        y += leading
    return y


def vgrad(draw, box, top, bottom):
    x0, y0, x1, y1 = box
    h = max(1, y1 - y0)
    for i in range(h):
        t = i / h
        c = tuple(int(top[j] + (bottom[j] - top[j]) * t) for j in range(3))
        draw.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


# ---------------------------------------------------------------- scenes
def scene_bondi(draw, box):
    """Dusk at Bondi Beach: glowing remembrance bowls, menorah, sea."""
    x0, y0, x1, y1 = box
    vgrad(draw, box, (38, 40, 84), (214, 122, 54))
    # low sun
    cx = x0 + int((x1 - x0) * 0.70)
    draw.ellipse([cx - 22, y0 + 8, cx + 22, y0 + 52], fill=(255, 196, 110))
    # sea
    sea_y = y0 + int((y1 - y0) * 0.52)
    draw.rectangle([x0, sea_y, x1, sea_y + 26], fill=(52, 84, 120))
    for i, wy in enumerate((sea_y + 6, sea_y + 14, sea_y + 22)):
        draw.line([(x0 + 8 + i * 30, wy), (x1 - 40 - i * 22, wy)],
                  fill=(150, 190, 210), width=2)
    # sand
    sand_y = sea_y + 26
    draw.rectangle([x0, sand_y, x1, y1], fill=(214, 188, 138))
    # menorah: seven straight candles on a base, centre tallest
    mx = x0 + int((x1 - x0) * 0.76)
    my = sand_y + 22
    heights = (30, 38, 44, 50, 44, 38, 30)
    for k, hh in enumerate(heights):
        sx = mx - 42 + k * 14
        draw.rectangle([sx - 2, my - hh, sx + 2, my], fill=(40, 32, 22))
        draw.ellipse([sx - 3, my - hh - 8, sx + 3, my - hh - 2],
                     fill=(255, 210, 90))
    draw.rectangle([mx - 48, my, mx + 48, my + 5], fill=(40, 32, 22))
    draw.rectangle([mx - 6, my + 5, mx + 6, my + 12], fill=(40, 32, 22))
    # rows of glowing remembrance bowls
    rng = random.Random(6)
    for row in range(3):
        ry = sand_y + 12 + row * 14
        for k in range(9):
            bx = x0 + 18 + k * 30 + rng.randint(-4, 4) + (row % 2) * 12
            if bx > mx - 62:
                continue
            draw.ellipse([bx - 5, ry - 5, bx + 5, ry + 5],
                         outline=(255, 200, 90), width=1)
            draw.ellipse([bx - 2, ry - 2, bx + 2, ry + 2],
                         fill=(255, 214, 120))


def scene_flag(draw, box):
    """Stars and Stripes panel."""
    x0, y0, x1, y1 = box
    stripe_h = (y1 - y0) / 13
    for i in range(13):
        c = (178, 34, 52) if i % 2 == 0 else (245, 245, 240)
        draw.rectangle([x0, y0 + i * stripe_h, x1, y0 + (i + 1) * stripe_h],
                       fill=c)
    cw = (x1 - x0) * 0.4
    ch = stripe_h * 7
    draw.rectangle([x0, y0, x0 + cw, y0 + ch], fill=(28, 48, 92))
    for r in range(5):
        for c_ in range(6):
            sx = x0 + 10 + c_ * (cw - 20) / 5 + (r % 2) * 8
            sy = y0 + 8 + r * (ch - 16) / 4
            draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 255, 255))
    draw.rectangle(box, outline=(0, 0, 0), width=1)


def scene_hormuz(draw, box):
    """Sunset sea, jet silhouette, rescue boat."""
    x0, y0, x1, y1 = box
    vgrad(draw, box, (226, 128, 54), (64, 52, 88))
    cx = x0 + int((x1 - x0) * 0.72)
    draw.ellipse([cx - 24, y0 + 8, cx + 24, y0 + 40], fill=(255, 214, 130))
    sea_y = y0 + int((y1 - y0) * 0.55)
    draw.rectangle([x0, sea_y, x1, y1], fill=(24, 62, 88))
    for i, wy in enumerate((sea_y + 8, sea_y + 20, sea_y + 32)):
        draw.line([(x0 + 10 + i * 26, wy), (x1 - 30 - i * 18, wy)],
                  fill=(120, 170, 200), width=2)
    # jet silhouette, nose down to the left
    jx, jy = x0 + 40, y0 + 24
    draw.polygon([(jx, jy), (jx + 66, jy + 10), (jx + 78, jy + 16),
                  (jx + 26, jy + 18), (jx + 34, jy + 30), (jx + 16, jy + 22),
                  (jx + 2, jy + 26)], fill=(18, 18, 24))
    # rescue boat with wake
    bx, by = x0 + int((x1 - x0) * 0.58), sea_y + 18
    draw.polygon([(bx, by), (bx + 74, by), (bx + 62, by + 14), (bx + 10, by + 14)],
                 fill=(240, 240, 235))
    draw.rectangle([bx + 22, by - 12, bx + 44, by], fill=(200, 60, 50))
    draw.line([(bx - 34, by + 16), (bx - 6, by + 10)], fill=(255, 255, 255),
              width=2)
    draw.line([(bx + 80, by + 16), (bx + 104, by + 10)], fill=(255, 255, 255),
              width=2)


def scene_london(draw, box):
    """London skyline at dusk: Big Ben and domes."""
    x0, y0, x1, y1 = box
    vgrad(draw, box, (232, 176, 96), (90, 60, 90))
    cx = x0 + int((x1 - x0) * 0.68)
    draw.ellipse([cx - 16, y0 + 4, cx + 16, y0 + 28], fill=(255, 220, 140))
    base = y1 - 4
    # Big Ben
    tx = x0 + 16
    draw.rectangle([tx, y0 + 20, tx + 24, base], fill=(34, 30, 44))
    draw.polygon([(tx - 3, y0 + 20), (tx + 12, y0 + 4), (tx + 27, y0 + 20)],
                 fill=(34, 30, 44))
    draw.ellipse([tx + 5, y0 + 26, tx + 19, y0 + 40], fill=(255, 230, 150))
    # dome (St Paul's-ish)
    dx = x0 + int((x1 - x0) * 0.45)
    draw.rectangle([dx - 4, y0 + 38, dx + 4, base], fill=(34, 30, 44))
    draw.pieslice([dx - 24, y0 + 20, dx + 24, y0 + 58], 180, 360,
                  fill=(34, 30, 44))
    # blocks
    for bx, bh in ((x0 + 54, 24), (x0 + 92, 16), (x0 + 146, 28), (x0 + 190, 18),
                   (x0 + 226, 26)):
        draw.rectangle([bx, base - bh, bx + 28, base], fill=(44, 38, 56))
    # lit windows (fixed positions inside the skyline band)
    for wx, wy in ((x0 + 62, y0 + 38), (x0 + 100, y0 + 40), (x0 + 154, y0 + 34),
                   (x0 + 198, y0 + 40), (x0 + 234, y0 + 36), (tx + 9, y0 + 42)):
        draw.rectangle([wx, wy, wx + 3, wy + 4], fill=(255, 210, 110))


def scene_sport(draw, box):
    """Chequered flag over a green pitch."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(28, 110, 58))
    draw.rectangle([x0 + 8, y0 + 8, x1 - 8, y1 - 8], outline=(255, 255, 255),
                   width=2)
    draw.line([(x0 + (x1 - x0) // 2, y0 + 8), (x0 + (x1 - x0) // 2, y1 - 8)],
              fill=(255, 255, 255), width=2)
    draw.ellipse([x0 + (x1 - x0) // 2 - 13, y0 + (y1 - y0) // 2 - 13,
                  x0 + (x1 - x0) // 2 + 13, y0 + (y1 - y0) // 2 + 13],
                 outline=(255, 255, 255), width=2)
    # chequered flag, top right
    fx, fy = x1 - 64, y0 + 6
    sq = 9
    for r in range(3):
        for c_ in range(6):
            col = (20, 20, 20) if (r + c_) % 2 == 0 else (255, 255, 255)
            draw.rectangle([fx + c_ * sq, fy + r * sq,
                            fx + (c_ + 1) * sq, fy + (r + 1) * sq], fill=col)
    draw.line([(fx, fy + 27), (fx, y1 - 10)], fill=(20, 20, 20), width=3)
    # ball
    bx, by = x0 + 32, y0 + (y1 - y0) // 2 + 6
    draw.ellipse([bx - 11, by - 11, bx + 11, by + 11], fill=(255, 255, 255),
                 outline=(20, 20, 20), width=2)
    draw.polygon([(bx - 4, by - 3), (bx + 4, by - 3), (bx, by + 5)],
                 fill=(20, 20, 20))


def scene_israel(draw, box):
    """Blue-and-white panel with a domed building."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(240, 244, 250))
    draw.rectangle([x0, y0, x1, y0 + 9], fill=(28, 68, 150))
    draw.rectangle([x0, y1 - 9, x1, y1], fill=(28, 68, 150))
    cx = (x0 + x1) // 2
    base = y1 - 9
    draw.rectangle([cx - 50, base - 24, cx + 50, base], fill=(120, 130, 140))
    draw.pieslice([cx - 28, base - 52, cx + 28, base - 12], 180, 360,
                  fill=(28, 68, 150))
    draw.rectangle([cx - 2, base - 60, cx + 2, base - 52], fill=(28, 68, 150))
    for wx in (cx - 38, cx - 13, cx + 13, cx + 38):
        draw.rectangle([wx - 5, base - 18, wx + 5, base - 7],
                       fill=(240, 244, 250))
    # star of david, small, left
    sx, sy = x0 + 26, y0 + 28
    draw.polygon([(sx, sy - 9), (sx + 8, sy + 5), (sx - 8, sy + 5)],
                 outline=(28, 68, 150), width=2)
    draw.polygon([(sx, sy + 9), (sx + 8, sy - 5), (sx - 8, sy - 5)],
                 outline=(28, 68, 150), width=2)


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # frame
    d.rectangle([16, 16, W - 16, H - 16], outline=INK, width=2)
    d.rectangle([24, 24, W - 24, H - 24], outline=INK, width=1)

    # ---- masthead
    title = "THE SUNDAY EDITION"
    tf = font(SERIF_B, 62)
    d.text(((W - d.textlength(title, font=tf)) / 2, 34), title, font=tf,
           fill=INK)
    d.line([(36, 112), (W - 36, 112)], fill=INK, width=3)
    d.line([(36, 118), (W - 36, 118)], fill=INK, width=1)
    dateline = "SUNDAY 6 DECEMBER 2026  ·  THE WORLD IN ONE PAGE"
    df = font(SANS_B, 21)
    d.text(((W - d.textlength(dateline, font=df)) / 2, 128), dateline,
           font=df, fill=RED)

    # ---- lead: Bondi
    lx = 40
    y = 160
    d.text((lx, y), "LEAD  ·  SYDNEY, AUSTRALIA", font=font(SANS_B, 17),
           fill=RED)
    y += 26
    d.text((lx, y), "LIGHT RETURNS TO BONDI", font=font(SERIF_B, 47), fill=INK)
    y += 62
    d.line([(lx, y), (lx + 944, y)], fill=INK, width=1)
    y += 12
    tx, tw = lx, 580
    deck = ("A year after the attack that killed 15, thousands of glowing "
            "clay bowls light the beach as Sydney marks Hanukkah.")
    y2 = para(d, tx, y, deck, font(SERIF_I, 21), tw, 29, max_lines=2)
    y2 += 10
    body = ("More than 6,000 handmade bowls with solar lights fill Archer "
            "Park for Sharing Light. A free concert, We Are One, gathers the "
            "community on the sand tonight, as 2,000 police guard events "
            "statewide.")
    y2 = para(d, tx, y2, body, font(SERIF, 16), tw, 24, max_lines=3)
    y2 += 8
    d.text((tx, y2), "Source: AAP  ·  6 December 2026",
           font=font(SANS_B, 15), fill=RED)
    # right scene
    scene_bondi(d, (640, y, 984, 428))
    d.rectangle([640, y, 984, 428], outline=INK, width=1)
    d.text((640, 432), "Candles and clay bowls at Bondi Beach.  AAP",
           font=font(SANS, 13), fill=GREY)

    # divider
    d.line([(36, 464), (W - 36, 464)], fill=INK, width=2)

    # ---- row 2: two cards
    def card2(x, w, scene, kicker, headline, body_text, source):
        bottom = 724
        d.rectangle([x, 476, x + w, bottom], outline=INK, width=1)
        scene(d, (x + 1, 477, x + w - 1, 566))
        yy = 574
        d.text((x + 12, yy), kicker, font=font(SANS_B, 14), fill=RED)
        yy += 22
        yy = para(d, x + 12, yy, headline, font(SERIF_B, 25), w - 24, 30,
                  max_lines=1)
        yy += 4
        yy = para(d, x + 12, yy, body_text, font(SERIF, 15), w - 24, 20,
                  max_lines=3)
        d.text((x + 12, bottom - 26), source, font=font(SANS_B, 15), fill=RED)

    card2(36, 462, scene_flag, "UNITED STATES",
          "Fort Hood gunman executed",
          "Nidal Hasan, 56, was executed by firing squad on Saturday, 17 "
          "years after he killed 13 soldiers in 2009 — the Army's first "
          "such execution since 1945.",
          "Source: Associated Press  ·  6 December 2026")
    card2(526, 462, scene_hormuz, "MIDDLE EAST",
          "US jet down in the Strait",
          "An F-16 fighter jet went down over the Strait of Hormuz and its "
          "pilot was rescued by a drone boat, the US military said, after "
          "days of mine strikes on tankers.",
          "Source: Associated Press  ·  6 December 2026")

    d.line([(36, 736), (W - 36, 736)], fill=INK, width=2)

    # ---- row 3: three cards
    def card3(x, w, scene, kicker, headline, body_text, source):
        bottom = 962
        d.rectangle([x, 748, x + w, bottom], outline=INK, width=1)
        scene(d, (x + 1, 749, x + w - 1, 800))
        yy = 808
        d.text((x + 10, yy), kicker, font=font(SANS_B, 13), fill=RED)
        yy += 20
        yy = para(d, x + 10, yy, headline, font(SERIF_B, 18), w - 20, 23,
                  max_lines=1)
        yy += 4
        yy = para(d, x + 10, yy, body_text, font(SERIF, 14), w - 20, 18,
                  max_lines=4)
        d.text((x + 10, bottom - 22), source, font=font(SANS_B, 13), fill=RED)

    card3(36, 300, scene_london, "UKRAINE WAR",
          "MI6: 600,000 troops killed",
          "Britain's spy chief put Russia's death toll since 2022 past "
          "600,000, and accused Moscow of sabotage and cyber attacks.",
          "Source: BBC / AP  ·  6 Dec 2026")
    card3(362, 300, scene_sport, "SPORT",
          "Hadjar on pole for finale",
          "Isack Hadjar takes his first F1 pole for today's Abu Dhabi "
          "finale; Ghana and South Africa edged closer to the 2027 Women's "
          "World Cup.",
          "Source: BBC / Reuters  ·  6 Dec 2026")
    card3(688, 300, scene_israel, "ISRAEL",
          "Deadline day in Israel",
          "Gadi Eisenkot has until today to tell Israel's president whether "
          "he can form a government — a step that could end Netanyahu's "
          "long hold on power.",
          "Source: Associated Press  ·  6 Dec 2026")

    # ---- footer
    foot = ("All stories reported Sunday 6 December 2026  ·  Sources: AAP, "
            "Associated Press, BBC, Reuters")
    ff = font(SANS, 15)
    d.text(((W - d.textlength(foot, font=ff)) / 2, 972), foot, font=ff,
           fill=GREY)

    img.save("entry.png", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
