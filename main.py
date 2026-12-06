#!/usr/bin/env python3
"""THE WORLD TODAY -- one-page newspaper of Sunday 6 December 2026 (UTC).

Renders a 1024x1024 PNG front page to /output/entry.png. All news is
embedded below (no network at run time). Every story names its source
and the date 6 December 2026.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "/output/entry.png"
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

PAPER = (246, 241, 231)
INK = (22, 22, 22)
NAVY = (20, 33, 61)
GOLD = (198, 158, 62)
RED = (158, 27, 34)
CARD = (255, 255, 255)
RULE = (120, 110, 95)
GREY = (90, 86, 78)

serif_b = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
serif = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
sans_b = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
sans = os.path.join(FONT_DIR, "DejaVuSans.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap returning a list of lines that fit `width` px."""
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


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def scene_lead(d, x, y, w, h):
    """Dusk skyline over Gaza City: orange sky, dark towers, smoke."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 130, 62))
    d.ellipse([x + w - 78, y + 14, x + w - 18, y + 74], fill=(250, 214, 130))
    for i, (bx, bw, bh) in enumerate([(0, 44, 120), (52, 34, 170),
                                      (96, 58, 100), (162, 40, 190),
                                      (210, 52, 130), (270, 36, 150)]):
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(40, 32, 40))
        for wy in range(y + h - bh + 12, y + h - 8, 22):
            d.rectangle([x + bx + 8, wy, x + bx + 16, wy + 10],
                        fill=(250, 214, 130))
    d.polygon([(x + 110, y + 40), (x + 130, y + 40), (x + 122, y + 8)],
              fill=(90, 80, 76))
    d.polygon([(x + 236, y + 60), (x + 252, y + 60), (x + 246, y + 26)],
              fill=(90, 80, 76))


def scene_mountains(d, x, y, w, h):
    """Balochistan hills and a mine headframe."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 190, 148))
    d.polygon([(x, y + h), (x + w * 0.3, y + 18), (x + w * 0.62, y + h)],
              fill=(150, 110, 66))
    d.polygon([(x + w * 0.45, y + h), (x + w * 0.78, y + 8),
               (x + w, y + h)], fill=(122, 88, 52))
    d.line([x + w * 0.62, y + 26, x + w * 0.62, y + h - 22], fill=(60, 48, 36),
           width=5)
    d.line([x + w * 0.62, y + 26, x + w * 0.44, y + h - 22], fill=(60, 48, 36),
           width=4)
    d.line([x + w * 0.62, y + 26, x + w * 0.80, y + h - 22], fill=(60, 48, 36),
           width=4)
    d.ellipse([x + w - 30, y + 8, x + w - 10, y + 28], fill=(250, 240, 200))


def scene_dam(d, x, y, w, h):
    """River, dam wall and Kyiv towers under a grey sky."""
    d.rectangle([x, y, x + w, y + h], fill=(168, 182, 196))
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(52, 104, 158))
    d.rectangle([x, y + h - 14, x + w, y + h - 8], fill=(120, 122, 118))
    for bx, bw, bh in [(8, 26, 16), (42, 20, 22), (70, 30, 12)]:
        d.rectangle([x + bx, y + h - 14 - bh, x + bx + bw, y + h - 14],
                    fill=(70, 74, 80))
    d.ellipse([x + w - 30, y + 4, x + w - 12, y + 22], fill=(235, 235, 220))


def scene_tunnel(d, x, y, w, h):
    """Highway tunnel mouth with headlights."""
    d.rectangle([x, y, x + w, y + h], fill=(196, 190, 178))
    d.pieslice([x + 12, y + 4, x + w - 12, y + h + 30], 180, 360,
               fill=(34, 34, 38))
    d.rectangle([x + w * 0.42, y + h - 26, x + w * 0.58, y + h - 8],
                fill=(250, 200, 60))
    d.ellipse([x + w * 0.30, y + h - 20, x + w * 0.36, y + h - 12],
              fill=(255, 240, 150))
    d.ellipse([x + w * 0.64, y + h - 20, x + w * 0.70, y + h - 12],
              fill=(255, 240, 150))


def scene_chart(d, x, y, w, h):
    """Falling jobs bars with a red down arrow."""
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 238))
    base = y + h - 6
    for i, bh in enumerate([16, 20, 14, 11, 7]):
        bx = x + 12 + i * 20
        d.rectangle([bx, base - bh, bx + 13, base], fill=(52, 104, 158))
    d.line([x + 8, y + 6, x + w - 12, y + h - 10], fill=(158, 27, 34),
           width=4)
    d.polygon([(x + w - 12, y + h - 10), (x + w - 24, y + h - 14),
               (x + w - 14, y + h - 2)], fill=(158, 27, 34))


def scene_ballot(d, x, y, w, h):
    """Marble ballot: coloured marbles dropping into a box."""
    d.rectangle([x, y, x + w, y + h], fill=(206, 226, 214))
    d.rectangle([x + 18, y + h - 34, x + w - 18, y + h - 8], fill=(140, 110, 70))
    d.rectangle([x + 30, y + h - 44, x + w - 30, y + h - 34], fill=(110, 86, 54))
    for i, (cx, cy, col) in enumerate([(30, 16, (158, 27, 34)),
                                       (58, 10, (20, 33, 61)),
                                       (86, 18, (198, 158, 62))]):
        d.ellipse([x + cx - 9, y + cy - 9, x + cx + 9, y + cy + 9], fill=col)


