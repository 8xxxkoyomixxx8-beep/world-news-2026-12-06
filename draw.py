#!/usr/bin/env python3
"""Build-time renderer for the 6 December 2026 news page.

Running this file draws entry.png, a single 1024x1024 broadsheet that
sums up Sunday 6 December 2026.  It is only used while preparing the
submission; the shipped entry point (main.py) never imports it.
"""

from PIL import Image, ImageDraw, ImageFont

PAGE_W = 1024
PAGE_H = 1024

BG = (238, 240, 242)
PANEL = (255, 255, 255)
SLATE = (20, 32, 43)
SLATE_SOFT = (52, 68, 82)
AMBER = (214, 132, 20)
BODY = (38, 44, 50)
FAINT = (110, 118, 126)
LINE = (178, 186, 194)

FONT_ROOT = "/usr/share/fonts/truetype/dejavu"
F_SERIF_B = FONT_ROOT + "/DejaVuSerif-Bold.ttf"
F_SANS_B = FONT_ROOT + "/DejaVuSans-Bold.ttf"
F_SANS = FONT_ROOT + "/DejaVuSans.ttf"
F_SANS_O = FONT_ROOT + "/DejaVuSansMono-Oblique.ttf"

_cache = {}


def font(path, size):
    if (path, size) not in _cache:
        _cache[(path, size)] = ImageFont.truetype(path, size)
    return _cache[(path, size)]


_meas = ImageDraw.Draw(Image.new("RGB", (4, 4)))


def width_of(font_obj, text):
    return _meas.textlength(text, font=font_obj)


def wrap(font_obj, text, limit):
    out, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if width_of(font_obj, trial) <= limit:
            cur = trial
        else:
            out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def para(draw, xy, text, font_obj, fill, limit, leading=1.25, max_lines=None):
    x, y = xy
    lines = wrap(font_obj, text, limit)
    if max_lines:
        lines = lines[:max_lines]
    step = int(font_obj.size * leading)
    for line in lines:
        draw.text((x, y), line, font=font_obj, fill=fill)
        y += step
    return y


def kicker(draw, xy, text, colour):
    x, y = xy
    draw.rectangle([x, y + 2, x + 10, y + 14], fill=colour)
    draw.text((x + 18, y), text.upper(), font=font(F_SANS_B, 17), fill=colour)
    return y + 26


def story_block(draw, box, region, colour, headline, summary, head_size=27,
                max_lines=3):
    x0, y0, x1, _ = box
    y = kicker(draw, (x0, y0), region, colour)
    y = para(draw, (x0, y), headline, font(F_SANS_B, head_size), SLATE,
             x1 - x0, leading=1.12)
    y += 4
    para(draw, (x0, y), summary, font(F_SANS, 19), BODY, x1 - x0,
         leading=1.28, max_lines=max_lines)


def draw_tunnel(draw, box):
    """Simple pictogram: tunnel mouth, a lorry silhouette and flames."""
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=14, fill=(24, 30, 38))
    cx = (x0 + x1) // 2
    base = y1 - 18
    # tunnel arch: outer shell, then the dark mouth inside it
    draw.pieslice([cx - 148, base - 196, cx + 148, base + 100], 180, 360,
                  fill=(52, 62, 74))
    draw.rectangle([cx - 148, base - 48, cx + 148, base], fill=(52, 62, 74))
    draw.pieslice([cx - 116, base - 164, cx + 116, base + 68], 180, 360,
                  fill=(13, 17, 23))
    draw.rectangle([cx - 116, base - 48, cx + 116, base], fill=(13, 17, 23))
    # road strip
    draw.rectangle([cx - 116, base - 26, cx + 116, base], fill=(70, 78, 88))
    # lorry box
    draw.rectangle([cx - 78, base - 104, cx + 30, base - 30],
                   fill=(196, 204, 212))
    draw.rectangle([cx + 30, base - 82, cx + 66, base - 30],
                   fill=(150, 160, 170))
    draw.ellipse([cx - 62, base - 42, cx - 34, base - 14], fill=(10, 12, 14))
    draw.ellipse([cx + 28, base - 42, cx + 56, base - 14], fill=(10, 12, 14))
    # flames above the trailer
    for dx, h, col in [(-52, 52, (232, 92, 30)), (-16, 76, (244, 144, 32)),
                       (22, 48, (232, 92, 30)), (52, 32, (250, 184, 64))]:
        draw.polygon([(cx + dx - 15, base - 104), (cx + dx, base - 104 - h),
                      (cx + dx + 15, base - 104)], fill=col)
    draw.text((x0 + 18, y0 + 16), "JIKENG TUNNEL, FUJIAN",
              font=font(F_SANS_B, 16), fill=(214, 222, 230))


