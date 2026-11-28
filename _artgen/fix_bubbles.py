# -*- coding: utf-8 -*-
"""Round 2: make in-game pieces obvious.

Fixes:
  1. ingredient icons -> bold ink keyline + merge pips (readable through the
     bubble shader, which only uses icon luminance)
  2. bubble_2  -> neutral white rim ring (was a peach disc -> orange halo)
  3. bubble_4  -> crisp white jelly body with dome shading
  4. branch colours -> punchier, higher separation
Outputs into Assets directly (same size / same .meta) + preview mock.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import engine as E
from engine import (CREAM, INK, clay, m_ellipse, radial, tint_alpha, dilate,
                    lighten, darken, lerp, m_rounded, grad_v)
import build as B
from build import ING, silhouette, inner_keyline, osize

ROOT = r"D:/unitystudy/project/泡泡弹射"
SRC = os.path.join(ROOT, "Assets/Project Data/Game/Images")
PREV = os.path.join(ROOT, "_artgen")


def out(rel):
    return os.path.join(SRC, rel)


def save(rel, img):
    img.convert("RGBA").save(out(rel), "PNG", optimize=True)


# ------------------------------------------------------------------ helpers
def shrink(mask, px):
    if px <= 0:
        return mask
    return ImageChops.invert(dilate(ImageChops.invert(mask), px))


def pips(img, mask, col, n, s, cy=0.70, r=0.078, gap=1.95):
    """n dark pips in a row = merge stage, clipped to silhouette."""
    w, h = s
    lay = Image.new("L", s, 0)
    d = ImageDraw.Draw(lay)
    total = (n - 1) * gap * r
    for i in range(n):
        cx = 0.5 + (i - (n - 1) / 2.0) * (gap * r)
        rr = r * (1.0 if n <= 2 else 0.84)
        d.ellipse([w * (cx - rr), h * (cy - rr), w * (cx + rr), h * (cy + rr)], fill=255)
    lay = lay.filter(ImageFilter.GaussianBlur(max(1.0, min(s) * 0.006)))
    lay = ImageChops.multiply(lay, mask)
    img.alpha_composite(tint_alpha(col, lay))
    # tiny cream catch-light on each pip keeps them from reading as holes
    hl = Image.new("L", s, 0)
    d2 = ImageDraw.Draw(hl)
    for i in range(n):
        cx = 0.5 + (i - (n - 1) / 2.0) * (gap * r)
        d2.ellipse([w * (cx - r * 0.34), h * (cy - r * 0.92),
                    w * (cx + r * 0.30), h * (cy - r * 0.30)], fill=255)
    hl = ImageChops.multiply(hl.filter(ImageFilter.GaussianBlur(max(1.0, min(s) * 0.010))), mask)
    img.alpha_composite(tint_alpha(CREAM, hl.point(lambda v: int(v * 0.55))))


# ------------------------------------------------------------------ 1. ingredients
def rebuild_ingredients():
    for key, (kind, col) in ING.items():
        for lvl in (1, 2, 3):
            rel = f"Ingredients/{key}/{key}_{lvl}.png"
            s = osize(rel)
            m = silhouette(s, kind)
            img = clay(m, lighten(col, 0.34), darken(col, 0.16), edge=0.38, top_light=0.78,
                       ao=0.26, grain=0.04,
                       spec=(0.32, 0.22, 0.21 if min(s) > 400 else 0.24, 0.115, 150))
            ink_px = max(6, int(min(s) * 0.052))
            inner_keyline(img, ink_px, INK, 0.92, mask=m)
            # cream hairline just inside the ink -> candy sticker feel
            m2 = shrink(m, ink_px + max(2, int(min(s) * 0.008)))
            inner_keyline(img, max(3, int(min(s) * 0.009)), CREAM, 0.62, mask=m2)
            # merge stage pips (dark, so the shader shows them)
            pips(img, shrink(m, ink_px + int(min(s) * 0.02)), darken(col, 0.62), lvl, s,
                 cy=0.66 if kind not in ("tri", "star5", "star5b") else 0.68)
            save(rel, img)


# ------------------------------------------------------------------ 2 + 3. bubble textures
def rebuild_bubble_tex():
    S = 512
    # ---- body: white jelly dome (luma only -> keeps the tint vivid)
    m = m_ellipse((S, S), (2, 2, S - 3, S - 3))
    m = m.filter(ImageFilter.GaussianBlur(1.6)).point(lambda v: 255 if v > 96 else 0)
    body = grad_v((S, S), (255, 255, 255), (236, 232, 242))
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    img.paste(body, (0, 0), m)
    # lower-right shading -> makes it a ball, not a flat chip
    shade = radial((S, S), center=(0.66, 0.80), radius=0.78)
    a = ImageChops.multiply(shade, m).point(lambda v: int(v * 0.30))
    img.alpha_composite(tint_alpha((188, 180, 202), a))
    # broad top-left light
    gl = radial((S, S), center=(0.34, 0.24), radius=0.72)
    a = ImageChops.multiply(gl, m).point(lambda v: int(v * 0.55))
    img.alpha_composite(tint_alpha((255, 255, 255), a))
    # crisp edge falloff
    inv = ImageChops.invert(m)
    ish = ImageChops.multiply(inv.filter(ImageFilter.GaussianBlur(6)), m)
    img.alpha_composite(tint_alpha((196, 186, 208), ish.point(lambda v: int(v * 0.55))))
    img.putalpha(m)
    img.save(out("bubble_4.png"), "PNG", optimize=True)

    # ---- surface: pure white rim ring (no hue!) + faint inner sheen
    ring_out = m_ellipse((S, S), (1, 1, S - 2, S - 2))
    ring_in = m_ellipse((S, S), (S * 0.058, S * 0.058, S * 0.942, S * 0.942))
    ring = ImageChops.subtract(ring_out, ring_in).filter(ImageFilter.GaussianBlur(3.0))
    rim = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    rim.alpha_composite(tint_alpha((255, 255, 255), ring.point(lambda v: int(v * 0.96))))
    # soft outer glow
    glow = ImageChops.subtract(dilate(ring_out, 10), ring_in).filter(ImageFilter.GaussianBlur(9))
    rim.alpha_composite(tint_alpha((255, 255, 255), glow.point(lambda v: int(v * 0.26))))
    # top specular arc
    spec = Image.new("L", (S, S), 0)
    ImageDraw.Draw(spec).ellipse([S * 0.20, S * 0.14, S * 0.52, S * 0.40], fill=255)
    spec = spec.filter(ImageFilter.GaussianBlur(S * 0.055))
    rim.alpha_composite(tint_alpha((255, 255, 255), spec.point(lambda v: int(v * 0.55))))
    rim.save(out("bubble_2.png"), "PNG", optimize=True)


# ------------------------------------------------------------------ 4. colours
def punch_colors():
    p = os.path.join(ROOT, "Assets/Project Data/Content/Data/[Level Database].asset")
    t = open(p, encoding="utf-8").read()
    new = {
        "0.98, g: 0.55, b: 0.46": (0.99, 0.52, 0.44),   # coral
        "0.99, g: 0.81, b: 0.4": (1.0, 0.79, 0.33),     # sunny
        "0.55, g: 0.86, b: 0.64": (0.42, 0.83, 0.60),   # mint green
        "0.46, g: 0.7, b: 0.96": (0.38, 0.66, 0.98),    # sky
        "0.8, g: 0.62, b: 0.95": (0.74, 0.52, 0.98),    # grape
        "0.99, g: 0.63, b: 0.8": (1.0, 0.55, 0.76),     # gum pink
        "0.48, g: 0.86, b: 0.85": (0.34, 0.85, 0.83),   # teal
        "1.0, g: 0.74, b: 0.6": (1.0, 0.70, 0.52),      # peach
        "0.56, g: 0.56, b: 0.95": (0.62, 0.52, 0.99),   # violet
        "0.92, g: 0.4, b: 0.52": (0.95, 0.34, 0.48),    # raspberry
    }
    hits = 0
    for old, (r, g, b) in new.items():
        s = "backgroundColor: {r: %s, g: %s, b: %s, a: 1}" % (old.split(", g: ")[0],
                                                              old.split(", g: ")[1].split(", b: ")[0],
                                                              old.split(", b: ")[1])
        rep = "backgroundColor: {r: %.2f, g: %.2f, b: %.2f, a: 1}" % (r, g, b)
        if s in t:
            t = t.replace(s, rep)
            hits += 1
    open(p, "w", encoding="utf-8").write(t)
    print("branch colours updated:", hits)


# ------------------------------------------------------------------ preview
def luma(im):
    return im.convert("L")


def preview():
    """Approximate the bubble shader: fill = color * luma(color*icon)."""
    rows = []
    keys = list(ING.items())
    for key, (kind, col) in keys:
        tiles = []
        for lvl in (1, 2, 3):
            icon = Image.open(out(f"Ingredients/{key}/{key}_{lvl}.png")).convert("RGBA")
            icon = icon.resize((256, 256), Image.LANCZOS)
            tinted = Image.new("RGBA", icon.size, tuple(int(c * 255) for c in col) + (255,))
            tinted.putalpha(icon.getchannel("A"))
            tinted = Image.composite(tinted, Image.new("RGBA", icon.size, (0, 0, 0, 0)),
                                     icon.getchannel("A"))
            l = luma(tinted)
            base = Image.new("RGBA", icon.size, tuple(int(c * 255) for c in col) + (255,))
            # color * (color*icon).r  -> modulate
            mod = Image.composite(base, Image.new("RGBA", icon.size, (0, 0, 0, 0)),
                                  icon.getchannel("A"))
            arr = mod.split()
            lf = l.point(lambda v: max(40, int(v)))
            res = Image.merge("RGB", [ImageChops.multiply(arr[i], lf) for i in range(3)])
            res = res.convert("RGBA")
            res.putalpha(icon.getchannel("A"))
            tiles.append(res)
        rows.append((key, col, tiles))

    TW, TH = 180, 180
    W = TW * 3 + 20
    H = TH * len(rows) + 10 * len(rows)
    cv = Image.new("RGB", (W, H), (58, 44, 52))
    for i, (key, col, tiles) in enumerate(rows):
        for j, t in enumerate(tiles):
            tt = t.resize((TW, TH), Image.LANCZOS)
            cv.paste(tt.convert("RGB"), (j * TW, i * (TH + 10)), tt.getchannel("A"))
    cv.save(os.path.join(PREV, "pieces_preview.png"))
    print("preview ->", os.path.join(PREV, "pieces_preview.png"))


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "ing"):
        rebuild_ingredients()
        print("ingredients done")
    if which in ("all", "tex"):
        rebuild_bubble_tex()
        print("bubble textures done")
    if which in ("all", "col"):
        punch_colors()
    if which in ("all", "prev", "ing", "tex"):
        preview()
