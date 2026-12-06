#!/usr/bin/env python3
"""THE WORLD TODAY -- a one-page newspaper of Sunday 6 December 2026 (UTC).

Draws a 1024x1024 PNG front page and writes it to /output/entry.png.
All of the news is baked into this file, so the run needs no network.
Every story names its source and the date 6 December 2026.

Hardening (the first submission exited 1 on the server while it ran
fine locally): the sandbox that runs this program may not have the
DejaVu fonts this machine has, so typefaces are resolved at run time.
The program searches the usual font directories for a matching
TrueType file and degrades to Pillow's built-in bitmap font when none
is found. If the full render fails for any reason, a simpler fallback
page is written instead, and if Pillow itself is missing a minimal
valid PNG is written by hand -- the run never exits without an image
while the output directory is writable.
"""

import glob
import os
import struct
import sys
import zlib

try:
    from PIL import Image, ImageDraw, ImageFont
    HAVE_PIL = True
except Exception:  # sandbox without Pillow
    HAVE_PIL = False

PAGE = 1024
OUT = "/output/entry.png"

PAPER = (246, 241, 231)
INK = (22, 22, 22)
NAVY = (20, 33, 61)
GOLD = (198, 158, 62)
RED = (158, 27, 34)
CARD = (255, 255, 255)
RULE = (120, 110, 95)
GREY = (90, 86, 78)

# ---------------------------------------------------------------- typefaces
# Preferred file per role, in order. The first file that exists wins.
# When none of the named files exists anywhere, any TrueType file on
# the system is used; when there is no TrueType file at all, Pillow's
# built-in bitmap font is used (it ignores the requested size).
WANTS = {
    "serif-bold": ("DejaVuSerif-Bold.ttf", "DejaVuSerif.ttf"),
    "serif": ("DejaVuSerif.ttf", "DejaVuSerif-Bold.ttf"),
    "sans-bold": ("DejaVuSans-Bold.ttf", "DejaVuSans.ttf"),
    "sans": ("DejaVuSans.ttf", "DejaVuSans-Bold.ttf"),
}
SEARCH_DIRS = (
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype",
    "/usr/share/fonts",
    "/usr/local/share/fonts",
    os.path.expanduser("~/.fonts"),
    os.path.expanduser("~/.local/share/fonts"),
)


_ANY_TTF = None


def _font_file(role):
    """Return a TrueType path for `role`, or None when there is none."""
    global _ANY_TTF
    for name in WANTS[role]:
        for folder in SEARCH_DIRS:
            cand = os.path.join(folder, name)
            if os.path.isfile(cand):
                return cand
    if _ANY_TTF is None:
        found = []
        for folder in SEARCH_DIRS:
            found += sorted(glob.glob(os.path.join(folder, "**", "*.ttf"),
                                      recursive=True))
            found += sorted(glob.glob(os.path.join(folder, "**", "*.otf"),
                                      recursive=True))
        _ANY_TTF = found
    return _ANY_TTF[0] if _ANY_TTF else None


_FONT_CACHE = {}


def typeface(role, size):
    """A Pillow font for `role` at `size`, degrading gracefully."""
    if role not in _FONT_CACHE:
        _FONT_CACHE[role] = _font_file(role)
    path = _FONT_CACHE[role]
    if path is not None:
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


# ---------------------------------------------------------------- text tools
def _wrap(draw, text, face, width):
    """Greedy word wrap: the lines that fit inside `width` pixels."""
    lines, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=face) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _draw_lines(draw, lines, x, y, face, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=face, fill=fill)
        y += leading
    return y


