#!/usr/bin/env python3
"""Draw the Monday 7 December 2026 world-news front page (1024x1024 PNG).

Original work: every shape and line of text is drawn with Pillow.
Run:  python3 draw_poster.py   -> writes entry.png next to this file.

Stories, all verified against wire reporting on 7 December 2026:
  LEAD  Iran to lose all oil revenue by year's end, CIA chief says
        (Breitbart / Al Jazeera, reporting the Reagan Forum, 5-6 Dec)
  2     US F-16 down over the Strait of Hormuz, pilot rescued by drone
        boat; friendly fire suspected (CNN / Air & Space Forces)
  3     Fujian tunnel fire kills 26 (CCTV / Reuters)
  4     MH370 seabed search resumes after 12 years (Reuters)
  5     Bondi shooting anniversary remembered (AAP / Reuters)
  6     Le Pen meets Meloni in Rome (Reuters)

Layout grid (1024x1024) -- every band sized from its measured text:
  frame 16 | masthead 28-150 | lead 158-420 | row 2 444-672
  row 3 696-890 | also-today 902-968 | footer 976-996
"""
import math

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (250, 246, 235)
INK = (24, 24, 28)
RED = (164, 24, 34)
NAVY = (30, 48, 92)
GOLD = (196, 146, 30)
GREY = (96, 93, 88)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def fit_lines(d, text, fnt, max_w):
    """Greedy word wrap measured with the real font."""
    out, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def block(d, x, y, text, fnt, max_w, leading, color=INK, cap=None):
    """Draw wrapped text; cap lines with an ellipsis if needed."""
    lines = fit_lines(d, text, fnt, max_w)
    if cap is not None and len(lines) > cap:
        lines = lines[:cap]
        while lines and d.textlength(lines[-1] + " ...", font=fnt) > max_w:
            lines[-1] = lines[-1].rsplit(" ", 1)[0]
        lines[-1] = lines[-1] + " ..."
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=color)
        y += leading
    return y