def main():
    img = Image.new("RGB", (PAGE_W, PAGE_H), BG)
    d = ImageDraw.Draw(img)

    # ---- masthead ------------------------------------------------------
    d.rectangle([0, 0, PAGE_W, 140], fill=SLATE)
    d.text((40, 34), "THE WORLD IN ONE PAGE", font=font(F_SERIF_B, 32),
           fill=(255, 255, 255))
    d.text((42, 88), "Eight stories that shaped the day",
           font=font(F_SANS_O, 19), fill=(178, 192, 204))
    date_f = font(F_SANS_B, 24)
    date_txt = "SUNDAY 6 DECEMBER 2026"
    dw = width_of(date_f, date_txt)
    box_x = PAGE_W - 40 - dw - 32
    d.rounded_rectangle([box_x, 30, PAGE_W - 40, 110], radius=10, fill=AMBER)
    d.text((box_x + 16, 46), date_txt, font=date_f, fill=(255, 255, 255))
    d.text((box_x + 16, 78), "The day in brief",
           font=font(F_SANS, 16), fill=(255, 244, 224))

    # ---- lead story ----------------------------------------------------
    d.rounded_rectangle([32, 158, 992, 408], radius=12, fill=PANEL)
    story_block(
        d, (56, 180, 600, 408), "China - disaster", (186, 44, 32),
        "Tunnel fire in Fujian kills 26",
        "A semi-trailer caught fire just before midnight inside the "
        "2.4 km Jikeng Tunnel on the Shenyang-Haikou Expressway. Smoke "
        "trapped the vehicles behind it; most of the dead were on a bus.",
        head_size=38, max_lines=4)
    draw_tunnel(d, (628, 180, 968, 384))

    # ---- middle grid: two columns, two rows ----------------------------
    top = 426
    row_h = 184
    col_x = [(32, 500), (524, 992)]
    cells = [
        ("Pakistan - Balochistan", (30, 110, 60),
         "Mine attack ends: 8 dead, gunmen killed",
         "Gunmen stormed Barrick's Reko Diq mine camp, killing eight. "
         "All seven attackers died; 1,000 workers got out."),
        ("United States - Texas", (90, 70, 140),
         "Fort Hood shooter executed by firing squad",
         "Nidal Hasan, who killed 13 at Fort Hood in 2009, was executed "
         "there by firing squad: the first US military execution since "
         "1961."),
        ("Ukraine war - Doha", (36, 84, 140),
         "MI6 chief: over 600,000 Russian troops killed",
         "Blaise Metreweli told the Doha Forum over 600,000 Russian "
         "troops have been killed in Ukraine, of 1.6m casualties "
         "in all."),
        ("Yemen - Middle East", (168, 96, 20),
         "Coalition strikes Houthi missile launchers",
         "The Saudi-led coalition struck two ballistic missile launchers "
         "in Sanaa and Dhamar used in attacks on Jazan and Riyadh."),
    ]
    for idx, (region, colour, head, summary) in enumerate(cells):
        cx0, cx1 = col_x[idx % 2]
        cy0 = top + (idx // 2) * row_h
        d.rounded_rectangle([cx0, cy0, cx1, cy0 + row_h - 14], radius=10,
                            fill=PANEL)
        story_block(d, (cx0 + 22, cy0 + 15, cx1 - 22, cy0 + row_h - 14),
                    region, colour, head, summary, head_size=24)

    # ---- bottom row ------------------------------------------------------
    by = top + 2 * row_h  # 794
    d.rounded_rectangle([32, by, 500, 950], radius=10, fill=PANEL)
    story_block(
        d, (54, by + 14, 478, 950), "Greece - cyberattack", (20, 110, 110),
        "Tax portal shut in cyberattack",
        "Greece took its tax portal offline for hours after a "
        "cyberattack on the government's core digital system.",
        head_size=23)
    d.rounded_rectangle([524, by, 992, 950], radius=10, fill=PANEL)
    story_block(
        d, (546, by + 14, 970, 950), "Venezuela - politics", (140, 40, 90),
        "Stones pelt Machado's convoy",
        "Stones and bottles were thrown at opposition leader Machado's "
        "convoy in western Venezuela; nobody was hurt.",
        head_size=23)

    # ---- footer strip: sport -------------------------------------------
    d.rectangle([0, 962, PAGE_W, PAGE_H], fill=SLATE)
    d.text((40, 972), "CHESS - GENEVA: World Championship Game 10 today.",
           font=font(F_SANS_B, 20), fill=(255, 255, 255))
    d.text((40, 998), "Sindarov leads champion Gukesh 5.5-3.5, with five "
                      "games to play.",
           font=font(F_SANS, 17), fill=(196, 208, 218))
    img.save("entry.png", format="PNG", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
