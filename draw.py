#!/usr/bin/env python3
"""Draw the entry image: one front page summing up the world news of
Thursday 26 November 2026. Deterministic: fixed layout, fixed text,
no timestamps or randomness. Run locally with Pillow to regenerate
entry.png; the submitted program (main.py) only copies entry.png.

Stories (all reported on 26 November 2026):
 1. US proposes new tariffs on 14 trading partners (One Turn, Nov 26)
 2. Fuel tanker fire on Cairo ring road kills at least 31 (One Turn, Nov 26)
 3. Russia strikes Kyiv with ballistic missiles, 7 wounded; Ukraine says
    it hit five Russian jets at Savasleyka airbase (One Turn / Morning
    Briefing #228, Nov 26)
 4. Israeli strikes kill at least nine in Gaza, including a Hamas-appointed
    deputy education minister (Morning Briefing #228, Nov 26)
 5. North Korea's Kim Jong Un vows to build more nuclear weapons after
    ignoring Trump's overture (Economic Times, Nov 26)
 6. Memory chip shortage triples some RAM prices amid AI demand
    (Morning Briefing #228, Nov 26)
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
BG = (250, 247, 240)
INK = (22, 22, 26)
MUTED = (92, 88, 82)
CARD = (255, 255, 255)
LINE = (210, 203, 190)

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


STORIES = [
    ("ECONOMY", "WASHINGTON", (176, 44, 44),
     "US proposes tariffs on 14 partners",
     "New rates target China, the EU, Japan and India."),
    ("DISASTER", "CAIRO", (194, 108, 20),
     "Cairo tanker fire kills 31",
     "Fuel tanker overturned on the ring road; 21 hurt."),
    ("WAR", "KYIV", (38, 84, 160),
     "Russia hits Kyiv; Ukraine hits airbase",
     "7 wounded in Kyiv; Ukraine says it hit 5 jets."),
    ("MIDDLE EAST", "GAZA", (110, 64, 160),
     "Israeli strikes kill nine in Gaza",
     "Dead include a Hamas-appointed deputy minister."),
    ("ASIA", "PYONGYANG", (18, 128, 110),
     "Kim vows more nuclear weapons",
     "Ignores Trump's overture; signals expansion."),
    ("TECH", "GLOBAL", (70, 70, 70),
     "Chip shortage triples RAM prices",
     "AI demand and panic buying squeeze supply."),
]


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # Masthead
    d.text((48, 34), "THE WORLD IN ONE DAY", font=font(BOLD, 30), fill=MUTED)
    d.text((W - 48, 34), "make.fun  ·  ONE-DAY PAPER", font=font(REG, 24),
           fill=MUTED, anchor="ra")
    d.line([(48, 82), (W - 48, 82)], fill=INK, width=5)
    d.text((48, 100), "WORLD NEWS", font=font(BOLD, 92), fill=INK)
    d.text((48, 208), "Thursday, 26 November 2026", font=font(BOLD, 46),
           fill=(176, 44, 44))
    d.line([(48, 282), (W - 48, 282)], fill=INK, width=3)

    # Cards: 2 columns x 3 rows
    x0, y0 = 48, 300
    cw, ch, gap = 452, 204, 18
    f_cat = font(BOLD, 22)
    f_head = font(BOLD, 35)
    f_body = font(REG, 24)
    for i, (cat, place, color, head, body) in enumerate(STORIES):
        cx = x0 + (i % 2) * (cw + gap)
        cy = y0 + (i // 2) * (ch + gap)
        d.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=14,
                            fill=CARD, outline=LINE, width=2)
        d.rectangle([cx, cy, cx + 10, cy + ch], fill=color)
        tx = cx + 28
        d.text((tx, cy + 14), cat, font=f_cat, fill=color)
        d.text((cx + cw - 20, cy + 14), place, font=f_cat, fill=MUTED,
               anchor="ra")
        yy = cy + 46
        for ln in wrap(d, head, f_head, cw - 48):
            d.text((tx, yy), ln, font=f_head, fill=INK)
            yy += 42
        yy += 4
        for ln in wrap(d, body, f_body, cw - 48):
            d.text((tx, yy), ln, font=f_body, fill=MUTED)
            yy += 30

    # Footer
    fy = y0 + 3 * ch + 2 * gap + 18
    d.line([(48, fy), (W - 48, fy)], fill=LINE, width=2)
    d.text((48, fy + 14),
           "Sources: One Turn · Morning Briefing · Economic Times — 26 Nov 2026",
           font=font(REG, 22), fill=MUTED)

    img.save("entry.png", format="PNG", optimize=True)
    print("wrote entry.png", img.size)

    # The same image, base64-encoded as text: the repository is pushed
    # through a text-only channel, so main.py decodes this file instead
    # of shipping the PNG as a binary. draw.py regenerates both files.
    import base64
    data = open("entry.png", "rb").read()
    b64 = base64.encodebytes(data).decode("ascii")
    with open("image_data.txt", "w", encoding="ascii") as f:
        f.write(b64)
    print("wrote image_data.txt", len(b64), "chars")


if __name__ == "__main__":
    main()