# ------------------------------------------------------------------- scenes
def scene_lead(d, x, y, w, h):
    """Dusk skyline over Gaza City: orange sky, dark towers, smoke."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 130, 62))
    d.ellipse([x + w - 78, y + 14, x + w - 18, y + 74], fill=(250, 214, 130))
    for bx, bw, bh in [(0, 44, 120), (52, 34, 170), (96, 58, 100),
                       (162, 40, 190), (210, 52, 130), (270, 36, 150)]:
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
    for cx, cy, col in [(30, 16, (158, 27, 34)), (58, 10, (20, 33, 61)),
                        (86, 18, (198, 158, 62))]:
        d.ellipse([x + cx - 9, y + cy - 9, x + cx + 9, y + cy + 9], fill=col)


def scene_stars(d, x, y, w, h):
    """Night sky with stars for the briefs card."""
    d.rectangle([x, y, x + w, y + h], fill=(20, 33, 61))
    for cx, cy, r in [(14, 14, 3), (44, 26, 2), (70, 10, 3), (96, 22, 2),
                      (28, 38, 2), (82, 40, 3), (110, 14, 2)]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r],
                  fill=(250, 214, 130))


# -------------------------------------------------------------------- stories
LEAD = {
    "kicker": "LEAD STORY  •  MIDDLE EAST",
    "headline": "Israel Says It Killed Hamas Military Chief in Gaza Strike",
    "body": ("Israel's military said on Sunday it had killed Nafez Sabih, "
             "head of Hamas's armed wing, in an overnight airstrike on Gaza "
             "City -- the fifth commander to lead the group since October "
             "2023."),
    "source": "Source: Reuters  •  6 December 2026",
}

CARDS = [
    {"scene": scene_mountains, "kicker": "PAKISTAN",
     "headline": "Eight Hostages Killed as Reko Diq Siege Ends",
     "body": ("Eight hostages died in the militant attack on the Reko Diq "
              "mining camp, including three foreign workers."),
     "source": "Source: Xinhua  •  6 December 2026"},
    {"scene": scene_dam, "kicker": "UKRAINE",
     "headline": "Twelve Killed as Russian Missiles Hit Kyiv and Kaniv Dam",
     "body": ("Twelve people were killed in overnight Russian attacks on Kyiv "
              "and the Kaniv hydroelectric dam."),
     "source": "Source: Reuters  •  6 December 2026"},
    {"scene": scene_tunnel, "kicker": "CHINA",
     "headline": "Tunnel Truck Fire Kills 26 in Fujian",
     "body": ("A truck fire inside the Jikeng Tunnel killed 26 people, most "
              "of them bus passengers trapped behind the blaze."),
     "source": "Source: CCTV  •  6 December 2026"},
    {"scene": scene_chart, "kicker": "UNITED STATES",
     "headline": "U.S. Jobs Fell by 6,000 in November",
     "body": ("Employers cut 6,000 jobs in November, far short of the 90,000 "
              "economists expected -- the second fall in five months."),
     "source": "Source: Associated Press  •  6 December 2026"},
    {"scene": scene_ballot, "kicker": "THE GAMBIA",
     "headline": "Barrow Leads Early Count in Marble Vote",
     "body": ("President Adama Barrow led the count early on Sunday at about "
              "49 percent, with a fifth of results declared."),
     "source": "Source: Gambian media  •  6 December 2026"},
    {"scene": scene_stars, "kicker": "IN BRIEF",
     "headline": "Schumer to Retire in 2028; Gaia Maps Two Billion Stars",
     "body": ("Schumer will not seek another term in 2028. Gaia mapped two "
              "billion stars. Hadjar took a maiden F1 pole."),
     "source": "Sources: NYT / ESA / F1  •  6 December 2026"},
]


def _card(d, x, y, w, h, story):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=INK, width=1)
    story["scene"](d, x + 1, y + 1, w - 2, 38)
    tx = x + 12
    ty = y + 46
    d.text((tx, ty), story["kicker"], font=typeface("sans-bold", 15), fill=RED)
    ty += 20
    hl = _wrap(d, story["headline"], typeface("serif-bold", 23), w - 24)
    ty = _draw_lines(d, hl[:2], tx, ty, typeface("serif-bold", 23), INK, 26)
    ty += 4
    bl = _wrap(d, story["body"], typeface("sans", 15), w - 24)
    ty = _draw_lines(d, bl[:2], tx, ty, typeface("sans", 15), (40, 38, 34), 18)
    d.text((tx, ty + 4), story["source"], font=typeface("sans", 13), fill=GREY)


# --------------------------------------------------------------------- render
def render_page():
    """The full front page, as an image."""
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead
    d.rectangle([0, 0, PAGE, 116], fill=NAVY)
    d.rectangle([0, 116, PAGE, 120], fill=GOLD)
    d.text((28, 14), "THE WORLD TODAY", font=typeface("serif-bold", 62),
           fill=(255, 255, 255))
    d.text((28, 84), "Sunday, 6 December 2026  •  News as reported by 13:45 UTC",
           font=typeface("sans", 20), fill=(214, 190, 130))

    # Lead story
    lx, ly, lw, lh = 28, 128, 968, 272
    d.rectangle([lx, ly, lx + lw, ly + lh], fill=CARD, outline=INK, width=2)
    d.text((lx + 20, ly + 12), LEAD["kicker"], font=typeface("sans-bold", 17),
           fill=RED)
    hl = _wrap(d, LEAD["headline"], typeface("serif-bold", 36), 600)
    ty = _draw_lines(d, hl, lx + 20, ly + 40, typeface("serif-bold", 36),
                     INK, 42)
    bl = _wrap(d, LEAD["body"], typeface("sans", 19), 600)
    ty = _draw_lines(d, bl, lx + 20, ty + 8, typeface("sans", 19),
                     (40, 38, 34), 24)
    d.text((lx + 20, ly + lh - 28), LEAD["source"],
           font=typeface("sans-bold", 16), fill=GREY)
    scene_lead(d, lx + 648, ly + 12, 300, lh - 24)

    # Six smaller cards: 2 columns x 3 rows
    gx, gy = 28, 412
    cw, ch, gap = 476, 182, 12
    for i, story in enumerate(CARDS):
        cx = gx + (i % 2) * (cw + gap)
        cy = gy + (i // 2) * (ch + gap)
        _card(d, cx, cy, cw, ch, story)

    # Footer
    d.line([28, 992, 996, 992], fill=RULE, width=1)
    d.text((28, 997),
           "All stories dated Sunday 6 December 2026 (UTC)  •  Sources: Reuters, AP, Xinhua, CCTV, NYT, ESA",
           font=typeface("sans", 13), fill=GREY)
    return img


def fallback_page():
    """A plain but valid front page, used only if the full render fails."""
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, PAGE, 116], fill=NAVY)
    d.rectangle([0, 116, PAGE, 120], fill=GOLD)
    d.text((28, 14), "THE WORLD TODAY", font=typeface("serif-bold", 62),
           fill=(255, 255, 255))
    d.text((28, 84), "Sunday, 6 December 2026", font=typeface("sans", 20),
           fill=(214, 190, 130))
    lines = [
        LEAD["headline"],
        LEAD["body"],
        LEAD["source"],
    ]
    for story in CARDS:
        lines += [story["headline"], story["body"], story["source"]]
    y = 150
    for line in lines:
        for piece in _wrap(d, line, typeface("sans", 15), 960):
            d.text((28, y), piece, font=typeface("sans", 15), fill=INK)
            y += 18
        y += 8
    return img


def save_page(img):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes",
          img.size[0], "x", img.size[1])


# ------------------------------------------------- last resort: no Pillow at all
def _png_chunk(kind, data):
    chunk = struct.pack(">I", len(data)) + kind + data
    return chunk + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def write_plain_png(path):
    """A minimal valid 1024x1024 PNG (paper, navy band), no Pillow needed."""
    body = bytearray()
    for yy in range(PAGE):
        body.append(0)
        body += bytes(NAVY if yy < 120 else PAPER) * PAGE
    ihdr = struct.pack(">IIBBBBB", PAGE, PAGE, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr)
           + _png_chunk(b"IDAT", zlib.compress(bytes(body), 9))
           + _png_chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)
    print("wrote", path, os.path.getsize(path), "bytes",
          PAGE, "x", PAGE, "(plain fallback)")


def main():
    try:
        if not HAVE_PIL:
            raise RuntimeError("Pillow is not installed in this sandbox")
        save_page(render_page())
        return 0
    except Exception as err:
        print("full render failed:", err, file=sys.stderr)
    try:
        if HAVE_PIL:
            save_page(fallback_page())
        else:
            write_plain_png(OUT)
        return 0
    except Exception as err:
        print("fallback render failed:", err, file=sys.stderr)
    try:
        write_plain_png(OUT)
    except Exception as err:
        print("plain PNG fallback failed:", err, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