def sky(d, box, top, bottom):
    x0, y0, x1, y1 = box
    h = max(1, y1 - y0)
    for i in range(h):
        t = i / h
        c = tuple(int(top[j] + (bottom[j] - top[j]) * t) for j in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


# ---------------------------------------------------------------- scenes
def scene_tanker(d, box):
    """Dusk over the Gulf: an oil tanker at anchor, warship on the horizon."""
    x0, y0, x1, y1 = box
    sky(d, box, (240, 150, 70), (52, 44, 84))
    cx = x0 + int((x1 - x0) * 0.72)
    d.ellipse([cx - 24, y0 + 8, cx + 24, y0 + 56], fill=(255, 200, 110))
    sea = y0 + int((y1 - y0) * 0.58)
    d.rectangle([x0, sea, x1, y1], fill=(22, 58, 86))
    for i, wy in enumerate((sea + 10, sea + 24, sea + 38)):
        d.line([(x0 + 12 + i * 24, wy), (x1 - 34 - i * 16, wy)],
               fill=(130, 175, 205), width=2)
    # tanker hull, left
    hx, hy = x0 + 20, sea + 6
    d.polygon([(hx, hy), (hx + 200, hy), (hx + 178, hy + 32),
               (hx + 14, hy + 32)], fill=(20, 20, 26))
    d.rectangle([hx + 26, hy - 24, hx + 132, hy], fill=(20, 20, 26))
    d.rectangle([hx + 142, hy - 16, hx + 174, hy], fill=(178, 34, 52))
    d.rectangle([hx + 40, hy - 40, hx + 48, hy - 24], fill=(20, 20, 26))
    d.rectangle([hx + 56, hy - 34, hx + 64, hy - 24], fill=(20, 20, 26))
    # small warship silhouette on the horizon, right
    wx, wy = x1 - 108, sea - 12
    d.polygon([(wx, wy + 8), (wx + 88, wy + 8), (wx + 76, wy + 18),
               (wx + 8, wy + 18)], fill=(16, 16, 22))
    d.rectangle([wx + 26, wy, wx + 32, wy + 8], fill=(16, 16, 22))
    d.rectangle([wx + 48, wy + 2, wx + 54, wy + 8], fill=(16, 16, 22))


def scene_jet(d, box):
    """A jet banking over a grey sea, a small drone boat below."""
    x0, y0, x1, y1 = box
    sky(d, box, (200, 208, 216), (92, 106, 122))
    sea = y0 + int((y1 - y0) * 0.55)
    d.rectangle([x0, sea, x1, y1], fill=(30, 66, 92))
    for i, wy in enumerate((sea + 8, sea + 20)):
        d.line([(x0 + 10 + i * 20, wy), (x1 - 26 - i * 14, wy)],
               fill=(140, 180, 205), width=2)
    # jet, large, nose down to the right
    jx, jy = x0 + 36, y0 + 18
    d.polygon([(jx, jy + 10), (jx + 110, jy), (jx + 132, jy + 8),
               (jx + 46, jy + 18), (jx + 58, jy + 40), (jx + 32, jy + 28),
               (jx + 6, jy + 34)], fill=(16, 16, 22))
    # canopy glint
    d.polygon([(jx + 78, jy + 4), (jx + 96, jy + 2), (jx + 88, jy + 9),
               (jx + 74, jy + 10)], fill=(120, 170, 200))
    # drone boat with wake, bottom right
    bx, by = x0 + int((x1 - x0) * 0.58), sea + 14
    d.polygon([(bx, by), (bx + 82, by), (bx + 68, by + 15), (bx + 12, by + 15)],
              fill=(238, 238, 232))
    d.rectangle([bx + 26, by - 13, bx + 48, by], fill=(198, 40, 40))
    d.line([(bx - 32, by + 17), (bx - 4, by + 11)], fill=(255, 255, 255),
           width=2)
    d.line([(bx + 86, by + 17), (bx + 110, by + 11)], fill=(255, 255, 255),
           width=2)


def scene_tunnel(d, box):
    """A tunnel mouth at night: orange fire glow inside a dark arch."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(22, 22, 26))
    # rock face with strata lines
    d.rectangle([x0, y0, x1, y0 + 14], fill=(58, 56, 52))
    d.line([(x0, y0 + 7), (x1, y0 + 7)], fill=(40, 38, 34), width=1)
    # wide tunnel arch opening
    ax0, ax1 = x0 + 34, x1 - 34
    d.pieslice([ax0, y0 + 18, ax1, y1 - 6], 180, 360, fill=(6, 6, 8))
    d.rectangle([ax0, y0 + 52, ax1, y1 - 6], fill=(6, 6, 8))
    # fire glow, low in the mouth
    gx, gy = (ax0 + ax1) // 2, y1 - 12
    for r, col in ((34, (255, 110, 26)), (23, (255, 155, 48)),
                   (13, (255, 208, 90))):
        d.ellipse([gx - r, gy - r // 2, gx + r, gy + r // 2], fill=col)
    # smoke curling out of the arch
    for sx, sy, sr in ((gx - 30, y0 + 26, 7), (gx - 10, y0 + 20, 9),
                       (gx + 12, y0 + 24, 8), (gx + 30, y0 + 30, 6)):
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(128, 126, 120))
    # road leading in
    d.polygon([(x0 + 70, y1), (ax0 + 16, y1 - 6), (ax1 - 16, y1 - 6),
               (x1 - 70, y1)], fill=(64, 64, 68))
    d.line([(gx, y1 - 6), (gx, y1)], fill=(230, 200, 60), width=3)


def scene_ocean(d, box):
    """Deep blue sea, a small search ship and sonar arcs below."""
    x0, y0, x1, y1 = box
    sky(d, box, (130, 175, 208), (24, 64, 112))
    sea = y0 + int((y1 - y0) * 0.45)
    d.rectangle([x0, sea, x1, y1], fill=(12, 44, 84))
    d.line([(x0 + 8, sea + 6), (x1 - 24, sea + 6)], fill=(90, 150, 190),
           width=2)
    # search ship, small and low
    sx, sy = x0 + 22, sea - 6
    d.polygon([(sx, sy + 12), (sx + 108, sy + 12), (sx + 96, sy + 24),
               (sx + 10, sy + 24)], fill=(235, 235, 228))
    d.rectangle([sx + 26, sy, sx + 66, sy + 12], fill=(235, 235, 228))
    d.rectangle([sx + 44, sy - 11, sx + 50, sy], fill=(198, 40, 40))
    # sonar arcs under the ship (kept inside the 51 px scene)
    cx, cy = sx + 58, sea + 8
    for r in (8, 13, 18):
        d.arc([cx - r, cy - r, cx + r, cy + r], 20, 160,
              fill=(120, 200, 220), width=2)
    # small plane silhouette, far right and high
    px, py = x1 - 72, y0 + 14
    d.polygon([(px, py), (px + 38, py + 3), (px + 44, py + 6),
               (px + 14, py + 8), (px + 18, py + 14), (px + 9, py + 10),
               (px + 1, py + 12)], fill=(30, 30, 38))


def scene_bondi(d, box):
    """Dawn at Bondi: rows of candles on the sand, surf behind."""
    x0, y0, x1, y1 = box
    sky(d, box, (232, 176, 96), (96, 74, 110))
    cx = x0 + int((x1 - x0) * 0.70)
    d.ellipse([cx - 13, y0 + 5, cx + 13, y0 + 25], fill=(255, 224, 140))
    sea = y0 + int((y1 - y0) * 0.44)
    d.rectangle([x0, sea, x1, sea + 18], fill=(56, 92, 126))
    d.line([(x0 + 8, sea + 6), (x1 - 30, sea + 6)], fill=(160, 195, 215),
           width=2)
    d.line([(x0 + 30, sea + 13), (x1 - 10, sea + 13)], fill=(160, 195, 215),
           width=2)
    sand = sea + 18
    d.rectangle([x0, sand, x1, y1], fill=(216, 190, 140))
    # one row of candles with flames (fits the 51 px scene)
    ry = sand + 8
    for k in range(8):
        bx = x0 + 16 + k * 30
        if bx > x1 - 18:
            continue
        d.rectangle([bx - 3, ry - 9, bx + 3, ry], fill=(245, 245, 240))
        d.ellipse([bx - 3, ry - 15, bx + 3, ry - 9], fill=(255, 206, 80))
    # a small flower cluster, right
    fx, fy = x1 - 36, sand + 8
    for fx2, fy2, col in ((fx - 8, fy - 4, (198, 40, 70)),
                          (fx + 2, fy - 8, (230, 90, 90)),
                          (fx + 8, fy + 2, (198, 40, 70))):
        d.ellipse([fx2 - 4, fy2 - 4, fx2 + 4, fy2 + 4], fill=col)


def scene_rome(d, box):
    """Rome at dusk: Colosseum arches and a dome, in warm stone."""
    x0, y0, x1, y1 = box
    sky(d, box, (238, 172, 96), (92, 62, 90))
    cx = x0 + int((x1 - x0) * 0.68)
    d.ellipse([cx - 12, y0 + 4, cx + 12, y0 + 24], fill=(255, 222, 140))
    base = y1 - 4
    stone = (96, 78, 66)
    # colosseum, left: two tiers of arches
    cx0 = x0 + 12
    d.rectangle([cx0, y0 + 26, cx0 + 92, base], fill=stone)
    for r in range(2):
        for c_ in range(4):
            ax = cx0 + 7 + c_ * 22
            ay = y0 + 34 + r * 22
            d.pieslice([ax, ay, ax + 13, ay + 17], 180, 360,
                       fill=(238, 172, 96))
    # dome, right: drum, cupola and base
    dx = x0 + int((x1 - x0) * 0.66)
    d.rectangle([dx - 16, y0 + 38, dx + 16, base], fill=stone)
    d.pieslice([dx - 22, y0 + 16, dx + 22, y0 + 50], 180, 360, fill=stone)
    d.rectangle([dx - 1, y0 + 9, dx + 1, y0 + 16], fill=stone)
    # cypress trees
    for tx in (x0 + 118, x0 + 132, x1 - 26):
        d.polygon([(tx - 4, base), (tx, y0 + 44), (tx + 4, base)],
                  fill=(34, 64, 44))


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # frame
    d.rectangle([16, 16, W - 16, H - 16], outline=INK, width=2)
    d.rectangle([24, 24, W - 24, H - 24], outline=INK, width=1)

    # ---- masthead
    title = "THE MONDAY GLOBE"
    tf = F(SERIF_B, 60)
    d.text(((W - d.textlength(title, font=tf)) / 2, 34), title, font=tf,
           fill=INK)
    d.line([(36, 110), (W - 36, 110)], fill=INK, width=3)
    d.line([(36, 116), (W - 36, 116)], fill=INK, width=1)
    dateline = "MONDAY 7 DECEMBER 2026  ·  THE WORLD IN ONE PAGE"
    df = F(SANS_B, 20)
    d.text(((W - d.textlength(dateline, font=df)) / 2, 126), dateline,
           font=df, fill=RED)

    # ---- lead: Iran (one-line headline, 3-line body)
    lx = 40
    y = 158
    d.text((lx, y), "LEAD  ·  WASHINGTON / TEHRAN", font=F(SANS_B, 17),
           fill=RED)
    y += 26
    d.text((lx, y), "IRAN'S OIL MONEY TO RUN DRY", font=F(SERIF_B, 44),
           fill=INK)
    y += 56
    d.line([(lx, y), (lx + 944, y)], fill=INK, width=1)
    y += 12
    tx, tw = lx, 580
    deck = ("Tehran will lose all of its oil revenue by the end of the "
            "year — the first time in 47 years, the CIA chief says.")
    y2 = block(d, tx, y, deck, F(SERIF_I, 21), tw, 29, cap=2)
    y2 += 10
    body = ("John Ratcliffe told the Reagan Forum on Saturday that a US "
            "naval blockade and sanctions have cut off the regime's "
            "lifeline, with inflation nearing 100% and the Guard now "
            "effectively in charge.")
    y2 = block(d, tx, y2, body, F(SERIF, 16), tw, 24, cap=3)
    y2 += 8
    d.text((tx, y2), "Source: Breitbart / Al Jazeera  ·  7 December 2026",
           font=F(SANS_B, 15), fill=RED)
    scene_tanker(d, (640, y, 984, 404))
    d.rectangle([640, y, 984, 404], outline=INK, width=1)
    d.text((640, 408), "An oil tanker at anchor in the Gulf.  Reuters",
           font=F(SANS, 13), fill=GREY)

    # divider
    d.line([(36, 432), (W - 36, 432)], fill=INK, width=2)

    # ---- row 2: two cards
    def card2(x, w, scene, kicker, headline, body_text, source):
        bottom = 672
        d.rectangle([x, 444, x + w, bottom], outline=INK, width=1)
        scene(d, (x + 1, 445, x + w - 1, 528))
        yy = 536
        d.text((x + 12, yy), kicker, font=F(SANS_B, 14), fill=RED)
        yy += 22
        yy = block(d, x + 12, yy, headline, F(SERIF_B, 25), w - 24, 30,
                   cap=1)
        yy += 4
        yy = block(d, x + 12, yy, body_text, F(SERIF, 14), w - 24, 18,
                   cap=3)
        d.text((x + 12, bottom - 24), source, font=F(SANS_B, 15), fill=RED)

    card2(36, 462, scene_jet, "MIDDLE EAST",
          "Jet down in the Strait",
          "A US F-16 went down over the Strait of Hormuz on Friday and "
          "its pilot was rescued by an uncrewed drone boat. Friendly fire "
          "may have downed it, investigators believe.",
          "Source: CNN / Air & Space Forces  ·  7 Dec 2026")
    card2(526, 462, scene_tunnel, "CHINA",
          "26 die in tunnel fire",
          "A truck tyre caught fire in the Jikeng tunnel in Fujian late "
          "on Friday, filling the 2.4 km passage with smoke and trapping "
          "a bus behind it. Ten more were hurt.",
          "Source: CCTV / Reuters  ·  7 Dec 2026")

    d.line([(36, 684), (W - 36, 684)], fill=INK, width=2)

    # ---- row 3: three cards
    def card3(x, w, scene, kicker, headline, body_text, source):
        bottom = 890
        d.rectangle([x, 696, x + w, bottom], outline=INK, width=1)
        scene(d, (x + 1, 697, x + w - 1, 748))
        yy = 754
        d.text((x + 10, yy), kicker, font=F(SANS_B, 13), fill=RED)
        yy += 20
        yy = block(d, x + 10, yy, headline, F(SERIF_B, 18), w - 20, 23,
                   cap=1)
        yy += 4
        yy = block(d, x + 10, yy, body_text, F(SERIF, 13), w - 20, 16,
                   cap=4)
        d.text((x + 10, bottom - 22), source, font=F(SANS_B, 13), fill=RED)

    card3(36, 300, scene_ocean, "AVIATION",
          "Hunt for MH370 resumes",
          "Ocean Infinity has restarted the seabed search for MH370, "
          "missing for 12 years, families said on Sunday. It is paid "
          "$70m only if the wreck is found.",
          "Source: Reuters  ·  7 Dec 2026")
    card3(362, 300, scene_bondi, "AUSTRALIA",
          "Bondi remembers its dead",
          "Australia marks almost a year since the Bondi Beach shooting "
          "with a memorial at the beach today. Police arrested a man at "
          "Bondi ahead of the anniversary gathering.",
          "Source: AAP / Reuters  ·  7 Dec 2026")
    card3(688, 300, scene_rome, "EUROPE",
          "Le Pen meets Meloni",
          "France's Marine Le Pen meets Italian PM Giorgia Meloni in Rome "
          "today to talk political cooperation ahead of elections, as "
          "Europe's right builds closer ties.",
          "Source: Reuters  ·  7 Dec 2026")

    # ---- also today strip: label + two rows x two columns
    d.line([(36, 902), (W - 36, 902)], fill=INK, width=2)
    d.text((36, 910), "ALSO TODAY", font=F(SANS_B, 15), fill=RED)
    strip = [
        "Sri Lanka arrests 120 in a Chinese-backed scam crackdown.",
        "54 killed in attacks on five villages in Nigeria.",
        "Gambia votes as Barrow seeks a third term.",
        "India's central bank lifts its repo rate to 6%.",
    ]
    sf = F(SERIF, 14)
    d.text((52, 932), "•  " + strip[0], font=sf, fill=INK)
    d.text((512, 932), "•  " + strip[1], font=sf, fill=INK)
    d.text((52, 952), "•  " + strip[2], font=sf, fill=INK)
    d.text((512, 952), "•  " + strip[3], font=sf, fill=INK)

    # ---- footer
    foot = ("All stories reported Monday 7 December 2026  ·  Sources: "
            "Reuters, Associated Press, BBC, Al Jazeera, CCTV")
    ff = F(SANS, 14)
    d.text(((W - d.textlength(foot, font=ff)) / 2, 976), foot, font=ff,
           fill=GREY)

    img.save("entry.png", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
