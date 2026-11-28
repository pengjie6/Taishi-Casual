# -*- coding: utf-8 -*-
"""Build all new art for 乐捏趣玩闯关  (staging -> _art_new)."""
import os, sys, math, json
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance
import engine as E
from engine import (CREAM, CREAM_D, INK, INK_SOFT, CORAL, CORAL_D, PEACH, PEACH_D,
                    SUNNY, SUNNY_D, MINT, MINT_D, SKY, SKY_D, GRAPE, GRAPE_D,
                    GUM, GUM_D, SHADOW, clay, sticker, fit, m_rounded, m_ellipse,
                    grad_v, grad_v3, radial, tint_alpha, over, dilate, m_star,
                    m_poly, m_heart, drop_shadow, lighten, darken, lerp, noise,
                    screen_into, fit_bbox)

ROOT = r"D:/unitystudy/project/泡泡弹射"
SRC = os.path.join(ROOT, "Assets/Project Data/Game/Images")
BK = os.path.join(ROOT, "_art_backup_2026-11-27")   # pristine originals
OUT = os.path.join(ROOT, "_art_new")

# chocolate-clay UI base (keeps white text readable)
PLUM_T = (108, 78, 122)
PLUM_B = (58, 38, 70)
COCOA_T = (126, 88, 96)
COCOA_B = (74, 48, 60)
MILK_T = (255, 250, 240)
MILK_B = (247, 227, 201)


def opath(rel):
    return os.path.join(OUT, rel)


