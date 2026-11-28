# -*- coding: utf-8 -*-
"""Preview harness: render a few sample assets to _artgen/preview.png"""
import os, sys, math
from PIL import Image, ImageDraw, ImageChops, ImageFilter
import engine as E
from engine import (CREAM, CREAM_D, INK, CORAL, CORAL_D, PEACH, PEACH_D, SUNNY, SUNNY_D,
                    MINT, MINT_D, SKY, SKY_D, GRAPE, GRAPE_D, GUM, GUM_D, SHADOW,
                    clay, sticker, fit, m_rounded, m_ellipse, grad_v, grad_v3, radial,
                    tint_alpha, over, dilate, m_star, m_poly, m_heart, drop_shadow)

S = 3

def panel(size, r, c1, c2, inner=True, keyline=CREAM):
    w, h = size
    m = m_rounded(size, r)
    img = clay(m, c1, c2, gloss=0.05, edge=0.26, top_light=0.55, ao=0.30,
               grain=0.06, spec=(0.30, 0.20, 0.26, 0.14, 55))
    return img


def button(size, r, c1, c2, lip):
    w, h = size
    m = m_rounded(size, r)
    img = clay(m, c1, c2, gloss=0.10, edge=0.26, top_light=0.7, ao=0.22,
               grain=0.05, spec=(0.34, 0.18, 0.22, 0.10, 85))
    # bottom lip (plasticky 3d)
    lipm = m_rounded(size, r * 0.9, bbox=(7, h - lip - 7, w - 7, h - 7))
    a = lipm.point(lambda v: int(v * 0.42))
    img.alpha_composite(tint_alpha(c2, a))
    hb = m_rounded(size, r * 0.6, bbox=(w * 0.16, h * 0.12, w * 0.84, h * 0.30))
    hb = hb.filter(ImageFilter.GaussianBlur(h * 0.035))
    img.alpha_composite(tint_alpha((255, 255, 255), hb.point(lambda v: int(v * 0.30))))
    return img


def coin(size=512):
    w, h = size, size
    m = m_ellipse((w, h), (10, 10, w - 10, h - 10))
    img = clay(m, (255, 226, 122), (240, 168, 52), gloss=0.42, edge=0.3,
               gloss_pos=(0.33, 0.22), gloss_r=0.5)
    # inner ring
    r2 = m_ellipse((w, h), (w * 0.14, h * 0.14, w * 0.86, h * 0.86))
    ring = Image.composite(r2, Image.new("L", (w, h), 0), m)
    ring = r2.point(lambda v: int(v * 0.0))
    # ring line
    line = Image.composite(r2, Image.new("L", (w, h), 0), Image.new("L", (w, h), 255))
    a = Image.composite(Image.new("L", (w, h), 255), Image.new("L", (w, h), 0), r2)
    return img


def heart(size=(512, 512), broken=False):
    w, h = size
    m = m_heart((w, h), (14, 18, w - 14, h - 12))
    img = clay(m, (255, 168, 186), (230, 92, 128), gloss=0.12, edge=0.3, top_light=0.5, ao=0.2,
               grain=0.05, spec=(0.29, 0.24, 0.17, 0.11, 95))
    if broken:
        # jagged split
        d = ImageDraw.Draw(img)
        pts = [(w * 0.5, h * 0.05)]
        for i in range(1, 9):
            y = h * (0.05 + 0.11 * i)
            x = w * (0.5 + (0.07 if i % 2 else -0.07))
            pts.append((x, y))
        d.line(pts, fill=(255, 247, 233, 255), width=int(w * 0.045), joint="curve")
    return img


def shape_charm(size, kind, c1, c2, stage=1):
    w, h = size
    if kind == "star":
        m = m_star((w, h), w / 2, h * 0.5, w * 0.46, w * 0.21, 5, -90, round_r=w*0.006)
    elif kind == "tri":
        m = m_poly((w, h), [(w*0.5, h*0.06), (w*0.965, h*0.90), (w*0.035, h*0.90)])
    elif kind == "hex":
        pts = []
        for i in range(6):
            a = math.radians(-90 + i * 60)
            pts.append((w/2 + math.cos(a) * w*0.47, h*0.5 + math.sin(a) * h*0.47))
        m = m_poly((w, h), pts)
    elif kind == "diamond":
        m = m_poly((w, h), [(w*0.5, h*0.04), (w*0.96, h*0.5), (w*0.5, h*0.96), (w*0.04, h*0.5)])
    else:
        m = m_ellipse((w, h), (10, 10, w-10, h-10))
    m = m.filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: 255 if v > 120 else 0)
    img = clay(m, c1, c2, gloss=0.06, edge=0.26, top_light=0.5, ao=0.18,
               grain=0.05, spec=(0.32, 0.25, 0.17, 0.12, 75))
    if stage >= 2:
        for k, inset in enumerate([0.16] if stage == 2 else [0.14, 0.34]):
            er = ImageChops.invert(E.dilate(ImageChops.invert(m), int(min(w, h) * inset * 0.5)))
            ring = ImageChops.subtract(er, ImageChops.invert(E.dilate(ImageChops.invert(er), max(3, int(min(w, h) * 0.035)))))
            img.alpha_composite(tint_alpha((255, 250, 238), ImageChops.multiply(ring, m).point(lambda v: int(v * 0.92))))
    return img


if __name__ == "__main__":
    from PIL import ImageFilter
    tiles = []
    tiles.append(("panel_blue", E.fit(sticker(panel((512, 512), 96, (150, 226, 255), (86, 186, 240)), sh_alpha=70), (300, 300))))
    tiles.append(("panel_cream", E.fit(sticker(panel((512, 512), 96, CREAM, CREAM_D), sh_alpha=70), (300, 300))))
    tiles.append(("btn", E.fit(sticker(button((156, 216), 44, (255, 150, 120), (240, 108, 92), 26)), (300, 300))))
    tiles.append(("coin", E.fit(sticker(coin(512)), (300, 300))))
    tiles.append(("heart", E.fit(sticker(heart()), (300, 300))))
    tiles.append(("star1", E.fit(sticker(shape_charm((512, 512), "star", (255, 226, 140), (240, 176, 62), 1)), (300, 300))))
    tiles.append(("star3", E.fit(sticker(shape_charm((512, 512), "star", (255, 226, 140), (240, 176, 62), 2)), (300, 300))))
    tiles.append(("coral", E.fit(sticker(shape_charm((512, 512), "tri", (255, 168, 148), (236, 116, 100), 1)), (300, 300))))
    cols = 4
    cell = 300
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * cell), (250, 240, 228))
    d = ImageDraw.Draw(sheet)
    for i, (n, im) in enumerate(tiles):
        im = E.fit(im, (cell - 20, cell - 20))
        sheet.paste(im, ((i % cols) * cell + 10, (i // cols) * cell + 10), im)
        d.text(((i % cols) * cell + 12, (i // cols) * cell + 12), n, fill=(0, 0, 0))
    sheet.save(os.path.join(os.path.dirname(__file__), "preview.png"))
    print("saved")