def scene_stars(d, x, y, w, h):
    """Night sky with stars for the briefs card."""
    d.rectangle([x, y, x + w, y + h], fill=(20, 33, 61))
    for cx, cy, r in [(14, 14, 3), (44, 26, 2), (70, 10, 3), (96, 22, 2),
                      (28, 38, 2), (82, 40, 3), (110, 14, 2)]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r],
                  fill=(250, 214, 130))


def card(d, x, y, w, h, scene, kicker, headline, body, source):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=INK, width=1)
    scene(d, x + 1, y + 1, w - 2, 38)
    tx = x + 12
    ty = y + 46
    d.text((tx, ty), kicker, font=font(sans_b, 15), fill=RED)
    ty += 20
    hl = wrap(d, headline, font(serif_b, 23), w - 24)
    ty = draw_lines(d, hl[:2], tx, ty, font(serif_b, 23), INK, 26)
    ty += 4
    bl = wrap(d, body, font(sans, 15), w - 24)
    ty = draw_lines(d, bl[:2], tx, ty, font(sans, 15), (40, 38, 34), 18)
    d.text((tx, ty + 4), source, font=font(sans, 13), fill=GREY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead
    d.rectangle([0, 0, W, 116], fill=NAVY)
    d.rectangle([0, 116, W, 120], fill=GOLD)
    d.text((28, 14), "THE WORLD TODAY", font=font(serif_b, 62), fill=(255, 255, 255))
    d.text((28, 84), "Sunday, 6 December 2026  •  News as reported by 13:45 UTC",
           font=font(sans, 20), fill=(214, 190, 130))

    # Lead story
    lx, ly, lw, lh = 28, 128, 968, 272
    d.rectangle([lx, ly, lx + lw, ly + lh], fill=CARD, outline=INK, width=2)
    d.text((lx + 20, ly + 12), "LEAD STORY  •  MIDDLE EAST",
           font=font(sans_b, 17), fill=RED)
    hl = wrap(d, "Israel Says It Killed Hamas Military Chief in Gaza Strike",
              font(serif_b, 36), 600)
    ty = draw_lines(d, hl, lx + 20, ly + 40, font(serif_b, 36), INK, 42)
    body = ("Israel's military said on Sunday it had killed Nafez Sabih, "
            "head of Hamas's armed wing, in an overnight airstrike on Gaza "
            "City -- the fifth commander to lead the group since October "
            "2023.")
    bl = wrap(d, body, font(sans, 19), 600)
    ty = draw_lines(d, bl, lx + 20, ty + 8, font(sans, 19), (40, 38, 34), 24)
    d.text((lx + 20, ly + lh - 28), "Source: Reuters  •  6 December 2026",
           font=font(sans_b, 16), fill=GREY)
    scene_lead(d, lx + 648, ly + 12, 300, lh - 24)

    # Six smaller cards: 2 columns x 3 rows
    cards = [
        (scene_mountains, "PAKISTAN",
         "Eight Hostages Killed as Reko Diq Siege Ends",
         "Eight hostages died in the militant attack on the Reko Diq "
         "mining camp, including three foreign workers.",
         "Source: Xinhua  •  6 December 2026"),
        (scene_dam, "UKRAINE",
         "Twelve Killed as Russian Missiles Hit Kyiv and Kaniv Dam",
         "Twelve people were killed in overnight Russian attacks on Kyiv "
         "and the Kaniv hydroelectric dam.",
         "Source: Reuters  •  6 December 2026"),
        (scene_tunnel, "CHINA",
         "Tunnel Truck Fire Kills 26 in Fujian",
         "A truck fire inside the Jikeng Tunnel killed 26 people, most "
         "of them bus passengers trapped behind the blaze.",
         "Source: CCTV  •  6 December 2026"),
        (scene_chart, "UNITED STATES",
         "U.S. Jobs Fell by 6,000 in November",
         "Employers cut 6,000 jobs in November, far short of the 90,000 "
         "economists expected -- the second fall in five months.",
         "Source: Associated Press  •  6 December 2026"),
        (scene_ballot, "THE GAMBIA",
         "Barrow Leads Early Count in Marble Vote",
         "President Adama Barrow led the count early on Sunday at about "
         "49 percent, with a fifth of results declared.",
         "Source: Gambian media  •  6 December 2026"),
        (scene_stars, "IN BRIEF",
         "Schumer to Retire in 2028; Gaia Maps Two Billion Stars",
         "Schumer will not seek another term in 2028. Gaia mapped two "
         "billion stars. Hadjar took a maiden F1 pole.",
         "Sources: NYT / ESA / F1  •  6 December 2026"),
    ]
    gx, gy = 28, 412
    cw, ch, gap = 476, 182, 12
    for i, (scene, kicker, headline, body, source) in enumerate(cards):
        cx = gx + (i % 2) * (cw + gap)
        cy = gy + (i // 2) * (ch + gap)
        card(d, cx, cy, cw, ch, scene, kicker, headline, body, source)

    # Footer
    d.line([28, 992, 996, 992], fill=RULE, width=1)
    d.text((28, 997), "All stories dated Sunday 6 December 2026 (UTC)  •  Sources: Reuters, AP, Xinhua, CCTV, NYT, ESA",
           font=font(sans, 13), fill=GREY)

    os.makedirs("/output", exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes",
          img.size[0], "x", img.size[1])


if __name__ == "__main__":
    main()