def save(rel, img, mode="RGBA"):
    p = opath(rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if mode == "RGB":
        img = img.convert("RGB")
    else:
        if img.mode != "RGBA":
            img = img.convert("RGBA")
    img.save(p, "PNG", optimize=True)
    return img


def _src(rel):
    b = os.path.join(BK, "Images", rel)
    return b if os.path.exists(b) else os.path.join(SRC, rel)


def orig(rel):
    return Image.open(_src(rel)).convert("RGBA")


def osize(rel):
    return Image.open(_src(rel)).size


# ------------------------------------------------------------------ recipes
def inner_keyline(img, px, color=CREAM, alpha=1.0, mask=None):
    """Draw a keyline that hugs the silhouette, staying inside the canvas."""
    a = img.getchannel("A")
    if mask is not None:
        a = mask
    outer = a
    inner = ImageChops.invert(dilate(ImageChops.invert(a), max(1, px)))
    ring = ImageChops.subtract(outer, inner)
    ring = ring.point(lambda v: int(v * alpha))
    lay = Image.new("RGBA", img.size, tuple(color) + (0,))
    lay.putalpha(ring)
    img.alpha_composite(lay)
    return img



def rrect_keyline(img, r, inset, width, color=CREAM, alpha=0.95):
    """Visible cream border for sprites whose shape fills the whole canvas."""
    w, h = img.size
    outer = m_rounded((w, h), max(2, r), bbox=(inset, inset, w - inset, h - inset))
    inner = m_rounded((w, h), max(1, r - width), bbox=(inset + width, inset + width,
                                                      w - inset - width, h - inset - width))
    ring = ImageChops.subtract(outer, inner)
    ring = ring.filter(ImageFilter.GaussianBlur(0.6)).point(lambda v: int(v * alpha))
    lay = Image.new("RGBA", img.size, tuple(color) + (0,))
    lay.putalpha(ring)
    img.alpha_composite(lay)
    return img


def disc_keyline(img, inset, width, color=CREAM, alpha=0.95):
    w, h = img.size
    outer = m_ellipse((w, h), (inset, inset, w - inset, h - inset))
    inner = m_ellipse((w, h), (inset + width, inset + width, w - inset - width, h - inset - width))
    ring = ImageChops.subtract(outer, inner)
    ring = ring.filter(ImageFilter.GaussianBlur(0.6)).point(lambda v: int(v * alpha))
    lay = Image.new("RGBA", img.size, tuple(color) + (0,))
    lay.putalpha(ring)
    img.alpha_composite(lay)
    return img


def panel9(size, r, c_top, c_bot, kpx=0, keyline=CREAM, light=0.55, ao=0.28,
           spec=(0.30, 0.16, 0.36, 0.13, 55), grain=0.05, plain=False):
    m = m_rounded(size, r)
    img = clay(m, c_top, c_bot, edge=0.30, top_light=light, ao=ao, grain=grain,
               spec=spec if not plain else None)
    if kpx:
        rrect_keyline(img, r, kpx, max(4, int(kpx * 1.6)), keyline)
    return img


def button9(size, r, col, lip=0.30, kpx=0, keyline=CREAM):
    """9-slice safe candy button: flat body, top sheen, bottom lip."""
    w, h = size
    m = m_rounded(size, r)
    c_top = lighten(col, 0.08)
    c_bot = darken(col, 0.06)
    img = clay(m, c_top, c_top, edge=0.0, grain=0.0)
    # flat mid body already; add bottom lip band
    lipm = m_rounded(size, r, bbox=(0, h * 0.55, w, h))
    lipm = lipm.filter(ImageFilter.GaussianBlur(max(1.0, h * 0.02)))
    a = ImageChops.multiply(lipm, m).point(lambda v: int(v * lip))
    img.alpha_composite(tint_alpha(darken(c_bot, 0.22), a))
    # top sheen
    shm = m_rounded(size, r, bbox=(w * 0.06, h * 0.05, w * 0.94, h * 0.30))
    shm = shm.filter(ImageFilter.GaussianBlur(max(2, h * 0.045)))
    img.alpha_composite(tint_alpha((255, 255, 255),
                                   ImageChops.multiply(shm, m).point(lambda v: int(v * 0.35))))
    # soft outer edge shade
    inv = ImageChops.invert(m)
    ish = ImageChops.multiply(inv.filter(ImageFilter.GaussianBlur(max(1.5, w * 0.03))), m)
    img.alpha_composite(tint_alpha(darken(col, 0.55), ish.point(lambda v: int(v * 0.22))))
    if kpx:
        rrect_keyline(img, r, kpx, max(3, int(kpx * 0.75)), keyline)
    img.putalpha(m)
    return img


def candy_disc(size, col, ring=None, kpx=0, keyline=CREAM):
    w, h = size
    m = m_ellipse(size, (2, 2, w - 2, h - 2))
    img = clay(m, lighten(col, 0.16), darken(col, 0.12), edge=0.32, top_light=0.6,
               ao=0.22, grain=0.05, spec=(0.32, 0.22, 0.30, 0.16, 95))
    if ring:
        rr = max(2, int(min(w, h) * 0.035))
        inner = ImageChops.invert(dilate(ImageChops.invert(m), rr))
        ring_ = ImageChops.subtract(inner, ImageChops.invert(dilate(ImageChops.invert(inner), rr)))
        img.alpha_composite(tint_alpha(ring, ring_.point(lambda v: int(v * 0.9))))
    if kpx:
        disc_keyline(img, kpx, max(3, int(kpx * 0.8)), keyline)
    return img


def glyph(size, mask, col, kpx=0, keyline=CREAM, flat=False):
    """Chunky clay glyph (icon) from an L mask."""
    if flat:
        img = Image.new("RGBA", size, (0, 0, 0, 0))
        lay = Image.new("RGBA", size, tuple(col) + (0,))
        lay.putalpha(mask)
        img.alpha_composite(lay)
    else:
        img = clay(mask, lighten(col, 0.18), darken(col, 0.12), edge=0.34,
                   top_light=0.65, ao=0.18, grain=0.04,
                   spec=(0.34, 0.22, 0.30, 0.16, 105))
    if kpx:
        inner_keyline(img, kpx, keyline, 1.0, mask=mask)
    return img


def ring_mask(size, r_outer, r_inner, cx=0.5, cy=0.5):
    w, h = size
    a = m_ellipse(size, (w * (cx - r_outer), h * (cy - r_outer),
                         w * (cx + r_outer), h * (cy + r_outer)))
    b = m_ellipse(size, (w * (cx - r_inner), h * (cy - r_inner),
                         w * (cx + r_inner), h * (cy + r_inner)))
    return ImageChops.subtract(a, b)


def rounded_bar(size, bbox, r):
    w, h = size
    return m_rounded(size, r, bbox=bbox)


def chevron(size, cx, cy, w_, h_, thick, up=True):
    s = 3
    W, H = size
    big = Image.new("L", (W * s, H * s), 0)
    d = ImageDraw.Draw(big)
    pts = [(cx - w_ / 2, cy + h_ / 2), (cx, cy - h_ / 2), (cx + w_ / 2, cy + h_ / 2)]
    if not up:
        pts = [(p[0], 2 * cy - p[1]) for p in pts]
    d.line([(x * s, y * s) for x, y in pts], fill=255, width=int(thick * s), joint="curve")
    for x, y in pts:
        d.ellipse([(x - thick / 2) * s, (y - thick / 2) * s,
                   (x + thick / 2) * s, (y + thick / 2) * s], fill=255)
    m = big.resize(size, Image.LANCZOS)
    return m.point(lambda v: 255 if v > 120 else 0)


def tick(size, cx, cy, w_, h_, thick):
    s = 3
    W, H = size
    big = Image.new("L", (W * s, H * s), 0)
    d = ImageDraw.Draw(big)
    pts = [(cx - w_ * 0.5, cy + h_ * 0.02), (cx - w_ * 0.12, cy + h_ * 0.42), (cx + w_ * 0.5, cy - h_ * 0.42)]
    d.line([(x * s, y * s) for x, y in pts], fill=255, width=int(thick * s), joint="curve")
    for x, y in pts:
        d.ellipse([(x - thick / 2) * s, (y - thick / 2) * s, (x + thick / 2) * s, (y + thick / 2) * s], fill=255)
    return big.resize(size, Image.LANCZOS).point(lambda v: 255 if v > 120 else 0)


def plus(size, arm_len, thick, cx=0.5, cy=0.5):
    w, h = size
    m1 = m_rounded(size, thick / 2, bbox=(w * cx - arm_len / 2, h * cy - thick / 2,
                                          w * cx + arm_len / 2, h * cy + thick / 2))
    m2 = m_rounded(size, thick / 2, bbox=(w * cx - thick / 2, h * cy - arm_len / 2,
                                          w * cx + thick / 2, h * cy + arm_len / 2))
    return ImageChops.lighter(m1, m2)


def cross(size, arm, thick, cx=0.5, cy=0.5, r=None):
    w, h = size
    s = 4
    big = Image.new("L", (w * s, h * s), 0)
    d = ImageDraw.Draw(big)
    cx_, cy_ = w * cx * s, h * cy * s
    a = arm * s
    d.line([(cx_ - a, cy_ - a), (cx_ + a, cy_ + a)], fill=255, width=int(thick * s))
    d.line([(cx_ + a, cy_ - a), (cx_ - a, cy_ + a)], fill=255, width=int(thick * s))
    rr = thick / 2
    for sx, sy in [(-a, -a), (a, -a), (-a, a), (a, a)]:
        d.ellipse([cx_ + sx - rr * s, cy_ + sy - rr * s, cx_ + sx + rr * s, cy_ + sy + rr * s], fill=255)
    return big.resize(size, Image.LANCZOS).point(lambda v: 255 if v > 110 else 0)


def gear_mask(size, teeth=8, r_out=0.46, r_in=0.36, hole=0.18):
    w, h = size
    s = 3
    big = Image.new("L", (w * s, h * s), 0)
    d = ImageDraw.Draw(big)
    cx, cy = w * s / 2, h * s / 2
    R = r_out * min(w, h) * s
    steps = teeth * 4
    pts = []
    for i in range(steps):
        ang = i * 2 * math.pi / steps - math.pi / 2
        k = i % 4
        rad = R if k in (0, 3) else R * 0.78
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    d.polygon(pts, fill=255)
    d.ellipse([cx - R * 0.80, cy - R * 0.80, cx + R * 0.80, cy + R * 0.80], fill=255)
    m = big.resize(size, Image.LANCZOS)
    m = m.point(lambda v: 255 if v > 120 else 0)
    hm = m_ellipse(size, (w * (0.5 - hole), h * (0.5 - hole), w * (0.5 + hole), h * (0.5 + hole)))
    return ImageChops.subtract(m, hm)


# ================================================================== UI layer
def b_coin():
    s = osize("Base/Currency/coin.png")
    w, h = s
    disc = candy_disc(s, (255, 202, 92), kpx=10)
    # inner cream ring
    ring = ImageChops.subtract(m_ellipse(s, (w * 0.14, h * 0.14, w * 0.86, h * 0.86)),
                               m_ellipse(s, (w * 0.19, h * 0.19, w * 0.81, h * 0.81)))
    disc.alpha_composite(tint_alpha((255, 246, 214), ring.point(lambda v: int(v * 0.75))))
    # star stamp
    st = m_star(s, w * 0.5, h * 0.5, w * 0.29, w * 0.135, 5, -90, ss=4)
    st = st.filter(ImageFilter.GaussianBlur(1.6)).point(lambda v: 255 if v > 118 else 0)
    stamp = clay(st, (255, 236, 176), (240, 176, 74), edge=.34, top_light=.6)
    disc.alpha_composite(stamp)
    inner_keyline(stamp, 4, (255, 250, 232), 0.55, mask=st)
    disc.alpha_composite(stamp)
    save("Base/Currency/coin.png", disc)


def b_ui():
    # ---- main panels (keep luminance family so white text stays readable)
    s = osize("UI/panel.png")
    save("UI/panel.png", panel9(s, 26, (255, 252, 246), (250, 236, 214), plain=True))

    s = osize("UI/panel_gradient.png")
    save("UI/panel_gradient.png", panel9(s, 26, (255, 250, 238), (255, 226, 196), plain=True,
                                          spec=(0.30, 0.14, 0.44, 0.16, 40)))

    s = osize("UI/panel_dark.png")           # 512, border 100/120/100/100
    save("UI/panel_dark.png", panel9(s, 96, PLUM_T, PLUM_B, kpx=10, light=0.42))

    s = osize("UI/panel_blue.png")
    save("UI/panel_blue.png", panel9(s, 96, (250, 253, 246), (219, 240, 222), kpx=10,
                                      light=0.6, spec=(0.30, 0.14, 0.40, 0.14, 45)))
    s = osize("UI/panel_red.png")
    save("UI/panel_red.png", panel9(s, 96, (150, 74, 92), (94, 42, 62), kpx=10, light=0.35))

    s = osize("UI/panel_alpha_grad.png")     # (unused-ish) soft vertical fade
    m = Image.new("L", s, 0)
    d = ImageDraw.Draw(m)
    for y in range(s[1]):
        a = int(255 * (1 - y / s[1]) ** 1.35)
        d.line([(0, y), (s[0], y)], fill=a)
    grad = grad_v(s, (255, 248, 235), (255, 232, 205))
    grad.putalpha(m)
    save("UI/panel_alpha_grad.png", grad)

    s = osize("UI/panel_outlined_dark.png")
    save("UI/panel_outlined_dark.png", panel9(s, 26, PLUM_T, PLUM_B, plain=True))

    # ---- buttons
    for name, col in [("UI/btn_green.png", (34, 164, 132)), ("UI/btn_orange.png", (232, 92, 82)),
                      ("UI/btn_purple.png", (132, 104, 226))]:
        s = osize(name)
        save(name, button9(s, 44, col, lip=0.34, kpx=7))

    # ---- close button : candy disc + cream X
    s = osize("UI/btn_close.png")
    disc = candy_disc(s, CORAL, kpx=9)
    xm = cross(s, s[0] * 0.24, s[0] * 0.115)
    xg = glyph(s, xm, CREAM, flat=False)
    xg = clay(xm, (255, 250, 240), (238, 222, 198), edge=0.3, top_light=0.6)
    disc.alpha_composite(xg)
    save("UI/btn_close.png", disc)

    # ---- big cross (requirement marker)
    s = osize("Base/Store/cross.png")
    xm = cross(s, s[0] * 0.30, s[0] * 0.155)
    save("Base/Store/cross.png", glyph(s, xm, CORAL, kpx=10))

    # ---- checkmark
    s = osize("UI/checkmark.png")
    tm = tick(s, s[0] * 0.5, s[1] * 0.5, s[0] * 0.78, s[1] * 0.8, s[0] * 0.24)
    save("UI/checkmark.png", glyph(s, tm, MINT_D, kpx=2))

    # ---- plus
    s = osize("UI/ic_plus.png")
    pm = plus(s, s[0] * 0.80, s[0] * 0.26)
    save("UI/ic_plus.png", glyph(s, pm, MINT, kpx=4))

    # ---- indicator diamond
    s = osize("UI/ic_indicator.png")
    dm = m_poly(s, [(s[0]*0.5, s[1]*0.06), (s[0]*0.94, s[1]*0.5), (s[0]*0.5, s[1]*0.94), (s[0]*0.06, s[1]*0.5)])
    dm = dm.filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 120 else 0)
    save("UI/ic_indicator.png", glyph(s, dm, SKY, kpx=5))

    # ---- settings gear
    s = osize("Base/Settings/ui_icon_settings.png")
    gm = gear_mask(s, teeth=8, r_out=0.47, r_in=0.37, hole=0.17)
    save("Base/Settings/ui_icon_settings.png", glyph(s, gm, CREAM, kpx=5))

    # ---- exit (door + arrow)
    s = osize("Base/Settings/exit.png")
    w, h = s
    door = m_rounded(s, w * 0.14, bbox=(w * 0.10, h * 0.10, w * 0.52, h * 0.92))
    door = ImageChops.subtract(door, m_rounded(s, w * 0.07, bbox=(w * 0.19, h * 0.22, w * 0.43, h * 0.80)))
    shaft = m_rounded(s, h * 0.055, bbox=(w * 0.30, h * 0.43, w * 0.80, h * 0.57))
    head = m_poly(s, [(w * 0.70, h * 0.28), (w * 0.98, h * 0.5), (w * 0.70, h * 0.72)])
    m = ImageChops.lighter(ImageChops.lighter(door, shaft), head)
    m = m.filter(ImageFilter.GaussianBlur(1.4)).point(lambda v: 255 if v > 120 else 0)
    save("Base/Settings/exit.png", glyph(s, m, CREAM, kpx=5))

    # ---- hearts
    s = osize("UI/heart.png")
    m = m_heart(s, (s[0] * 0.05, s[1] * 0.10, s[0] * 0.95, s[1] * 0.95))
    img = clay(m, (255, 172, 178), (222, 78, 118), edge=0.32, top_light=0.55, ao=0.22,
               grain=0.05, spec=(0.30, 0.24, 0.26, 0.13, 120))
    inner_keyline(img, 9, CREAM)
    save("UI/heart.png", img)

    s = osize("UI/heart_broken.png")
    m = m_heart(s, (s[0] * 0.05, s[1] * 0.10, s[0] * 0.95, s[1] * 0.95))
    img = clay(m, (146, 118, 156), (78, 60, 92), edge=0.32, top_light=0.4, ao=0.25, grain=0.05)
    inner_keyline(img, 9, (222, 208, 224))
    d = ImageDraw.Draw(img)
    pts = [(s[0] * 0.52, s[1] * 0.12)]
    for i in range(1, 9):
        y = s[1] * (0.12 + 0.10 * i)
        pts.append((s[0] * (0.52 + (0.075 if i % 2 else -0.075)), y))
    d.line(pts, fill=(255, 247, 233, 235), width=int(s[0] * 0.038), joint="curve")
    save("UI/heart_broken.png", img)

    s = osize("UI/heart_small.png")
    m = m_heart(s, (s[0] * 0.05, s[1] * 0.10, s[0] * 0.95, s[1] * 0.95))
    img = clay(m, (255, 172, 178), (222, 78, 118), edge=0.32, top_light=0.5, ao=0.2,
               spec=(0.30, 0.24, 0.26, 0.13, 110))
    inner_keyline(img, 3, CREAM)
    save("UI/heart_small.png", img)

    # ---- store icon : little clay shop with awning
    s = osize("UI/ic_store.png")
    w, h = s
    body = m_rounded(s, w * 0.06, bbox=(w * 0.18, h * 0.36, w * 0.82, h * 0.86))
    roof = m_poly(s, [(w * 0.10, h * 0.38), (w * 0.5, h * 0.10), (w * 0.90, h * 0.38)])
    base = m_rounded(s, w * 0.05, bbox=(w * 0.10, h * 0.34, w * 0.90, h * 0.48))
    shell = ImageChops.lighter(body, ImageChops.lighter(roof, base))
    shell = shell.filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 120 else 0)
    img = clay(shell, (255, 214, 168), (232, 150, 108), edge=0.3, top_light=0.55, ao=0.2,
               spec=(0.32, 0.20, 0.30, 0.15, 90))
    door = m_rounded(s, w * 0.05, bbox=(w * 0.40, h * 0.56, w * 0.60, h * 0.86))
    img.alpha_composite(tint_alpha(darken(COCOA_B, 0.1), door.point(lambda v: int(v * 200 / 255))))
    inner_keyline(img, 8, CREAM)
    # awning stripes
    for i in range(5):
        x0 = w * (0.14 + i * 0.145)
        st = m_rounded(s, w * 0.02, bbox=(x0, h * 0.34, x0 + w * 0.075, h * 0.47))
        img.alpha_composite(tint_alpha(CORAL if i % 2 == 0 else CREAM, st.point(lambda v: int(v * 235 / 255))))
    save("UI/ic_store.png", img)

    # ---- play / video icon
    s = osize("UI/ic_video.png")
    disc = candy_disc(s, SKY, kpx=9)
    w, h = s
    tri = m_poly(s, [(w * 0.40, h * 0.31), (w * 0.72, h * 0.5), (w * 0.40, h * 0.69)])
    tri = tri.filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 120 else 0)
    disc.alpha_composite(clay(tri, (255, 252, 244), (240, 226, 204), edge=0.28, top_light=0.5))
    save("UI/ic_video.png", disc)

    # ---- no-ads : prohibition sign (ring + bar)
    def prohibit(sz, ring_w, bar_w):
        w, h = sz
        m = ImageChops.subtract(m_ellipse(sz, (w * 0.02, h * 0.02, w * 0.98, h * 0.98)),
                                m_ellipse(sz, (w * 0.02 + ring_w, h * 0.02 + ring_w,
                                               w * 0.98 - ring_w, h * 0.98 - ring_w)))
        bar = m_rounded(sz, bar_w * 0.5, bbox=(w * 0.12, h * 0.5 - bar_w * 0.5,
                                              w * 0.88, h * 0.5 + bar_w * 0.5))
        bar = bar.rotate(-45, resample=Image.BICUBIC, center=(w * 0.5, h * 0.5))
        bar = ImageChops.multiply(bar, m_ellipse(sz, (w * 0.02, h * 0.02, w * 0.98, h * 0.98)))
        return ImageChops.lighter(m, bar)

    s = osize("UI/no_ads.png")
    save("UI/no_ads.png", glyph(s, prohibit(s, s[0] * 0.10, s[0] * 0.135), CREAM, kpx=6))
    s = osize("Store/ic_noads_small.png")
    save("Store/ic_noads_small.png", glyph(s, prohibit(s, s[0] * 0.10, s[0] * 0.125), (255, 232, 220), kpx=4))

    # ---- circle frame
    s = osize("UI/circle_frame_medium.png")
    w, h = s
    disc = candy_disc(s, (82, 58, 96), kpx=12)
    rm = ImageChops.subtract(
        m_ellipse(s, (w * 0.055, h * 0.055, w * 0.945, h * 0.945)),
        m_ellipse(s, (w * 0.155, h * 0.155, w * 0.845, h * 0.845)))
    disc.alpha_composite(tint_alpha(CORAL, rm.point(lambda v: int(v * 0.95))))
    rm2 = ImageChops.subtract(
        m_ellipse(s, (w * 0.150, h * 0.150, w * 0.850, h * 0.850)),
        m_ellipse(s, (w * 0.205, h * 0.205, w * 0.795, h * 0.795)))
    disc.alpha_composite(tint_alpha((255, 246, 232), rm2.point(lambda v: int(v * 0.5))))
    save("UI/circle_frame_medium.png", disc)

    # ---- hand pointer (tutorial)
    s = osize("UI/hand.png")
    w, h = s
    palm = m_rounded(s, w * 0.30, bbox=(w * 0.22, h * 0.42, w * 0.82, h * 0.94))
    finger = m_rounded(s, w * 0.15, bbox=(w * 0.42, h * 0.06, w * 0.62, h * 0.55))
    th = m_rounded(s, w * 0.10, bbox=(w * 0.14, h * 0.55, w * 0.34, h * 0.80))
    m = ImageChops.lighter(ImageChops.lighter(palm, finger), th)
    m = m.filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 120 else 0)
    img = clay(m, (255, 224, 206), (240, 176, 152), edge=0.3, top_light=0.55, ao=0.2,
               spec=(0.42, 0.28, 0.16, 0.18, 110))
    inner_keyline(img, 6, CREAM)
    save("UI/hand.png", img)

    # ---- hex decor pattern
    s = osize("UI/web.png")
    img = Image.new("RGBA", s, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = s[0] / 7.0
    for row in range(-1, 8):
        for col in range(-1, 8):
            cx = col * r * 1.5 + (r * 0.75 if row % 2 else 0)
            cy = row * r * 0.87
            pts = [(cx + math.cos(math.radians(60 * i - 30)) * r * 0.96,
                    cy + math.sin(math.radians(60 * i - 30)) * r * 0.96) for i in range(6)]
            d.line(pts + [pts[0]], fill=(255, 240, 216, 62), width=max(2, int(r * 0.10)), joint="curve")
    save("UI/web.png", img)

    # ---- window deco
    s = osize("Map/window.png")
    w, h = s
    m = m_rounded(s, w * 0.14, bbox=(w * 0.12, h * 0.08, w * 0.88, h * 0.94))
    m = ImageChops.subtract(m, m_rounded(s, w * 0.08, bbox=(w * 0.22, h * 0.18, w * 0.78, h * 0.86)))
    bar1 = m_rounded(s, w * 0.03, bbox=(w * 0.46, h * 0.14, w * 0.54, h * 0.90))
    bar2 = m_rounded(s, w * 0.03, bbox=(w * 0.18, h * 0.48, w * 0.82, h * 0.55))
    m = ImageChops.lighter(ImageChops.lighter(m, bar1), bar2)
    m = m.filter(ImageFilter.GaussianBlur(1.4)).point(lambda v: 255 if v > 120 else 0)
    save("Map/window.png", glyph(s, m, (255, 244, 226), kpx=3))

    # ---- shine / glow utilities stay neutral white (used as additive overlays)
    s = osize("Base/Misc/Shine.png")
    g = radial(s, (0.5, 0.5), 0.5, 2.4)
    img = Image.new("RGBA", s, (255, 255, 255, 0))
    img.putalpha(g.point(lambda v: int(v * 0.95)))
    save("Base/Misc/Shine.png", img)

    s = osize("Base/Misc/circle_glow.png")
    g = radial(s, (0.5, 0.5), 0.5, 2.0)
    img = Image.new("RGBA", s, (255, 255, 255, 0))
    img.putalpha(g.point(lambda v: int(v * 0.85)))
    save("Base/Misc/circle_glow.png", img)

    # ---- universal rounded base (tintable white)
    s = osize("Base/Misc/universal_back.png")
    save("Base/Misc/universal_back.png", panel9(s, 150, (255, 255, 255), (250, 250, 250), plain=True))
    s = osize("Base/Store/item_background.png")
    save("Base/Store/item_background.png", panel9(s, 56, (255, 255, 255), (255, 253, 246), plain=True))

    # ---- shine overlays (white diagonal)
    for name, r in [("UI/grad_shine_square.png", 60), ("UI/grad_shine_round.png", 250)]:
        s = osize(name)
        img = Image.new("RGBA", s, (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        w, h = s
        if "round" in name:
            m = m_ellipse(s, (0, 0, w - 1, h - 1))
            g = radial(s, (0.33, 0.28), 0.55, 1.6)
            lay = Image.new("RGBA", s, (255, 255, 255, 0))
            lay.putalpha(ImageChops.multiply(g, m))
            img.alpha_composite(lay)
        else:
            m = m_rounded(s, r)
            g = grad_v(s, (255, 255, 255), (255, 246, 232))
            lay = grad_v(s, (255, 255, 255), (255, 240, 220))
            lay.putalpha(m)
            img.alpha_composite(lay)
        save(name, img)

    # ---- gradient utility
    s = osize("Base/Store/gradient.png")
    save("Base/Store/gradient.png", grad_v(s, (255, 252, 245), (255, 236, 208)))

    # ---- text back plate (soft plate behind combo text)
    s = osize("Particles/text_back.png")
    m = m_rounded(s, s[1] * 0.45)
    g = grad_v(s, (255, 248, 236), (255, 226, 196))
    img = Image.new("RGBA", s, (0, 0, 0, 0))
    img.paste(g, (0, 0), m.filter(ImageFilter.GaussianBlur(1.2)))
    img.putalpha(m.filter(ImageFilter.GaussianBlur(6)))
    save("Particles/text_back.png", img)


# ------------------------------------------------------------ recolor utils
def duotone(img, c_dark, c_light, gamma=1.0, keep_sat=0.0):
    """Map luminance to a new two-colour ramp, keep alpha."""
    rgb = img.convert("RGB")
    lum = rgb.convert("L")
    if gamma != 1.0:
        lut = [int(255 * ((i / 255.0) ** gamma)) for i in range(256)]
        lum = lum.point(lut)
    dark = Image.new("RGB", img.size, c_dark)
    light = Image.new("RGB", img.size, c_light)
    out = Image.composite(light, dark, lum)
    if keep_sat > 0:
        out = Image.blend(out, rgb, keep_sat)
    out = out.convert("RGBA")
    out.putalpha(img.getchannel("A"))
    return out


def tint_rgb(img, color, amt=1.0):
    """Multiply RGB toward a colour (for white FX sheets)."""
    rgb = img.convert("RGB")
    solid = Image.new("RGB", img.size, color)
    out = ImageChops.multiply(rgb, solid) if amt >= 1 else Image.blend(rgb, ImageChops.multiply(rgb, solid), amt)
    out = out.convert("RGBA")
    out.putalpha(img.getchannel("A"))
    return out


def recolor(rel, fn):
    img = orig(rel)
    save(rel, fn(img))


# ================================================================== props
ING = {
    # path key            silhouette   body colour
    "Bat":               ("tri",       (247, 124, 122)),
    "Bones":             ("hex",       (255, 202, 92)),
    "Clover_leaf":       ("quatrefoil",(72, 203, 163)),
    "Crystal_blue":      ("diamond",   (86, 178, 238)),
    "Crystal_yellow":    ("star5",     (255, 208, 108)),
    "Eyeball":           ("circle",    (255, 156, 194)),
    "Feather":           ("shield",    (72, 204, 208)),
    "Flower_petal":      ("flower5",   (192, 162, 250)),
    "Shroom_purple":     ("star5b",    (152, 126, 232)),
    "Shroom_red":        ("pentagon",  (255, 170, 124)),
}


def silhouette(size, kind):
    w, h = size
    if kind in ("star5", "star5b"):
        m = m_star(size, w / 2, h * 0.52, w * 0.47, w * 0.215, 5, -90, ss=4)
    elif kind == "tri":
        m = m_poly(size, [(w * 0.5, h * 0.09), (w * 0.96, h * 0.90), (w * 0.04, h * 0.90)], ss=4)
    elif kind == "hex":
        pts = [(w / 2 + math.cos(math.radians(-90 + i * 60)) * w * 0.47,
                h * 0.5 + math.sin(math.radians(-90 + i * 60)) * h * 0.47) for i in range(6)]
        m = m_poly(size, pts, ss=4)
    elif kind == "diamond":
        m = m_poly(size, [(w * 0.5, h * 0.06), (w * 0.955, h * 0.5),
                          (w * 0.5, h * 0.94), (w * 0.045, h * 0.5)], ss=4)
    elif kind == "pentagon":
        pts = [(w / 2 + math.cos(math.radians(-90 + i * 72)) * w * 0.48,
                h * 0.52 + math.sin(math.radians(-90 + i * 72)) * h * 0.48) for i in range(5)]
        m = m_poly(size, pts, ss=4)
    elif kind == "shield":
        m = m_poly(size, [(w * 0.5, h * 0.05), (w * 0.93, h * 0.28),
                          (w * 0.80, h * 0.93), (w * 0.20, h * 0.93), (w * 0.07, h * 0.28)], ss=4)
    elif kind == "quatrefoil":
        m = Image.new("L", size, 0)
        for cx, cy in [(0.30, 0.30), (0.70, 0.30), (0.30, 0.70), (0.70, 0.70)]:
            m = ImageChops.lighter(m, m_ellipse(size, (w * (cx - 0.29), h * (cy - 0.29),
                                                       w * (cx + 0.29), h * (cy + 0.29))))
        m = ImageChops.lighter(m, m_ellipse(size, (w * 0.14, h * 0.14, w * 0.86, h * 0.86)))
    elif kind == "flower5":
        m = m_ellipse(size, (w * 0.30, h * 0.30, w * 0.70, h * 0.70))
        for i in range(5):
            a = math.radians(-90 + i * 72)
            cx, cy = 0.5 + math.cos(a) * 0.22, 0.5 + math.sin(a) * 0.22
            m = ImageChops.lighter(m, m_ellipse(size, (w * (cx - 0.235), h * (cy - 0.235),
                                                       w * (cx + 0.235), h * (cy + 0.235))))
    else:  # circle
        m = m_ellipse(size, (w * 0.05, h * 0.05, w * 0.95, h * 0.95))
    if kind not in ("quatrefoil", "flower5", "circle"):
        m = m.filter(ImageFilter.GaussianBlur(min(size) * 0.008)).point(lambda v: 255 if v > 115 else 0)
    return m


def b_ingredients():
    for key, (kind, col) in ING.items():
        for lvl in (1, 2, 3):
            rel = f"Ingredients/{key}/{key}_{lvl}.png"
            s = osize(rel)
            m = silhouette(s, kind)
            img = clay(m, lighten(col, 0.22), darken(col, 0.12), edge=0.30, top_light=0.62,
                       ao=0.20, grain=0.05,
                       spec=(0.32, 0.24, 0.24 if min(s) > 400 else 0.26, 0.13, 120))
            if lvl >= 2:
                w, h = s
                insets = [0.10] if lvl == 2 else [0.085, 0.235]
                for k, ins in enumerate(insets):
                    px = int(min(s) * ins)
                    inner = ImageChops.invert(dilate(ImageChops.invert(m), px))
                    ring = ImageChops.subtract(inner, ImageChops.invert(dilate(ImageChops.invert(inner), max(3, int(min(s) * 0.026)))))
                    img.alpha_composite(tint_alpha((255, 251, 238), ImageChops.multiply(ring, m).point(lambda v: int(v * 0.95))))
            inner_keyline(img, max(3, int(min(s) * 0.018)), CREAM, 1.0, mask=m)
            save(rel, img)


def b_items():
    # bomb (dark plum clay ball + fuse + spark)
    s = osize("Items/bomb.png")
    w, h = s
    ball = m_ellipse(s, (w * 0.06, h * 0.16, w * 0.80, h * 0.95))
    img = clay(ball, (92, 72, 108), (46, 34, 60), edge=0.34, top_light=0.55, ao=0.22,
               grain=0.05, spec=(0.30, 0.30, 0.22, 0.16, 130))
    fuse = m_rounded(s, w * 0.045, bbox=(w * 0.62, h * 0.06, w * 0.86, h * 0.19))
    img.alpha_composite(clay(fuse, CREAM, CREAM_D, edge=0.3, top_light=0.5))
    spark = m_star(s, w * 0.86, h * 0.10, w * 0.14, w * 0.055, 6, -90)
    img.alpha_composite(clay(spark, (255, 226, 120), (245, 168, 52), edge=0.3, top_light=0.6))
    inner_keyline(img, 6, CREAM)
    save("Items/bomb.png", img)

    # bounce platform (9-slice)
    s = osize("Items/bounce_platform.png")
    img = button9(s, 70, (68, 200, 172), lip=0.22, kpx=8)
    save("Items/bounce_platform.png", img)

    # ice platform
    s = osize("Items/ice_platform.png")
    img = button9(s, 60, (96, 186, 240), lip=0.20, kpx=8)
    save("Items/ice_platform.png", img)

    # spike (candy caltrop)
    s = osize("Items/spike.png")
    w, h = s
    pts = []
    for i in range(16):
        a = math.radians(-90 + i * 22.5)
        r = 0.47 if i % 2 == 0 else 0.24
        pts.append((w * 0.5 + math.cos(a) * w * r, h * 0.52 + math.sin(a) * h * r))
    m = m_poly(s, pts, ss=4).filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 115 else 0)
    img = clay(m, (255, 150, 140), (226, 82, 84), edge=0.30, top_light=0.55, ao=0.18,
               spec=(0.32, 0.26, 0.20, 0.14, 110))
    inner_keyline(img, 7, CREAM)
    save("Items/spike.png", img)


def b_cage():
    for rel, stunned in [("Cage/cage_default.png", False), ("Cage/cage_stun.png", True)]:
        s = osize(rel)
        w, h = s
        body = (214, 196, 228) if stunned else (255, 247, 234)
        body2 = (156, 132, 176) if stunned else (232, 208, 180)
        accent = (146, 118, 172) if stunned else (255, 154, 140)
        img = Image.new("RGBA", s, (0, 0, 0, 0))
        # dome
        dome = ImageChops.subtract(m_ellipse(s, (w * 0.16, h * 0.03, w * 0.84, h * 0.62)),
                                   m_rounded(s, w * 0.02, bbox=(0, h * 0.32, w, h)))
        dome = ImageChops.lighter(dome, m_rounded(s, w * 0.02, bbox=(w * 0.16, h * 0.31, w * 0.84, h * 0.36)))
        img.alpha_composite(clay(dome, body, body2, edge=.3, top_light=.6))
        # knob
        knob = m_ellipse(s, (w * 0.44, h * 0.005, w * 0.56, h * 0.07))
        img.alpha_composite(clay(knob, lighten(accent, .25), accent, edge=.3, top_light=.6))
        # vertical bars
        for i in range(6):
            x = w * (0.20 + i * 0.12)
            bar = m_rounded(s, w * 0.014, bbox=(x, h * 0.14, x + w * 0.030, h * 0.90))
            img.alpha_composite(clay(bar, lighten(accent, .30), accent, edge=.32, top_light=.6))
        # rings
        for yy in (0.30, 0.62):
            ring = m_rounded(s, w * 0.014, bbox=(w * 0.17, h * yy, w * 0.83, h * (yy + 0.030)))
            img.alpha_composite(clay(ring, lighten(accent, .15), accent, edge=.3, top_light=.55))
        # base
        base = m_rounded(s, w * 0.03, bbox=(w * 0.12, h * 0.88, w * 0.88, h * 0.97))
        img.alpha_composite(clay(base, body, body2, edge=.32, top_light=.65, ao=.3))
        inner_keyline(img, 8, CREAM if not stunned else (214, 198, 230), 0.85)
        save(rel, img)

    recolor("Cage/wing_animation.png", lambda i: duotone(tint_rgb(i, (255, 240, 226)), (206, 150, 140), (255, 250, 240), 0.9))
    recolor("Cage/wing_stunned.png", lambda i: duotone(tint_rgb(i, (226, 210, 240)), (150, 128, 170), (240, 232, 250), 0.9))


def b_crate():
    for i, broken in enumerate([0, 1, 2]):
        rel = f"Crate/crate_0{i+1}.png"
        s = osize(rel)
        w, h = s
        img = Image.new("RGBA", s, (0, 0, 0, 0))
        if broken == 2:
            # shattered: planks scattered
            for k, (x, y, rot) in enumerate([(0.24, 0.34, -14), (0.52, 0.24, 9), (0.48, 0.62, -26)]):
                pl = m_rounded(s, w * 0.03, bbox=(w * 0.05, h * 0.05, w * 0.60, h * 0.24))
                pl = pl.rotate(rot, resample=Image.BICUBIC, center=(w * 0.32, h * 0.14))
                lay = clay(pl, (255, 206, 158), (224, 156, 110), edge=.3, top_light=.55)
                img.alpha_composite(lay, (int(w * x - w * 0.32), int(h * y - h * 0.14)))
        else:
            body = m_rounded(s, w * 0.045, bbox=(w * 0.06, h * 0.10, w * 0.94, h * 0.92))
            img = clay(body, (255, 208, 162), (226, 152, 106), edge=.30, top_light=.62, ao=.24,
                       grain=.05, spec=(0.32, 0.18, 0.40, 0.14, 60))
            # inner frame + X braces
            fr = m_rounded(s, w * 0.035, bbox=(w * 0.13, h * 0.18, w * 0.87, h * 0.84))
            fr = ImageChops.subtract(fr, m_rounded(s, w * 0.025, bbox=(w * 0.20, h * 0.26, w * 0.80, h * 0.76)))
            img.alpha_composite(tint_alpha((255, 246, 232), fr.point(lambda v: int(v * 235 / 255))))
            d = ImageDraw.Draw(img)
            for a, b in [((0.18, 0.24), (0.82, 0.80)), ((0.82, 0.24), (0.18, 0.80))]:
                d.line([(w * a[0], h * a[1]), (w * b[0], h * b[1])], fill=(255, 246, 232, 235),
                       width=int(w * 0.045))
            if broken == 1:
                pts = [(w * 0.52, h * 0.12), (w * 0.44, h * 0.36), (w * 0.58, h * 0.52),
                       (w * 0.48, h * 0.74), (w * 0.56, h * 0.92)]
                d.line(pts, fill=(120, 70, 52, 210), width=int(w * 0.022), joint="curve")
            inner_keyline(img, 7, CREAM)
        save(rel, img)


def b_powerups():
    # arrows (double chevron) -> candy
    s = osize("Powerups/arrows_power.png")
    w, h = s
    m = ImageChops.lighter(chevron(s, w * 0.5, h * 0.40, w * 0.62, h * 0.30, w * 0.115),
                           chevron(s, w * 0.5, h * 0.66, w * 0.62, h * 0.30, w * 0.115))
    save("Powerups/arrows_power.png", glyph(s, m, (92, 186, 240), kpx=8))

    # bomb power
    s = osize("Powerups/bomb_power.png")
    w, h = s
    ball = m_ellipse(s, (w * 0.10, h * 0.22, w * 0.90, h * 0.96))
    img = clay(ball, (255, 146, 132), (222, 78, 86), edge=0.32, top_light=0.55, ao=0.2,
               grain=0.05, spec=(0.30, 0.32, 0.22, 0.17, 130))
    fu = m_rounded(s, w * 0.035, bbox=(w * 0.50, h * 0.10, w * 0.66, h * 0.26))
    fu = fu.rotate(-25, resample=Image.BICUBIC)
    img.alpha_composite(clay(fu, CREAM, CREAM_D, edge=.3, top_light=.5))
    inner_keyline(img, 8, CREAM)
    save("Powerups/bomb_power.png", img)

    # magnifier
    s = osize("Powerups/looking_glass_power.png")
    w, h = s
    ring = ImageChops.subtract(m_ellipse(s, (w * 0.12, h * 0.10, w * 0.80, h * 0.78)),
                               m_ellipse(s, (w * 0.28, h * 0.26, w * 0.64, h * 0.62)))
    handle = m_rounded(s, w * 0.075, bbox=(w * 0.60, h * 0.62, w * 0.90, h * 0.94))
    handle = handle.rotate(-45, resample=Image.BICUBIC, center=(w * 0.72, h * 0.74))
    m = ImageChops.lighter(ring, handle)
    m = m.filter(ImageFilter.GaussianBlur(1.6)).point(lambda v: 255 if v > 110 else 0)
    img = clay(m, (128, 226, 200), (44, 168, 142), edge=0.32, top_light=0.6, ao=0.18,
               spec=(0.32, 0.28, 0.20, 0.16, 120))
    glass = m_ellipse(s, (w * 0.27, h * 0.25, w * 0.65, h * 0.63))
    img.alpha_composite(tint_alpha((240, 253, 250), glass.point(lambda v: int(v * 70 / 255))))
    inner_keyline(img, 7, CREAM)
    save("Powerups/looking_glass_power.png", img)

    # magnet
    s = osize("Powerups/magnet_power.png")
    w, h = s
    m = ImageChops.subtract(m_rounded(s, w * 0.24, bbox=(w * 0.14, h * 0.06, w * 0.86, h * 0.94)),
                            m_rounded(s, w * 0.15, bbox=(w * 0.30, h * 0.22, w * 0.70, h * 1.02)))
    m = m.point(lambda v: 255 if v > 120 else 0)
    img = clay(m, (146, 206, 250), (64, 148, 216), edge=0.32, top_light=0.6, ao=0.18,
               spec=(0.30, 0.24, 0.22, 0.16, 110))
    # poles
    for x0 in (0.14, 0.62):
        p = m_rounded(s, w * 0.05, bbox=(w * x0, h * 0.70, w * (x0 + 0.24), h * 0.94))
        img.alpha_composite(tint_alpha(CORAL, p.point(lambda v: int(v * 235 / 255))))
    inner_keyline(img, 7, CREAM)
    save("Powerups/magnet_power.png", img)


def b_results():
    cols = [((110, 216, 176), (44, 170, 138)), ((120, 196, 244), (56, 146, 210)), ((255, 150, 158), (222, 82, 104))]
    for i, (c1, c2) in enumerate(cols, start=1):
        rel = f"Results/Result_{i}.png"
        s = osize(rel)
        w, h = s
        base = m_ellipse(s, (w * 0.30, h * 0.74, w * 0.70, h * 0.90))
        img = clay(base, (96, 70, 108), (54, 40, 66), edge=.35, top_light=.4)
        gem = m_poly(s, [(w * 0.5, h * 0.08), (w * 0.84, h * 0.38), (w * 0.68, h * 0.76),
                         (w * 0.32, h * 0.76), (w * 0.16, h * 0.38)], ss=4)
        gem = gem.filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 115 else 0)
        gi = clay(gem, lighten(c1, .25), c2, edge=.30, top_light=.65, ao=.18,
                  spec=(0.32, 0.26, 0.22, 0.18, 140))
        # facet line
        d = ImageDraw.Draw(gi)
        d.line([(w * 0.16, h * 0.38), (w * 0.84, h * 0.38)], fill=(255, 250, 238, 190), width=int(w * 0.02))
        inner_keyline(gi, 8, CREAM, 1.0, mask=gem)
        img.alpha_composite(gi)
        save(rel, img)


def b_store():
    # coin stacks
    for i in range(1, 4):
        rel = f"Store/ic_coins_pack_{i}.png"
        s = osize(rel)
        w, h = s
        img = Image.new("RGBA", s, (0, 0, 0, 0))
        n = i
        step = h * 0.13
        base_y = h * 0.70
        for k in range(n):
            cy = base_y - k * step
            cm = m_ellipse(s, (w * 0.22, cy - h * 0.075, w * 0.78, cy + h * 0.075))
            img.alpha_composite(clay(cm, (255, 222, 132), (226, 158, 52), edge=.34,
                                     top_light=.55, spec=(0.36, 0.28, 0.26, 0.09, 80)))
        top_y = base_y - (n - 1) * step
        top = m_ellipse(s, (w * 0.18, top_y - h * 0.135, w * 0.82, top_y + h * 0.135))
        cimg = clay(top, (255, 238, 158), (244, 184, 66), edge=.32, top_light=.68,
                    spec=(0.34, 0.30, 0.30, 0.13, 120))
        slot = m_rounded(s, w * 0.02, bbox=(w * 0.37, top_y - h * 0.042, w * 0.63, top_y + h * 0.042))
        cimg.alpha_composite(tint_alpha((130, 88, 52), slot.point(lambda v: int(v * 225 / 255))))
        inner_keyline(cimg, 6, CREAM, 1.0, mask=top)
        img.alpha_composite(cimg)
        save(rel, img)

    # infinity
    s = osize("Store/ic_infinity.png")
    w, h = s
    m = Image.new("L", s, 0)
    ring_l = ImageChops.subtract(m_ellipse(s, (w * 0.02, h * 0.06, w * 0.52, h * 0.94)),
                                 m_ellipse(s, (w * 0.14, h * 0.24, w * 0.40, h * 0.76)))
    ring_r = ImageChops.subtract(m_ellipse(s, (w * 0.48, h * 0.06, w * 0.98, h * 0.94)),
                                 m_ellipse(s, (w * 0.60, h * 0.24, w * 0.86, h * 0.76)))
    m = ImageChops.lighter(ring_l, ring_r)
    save("Store/ic_infinity.png", glyph(s, m, (96, 200, 240), kpx=3))

    # badge / header / cards
    s = osize("Store/badge_orange.png")
    save("Store/badge_orange.png", panel9(s, 72, (255, 176, 108), (232, 126, 70), kpx=9))
    s = osize("Store/header_orange.png")
    save("Store/header_orange.png", panel9(s, 72, (128, 92, 142), (76, 52, 90), kpx=9, light=0.45))

    cards = [("Store/panel_blue_store.png", (118, 190, 244), (62, 140, 210)),
             ("Store/panel_purple_store.png", (178, 158, 250), (120, 96, 216)),
             ("Store/panel_red_white.png", (255, 248, 236), (255, 220, 196)),
             ("Store/panel_yellow_white.png", (255, 236, 178), (255, 206, 120))]
    for rel, c1, c2 in cards:
        s = osize(rel)
        img = panel9(s, 96, c1, c2, kpx=10, light=0.6)
        w, h = s
        fr = m_rounded(s, 74, bbox=(w * 0.09, h * 0.09, w * 0.91, h * 0.91))
        fr = ImageChops.subtract(fr, m_rounded(s, 70, bbox=(w * 0.115, h * 0.115, w * 0.885, h * 0.885)))
        img.alpha_composite(tint_alpha((255, 250, 238), fr.point(lambda v: int(v * 0.55))))
        save(rel, img)

    # store background gradient
    s = osize("Store/background_gradient_store.png")
    save("Store/background_gradient_store.png", panel9(s, 40, (255, 250, 238), (250, 214, 214), plain=True))

    # blinder (zig-zag strip)
    s = osize("Store/blinder.png")
    w, h = s
    img = Image.new("RGBA", s, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    n = 16
    pts = [(0, 0)]
    for i in range(n + 1):
        x = w * i / n
        y = h * (0.55 if i % 2 == 0 else 1.0)
        pts.append((x, y))
    pts += [(w, 0)]
    d.polygon(pts, fill=(255, 246, 232, 255))
    img = img.filter(ImageFilter.GaussianBlur(1.2))
    save("Store/blinder.png", img)


def b_particles():
    # soft round glows -> warm cream
    for rel, tint in [("Particles/round.png", (255, 248, 236)),
                      ("Particles/round_gradient.png", (255, 236, 208)),
                      ("Particles/round_half.png", (255, 244, 228)),
                      ("Particles/round_small_blurry.png", (255, 248, 238))]:
        recolor(rel, lambda i, t=tint: tint_rgb(i, t))
    recolor("Particles/Fog.png", lambda i: tint_rgb(i, (255, 240, 224)))
    recolor("Particles/snow_01.png", lambda i: tint_rgb(i, (255, 251, 242)))
    recolor("Particles/star2.png", lambda i: tint_rgb(i, (255, 246, 226)))
    recolor("Particles/pop.png", lambda i: duotone(i, (255, 206, 168), (255, 252, 244), 0.95))
    recolor("Particles/pop_death.png", lambda i: duotone(i, (255, 190, 150), (255, 250, 240), 0.95))
    recolor("Particles/ice_spritesheet.png", lambda i: duotone(tint_rgb(i, (196, 240, 246)), (120, 200, 224), (250, 255, 255), 0.9))
    recolor("Particles/board.png", lambda i: duotone(i, (72, 50, 84), (120, 92, 134), 1.0))

    # projectile arrow / dot / line
    recolor("Projectile/arrow.png", lambda i: tint_rgb(i, (255, 156, 132)))
    recolor("Projectile/dot.png", lambda i: tint_rgb(i, (255, 248, 236)))
    recolor("Projectile/line.png", lambda i: tint_rgb(i, (255, 226, 196)))

    # bubble_2.png is the *surface* texture of the 3D bubble (mostly transparent glass)
    rel = "bubble_2.png"
    s = osize(rel)
    w, h = s
    m = m_ellipse(s, (w * 0.02, h * 0.02, w * 0.98, h * 0.98))
    def _erode(mask, px):
        out = mask
        left = int(px)
        while left > 0:
            k = 7 if left >= 3 else (left * 2 + 1)
            out = out.filter(ImageFilter.MinFilter(k))
            left -= (k - 1) // 2
        return out
    rim = ImageChops.subtract(m, _erode(m, int(min(s) * 0.05)))
    rim = rim.filter(ImageFilter.GaussianBlur(min(s) * 0.010))
    inner = radial(s, (0.5, 0.56), 0.46, 3.2).point(lambda v: int(v * 26 / 255))
    a = ImageChops.lighter(rim, inner)
    a = ImageChops.multiply(a, m)
    img = Image.new("RGBA", s, (255, 250, 240, 0))
    img.putalpha(a)
    # two clay speculars (kept soft so the shader rim still reads)
    for cx, cy, rx, ry, st in [(0.33, 0.24, 0.10, 0.075, 215), (0.68, 0.73, 0.045, 0.035, 150)]:
        sp = Image.new("L", s, 0)
        ImageDraw.Draw(sp).ellipse([w * (cx - rx), h * (cy - ry), w * (cx + rx), h * (cy + ry)], fill=255)
        sp = sp.filter(ImageFilter.GaussianBlur(min(s) * 0.02)).point(lambda v: int(v * st / 255))
        img.alpha_composite(tint_alpha((255, 255, 250), ImageChops.multiply(sp, m)))
    save(rel, img)

    # bubble_4.png is a UI decoration orb
    s = osize("bubble_4.png")
    w, h = s
    m = m_ellipse(s, (w * 0.03, h * 0.03, w * 0.97, h * 0.97))
    img = clay(m, (255, 253, 248), (238, 236, 246), edge=0.22, top_light=0.7, ao=0.10,
               spec=(0.32, 0.26, 0.26, 0.18, 150))
    save("bubble_4.png", img)

    # ice bubbles : mint frosted orbs
    for rel, crack in [("ice_bubble_3.png", 0), ("ice_bubble_3_cracked2.png", 1), ("ice_bubble_3_cracked3.png", 2)]:
        s = osize(rel)
        w, h = s
        m = m_ellipse(s, (w * 0.03, h * 0.03, w * 0.97, h * 0.97))
        img = clay(m, (196, 244, 240), (96, 196, 206), edge=0.26, top_light=0.7, ao=0.10,
                   spec=(0.30, 0.24, 0.30, 0.22, 170))
        d = ImageDraw.Draw(img)
        if crack >= 1:
            d.line([(w * 0.30, h * 0.34), (w * 0.44, h * 0.52), (w * 0.36, h * 0.66)],
                   fill=(255, 255, 255, 220), width=int(w * 0.012), joint="curve")
        if crack >= 2:
            d.line([(w * 0.62, h * 0.30), (w * 0.52, h * 0.46), (w * 0.66, h * 0.58),
                    (w * 0.58, h * 0.74)], fill=(255, 255, 255, 210), width=int(w * 0.012), joint="curve")
        inner_keyline(img, 4, (255, 255, 255), 0.5)
        save(rel, img)

    # Circle / level circle
    s = osize("Circle.png")
    save("Circle.png", candy_disc(s, (255, 250, 238), kpx=3))
    s = osize("Map/level_circle.png")
    save("Map/level_circle.png", candy_disc(s, (255, 248, 232), ring=CORAL, kpx=4))


def b_mapeditor():
    # chain of nodes
    s = osize("Map/chain.png")
    w, h = s
    img = Image.new("RGBA", s, (0, 0, 0, 0))
    n = 5
    for i in range(n):
        cx = w * (0.5 + (i - 2) * 0.175)
        cy = h * (0.5 + math.sin(i * 1.1) * 0.16)
        r = h * 0.30
        if i < n - 1:
            nx = w * (0.5 + (i - 1.5) * 0.175)
            ny = h * (0.5 + math.sin((i + 1) * 1.1) * 0.16)
            d = ImageDraw.Draw(img)
            d.line([(cx, cy), (nx, ny)], fill=(255, 196, 176, 210), width=int(h * 0.10))
        cm = m_ellipse(s, (cx - r, cy - r, cx + r, cy + r))
        img.alpha_composite(clay(cm, (255, 186, 162), (232, 112, 104), edge=.3, top_light=.6,
                                 spec=(0.32, 0.26, 0.28, 0.14, 110)))
    save("Map/chain.png", img)

    # editor icons: simple candy chips
    for rel, col in [("LevelEditor/bounce zone editor.png", (68, 200, 172)),
                     ("LevelEditor/cage editor.png", (120, 96, 136)),
                     ("LevelEditor/ice zone editor.png", (96, 186, 240)),
                     ("LevelEditor/spikes editor.png", (240, 104, 92)),
                     ("LevelEditor/teleport editor.png", (152, 126, 232)),
                     ("LevelEditor/teleport editor (sprite).png", (152, 126, 232)),
                     ("LevelEditor/wind zone editor.png", (255, 202, 92))]:
        s = osize(rel)
        w, h = s
        m = m_rounded(s, w * 0.16, bbox=(w * 0.08, h * 0.08, w * 0.92, h * 0.92))
        img = clay(m, lighten(col, .18), darken(col, .12), edge=.3, top_light=.6,
                   spec=(0.32, 0.22, 0.30, 0.15, 90))
        inner_keyline(img, 6, CREAM)
        save(rel, img)


# ================================================================== scenes
from PIL import ImageOps


def colorize_lut(img, dark, mid, light, gamma=1.0):
    rgb = img.convert("RGB")
    lum = rgb.convert("L")
    if gamma != 1.0:
        lum = lum.point([int(255 * ((i / 255.0) ** gamma)) for i in range(256)])
    out = ImageOps.colorize(lum, dark, light, mid=mid)
    out = out.convert("RGBA")
    out.putalpha(img.getchannel("A"))
    return out


def composite_opacity(base, layer, k):
    """Composite a layer at a global opacity without 8-bit alpha banding."""
    tmp = base.copy()
    tmp.alpha_composite(layer)
    return Image.blend(base, tmp, k)


def b_walls():
    # in-level backdrop : warm cocoa / sage clay, still dark enough for candy bubbles
    import random
    for rel, c1, c2, blob in [("wall_1.png", (96, 64, 84), (38, 24, 36), (255, 186, 150)),
                              ("wall_2.png", (58, 84, 78), (24, 36, 34), (168, 232, 202))]:
        s = osize(rel)
        img = grad_v(s, c1, c2).convert("RGBA")
        w, h = s
        rnd = random.Random(7)
        for i in range(10):
            cx, cy = rnd.uniform(0.02, 0.98), rnd.uniform(0.02, 0.98)
            r = rnd.uniform(0.18, 0.46)
            bm = m_ellipse(s, (w * (cx - r), h * (cy - r * 0.9), w * (cx + r), h * (cy + r * 0.9)))
            bm = bm.filter(ImageFilter.GaussianBlur(min(s) * 0.10))
            img = composite_opacity(img, tint_alpha(blob, bm), rnd.uniform(0.05, 0.11))
        # fine clay speckle
        d = ImageDraw.Draw(img)
        for i in range(1100):
            x, y = rnd.uniform(0, w), rnd.uniform(0, h)
            rr = rnd.uniform(1.0, 3.2)
            d.ellipse([x - rr, y - rr, x + rr, y + rr],
                      fill=(255, 236, 214, rnd.randint(4, 14)))
        # gentle vignette
        vg = radial(s, (0.5, 0.42), 0.95, 1.8)
        img = composite_opacity(img, tint_alpha((18, 10, 18), ImageChops.invert(vg)), 0.30)
        save(rel, img, "RGBA")

    # black utility (field texture / UI dim) -> warm near-black
    s = osize("black.png")
    img = Image.new("RGBA", s, (26, 18, 30, 255))
    d = ImageDraw.Draw(img)
    step = s[0] / 16
    for i in range(17):
        d.line([(i * step, 0), (i * step, s[1])], fill=(38, 27, 42, 255), width=2)
        d.line([(0, i * step), (s[0], i * step)], fill=(38, 27, 42, 255), width=2)
    save("black.png", img)


def b_loading():
    import random
    s = osize("UI/loading_bg.png")
    w, h = s
    img = grad_v3(s, (76, 50, 86), (52, 33, 58), (30, 19, 34), stops=(0, 0.40, 1)).convert("RGBA")
    rnd = random.Random(11)
    # crisp candy clay bubbles (opaque, different sizes, kept away from the centre)
    spots = [(0.14, 0.10, 0.075, CORAL), (0.86, 0.07, 0.060, MINT), (0.93, 0.30, 0.090, SUNNY),
             (0.05, 0.34, 0.055, SKY), (0.10, 0.80, 0.095, GUM), (0.90, 0.72, 0.075, GRAPE),
             (0.30, 0.93, 0.065, SKY), (0.72, 0.95, 0.085, CORAL), (0.20, 0.58, 0.040, MINT),
             (0.80, 0.52, 0.045, GUM)]
    for cx, cy, r, col in spots:
        rx, ry = r, r * w / h
        om = m_ellipse(s, (w * (cx - rx), h * (cy - ry), w * (cx + rx), h * (cy + ry)))
        om = om.filter(ImageFilter.GaussianBlur(min(s) * 0.004))
        orb = clay(om, lighten(col, .20), darken(col, .04), edge=.30, top_light=.55, ao=.20,
                   spec=(cx - rx * .32, cy - ry * .38, rx * .42, ry * .30, 150))
        inner_keyline(orb, max(3, int(w * 0.006)), (255, 250, 240), 0.9, mask=om)
        img = composite_opacity(img, orb, 0.95)
    # small floating dust
    d = ImageDraw.Draw(img)
    for i in range(60):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        r = rnd.uniform(1.5, 3.6)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 244, 226, rnd.randint(20, 70)))
    # soft halo behind the loading text area
    g = radial(s, (0.5, 0.44), 0.62, 2.4)
    img = composite_opacity(img, tint_alpha((255, 226, 196), g), 0.10)
    vg = radial(s, (0.5, 0.45), 1.05, 1.7)
    img = composite_opacity(img, tint_alpha((16, 9, 16), ImageChops.invert(vg)), 0.35)
    save("UI/loading_bg.png", img, "RGB")


def b_map():
    for rel in ["Map/map_c1.png", "Map/map_c2.png"]:
        img = orig(rel)
        base = colorize_lut(img, (56, 36, 60), (120, 72, 92), (228, 196, 178), 0.72)
        lum = img.convert("L")
        m = lum.point(lambda v: 255 if v > 72 else 0).filter(ImageFilter.GaussianBlur(1.6))
        lay = Image.new("RGBA", img.size, (255, 214, 150, 0))
        lay.putalpha(m.point(lambda v: int(v * 0.94)))
        base.alpha_composite(lay)
        save(rel, base, "RGB")
    # bottom plate
    rel = "Map/map_bottom.png"
    img = orig(rel)
    save(rel, colorize_lut(img, (56, 36, 60), (128, 78, 94), (255, 232, 200), 0.8))
    # unused leftovers
    for rel, fn in [("map v 0.1.png", lambda i: colorize_lut(i, (56, 36, 60), (120, 72, 92), (240, 208, 186), 0.75)),
                    ("bubble.png", lambda i: duotone(i, (255, 216, 190), (255, 252, 244), 0.9))]:
        if os.path.exists(os.path.join(SRC, rel)):
            save(rel, fn(orig(rel)))


def b_atlases():
    # 3d prop / wall atlases : warm re-grade, structure kept so UVs still line up
    gsrc = os.path.join(ROOT, "Assets/Project Data/Game")
    for rel, protect_w in [("Textures/bubble_map_atlas.png", 0), ("Textures/puzzle_atlas.png", 372)]:
        p = os.path.join(BK, "Textures", os.path.basename(rel))
        img = Image.open(p).convert("RGBA")
        out = colorize_lut(img, (58, 38, 58), (150, 100, 104), (255, 243, 224), 0.95)
        out = Image.blend(out.convert("RGB"), ImageEnhance.Color(out.convert("RGB")).enhance(1.18), 0.75).convert("RGBA")
        out.putalpha(img.getchannel("A"))
        if protect_w:
            # never touch the colour-swatch strip that the shader samples from
            w, h = img.size
            keep = Image.new("L", img.size, 0)
            ImageDraw.Draw(keep).rectangle([protect_w, 0, w, h], fill=255)
            out = Image.composite(out, img, keep)
        save(rel, out)

    rel = "Textures/light_gradient.png"
    img = Image.open(os.path.join(BK, "Textures", "light_gradient.png")).convert("RGBA")
    save(rel, tint_rgb(img, (255, 240, 220)))


def b_icon():
    s = (1024, 1024)
    img = Image.new("RGBA", s, (255, 247, 233, 255))
    w, h = s
    # background: soft cream radial + big clay rounded square
    bg = grad_v(s, (255, 250, 240), (255, 224, 194)).convert("RGBA")
    img.alpha_composite(bg)
    # decorative bubbles
    rnd = __import__("random").Random(3)
    spec = [(0.30, 0.30, 0.19, CORAL), (0.72, 0.26, 0.13, SUNNY), (0.74, 0.62, 0.17, MINT),
            (0.24, 0.70, 0.15, SKY), (0.5, 0.50, 0.235, GUM)]
    for cx, cy, r, col in spec:
        om = m_ellipse(s, (w * (cx - r), h * (cy - r), w * (cx + r), h * (cy + r)))
        om = om.filter(ImageFilter.GaussianBlur(2))
        orb = clay(om, lighten(col, .30), darken(col, .10), edge=.30, top_light=.62, ao=.20,
                   grain=.04, spec=(cx - r * .34, cy - r * .40, r * .42, r * .28, 165))
        inner_keyline(orb, 12, (255, 248, 236), 1.0, mask=om)
        # soft shadow under orb
        sh, pad = drop_shadow(orb, offset=(0, 10), blur=18, alpha=80)
        img.alpha_composite(sh.crop((pad, pad, pad + w, pad + h)))
    # smile on the big bubble
    d = ImageDraw.Draw(img)
    cx, cy, r = w * 0.5, h * 0.50, w * 0.235
    for ex in (-1, 1):
        d.ellipse([cx + ex * r * 0.34 - r * 0.055, cy - r * 0.14 - r * 0.075,
                   cx + ex * r * 0.34 + r * 0.055, cy - r * 0.14 + r * 0.075],
                  fill=(88, 62, 78, 235))
    d.arc([cx - r * 0.26, cy + r * 0.02, cx + r * 0.26, cy + r * 0.34], 20, 160,
          fill=(88, 62, 78, 235), width=int(r * 0.075))
    # cheek blush
    for ex in (-1, 1):
        d.ellipse([cx + ex * r * 0.62 - r * 0.12, cy + r * 0.06 - r * 0.07,
                   cx + ex * r * 0.62 + r * 0.12, cy + r * 0.06 + r * 0.07],
                  fill=(255, 138, 150, 120))
    save("Icon/icon.png", img)


def b_lights():
    # warm candle-ish glows used in the level/map props
    s = osize("Prop/light.png")
    g = radial(s, (0.5, 0.5), 0.5, 1.8)
    img = Image.new("RGBA", s, (255, 226, 178, 0))
    img.putalpha(g)
    save("Prop/light.png", img)
    s = osize("Prop/light_blurry.png")
    g = radial(s, (0.5, 0.5), 0.5, 1.5)
    img = Image.new("RGBA", s, (255, 220, 170, 0))
    img.putalpha(g)
    save("Prop/light_blurry.png", img)


def b_logo_plate():
    """A soft clay plaque used behind the title text (map/main menu logo)."""
    s = (1024, 320)
    w, h = s
    m = m_rounded(s, 120)
    img = clay(m, (255, 236, 204), (255, 196, 150), edge=.30, top_light=.65, ao=.25,
               grain=.05, spec=(0.28, 0.18, 0.40, 0.16, 70))
    inner_keyline(img, 14, (255, 250, 238), 1.0, mask=m)
    save("_logo/plate.png", img)
