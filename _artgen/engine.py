# -*- coding: utf-8 -*-
"""Clay-toy art engine (pure PIL, no external deps).

Style target: 乐捏趣玩闯关
 - hand-kneaded plasticine / craft-toy look
 - bright cream + candy palette, no dark thin outlines
 - sticker keyline + soft warm drop shadow
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

# ---------------------------------------------------------------- palette
CREAM     = (255, 247, 233)
CREAM_D   = (255, 233, 203)
INK       = (74, 56, 84)
INK_SOFT  = (109, 88, 118)

CORAL     = (255, 122, 107)
CORAL_D   = (226, 84, 78)
PEACH     = (255, 176, 137)
PEACH_D   = (238, 138, 104)
SUNNY     = (255, 199, 74)
SUNNY_D   = (232, 160, 48)
MINT      = (95, 219, 181)
MINT_D    = (46, 176, 143)
SKY       = (94, 195, 242)
SKY_D     = (52, 148, 208)
GRAPE     = (168, 139, 250)
GRAPE_D   = (124, 96, 214)
GUM       = (255, 154, 200)
GUM_D     = (224, 112, 158)
SHADOW    = (150, 96, 74)

POP = [CORAL, SUNNY, MINT, SKY, GRAPE, GUM, PEACH]


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(len(a)))


def lighten(c, t):
    return lerp(c, (255, 255, 255), t)


def darken(c, t):
    return lerp(c, (0, 0, 0), t)


# ---------------------------------------------------------------- masks
def solid(size, color=(255, 255, 255, 255)):
    return Image.new("RGBA", size, color)


def empty(size):
    return Image.new("RGBA", (max(1, size[0]), max(1, size[1])), (0, 0, 0, 0))


def dilate(mask, px):
    """Grow an L mask by px using blur+threshold (soft, cheap)."""
    if px <= 0:
        return mask
    r = max(1.0, px * 0.55)
    m = mask.filter(ImageFilter.GaussianBlur(r))
    # threshold so that growth is roughly px
    t = int(max(8, 190 - px * 22))
    return m.point(lambda v: 255 if v >= t else 0)


def soft_mask(mask, r):
    return mask.filter(ImageFilter.GaussianBlur(max(0.4, r)))


# ---------------------------------------------------------------- gradients
def grad_v(size, c_top, c_bot):
    w, h = size
    h = max(1, h)
    strip = Image.new("RGB", (1, h))
    d = ImageDraw.Draw(strip)
    for y in range(h):
        t = y / max(1, h - 1)
        # ease
        t = t ** 0.92
        d.point((0, y), lerp(c_top, c_bot, t))
    return strip.resize(size, Image.BILINEAR).convert("RGBA")


def grad_v3(size, c1, c2, c3, stops=(0.0, 0.55, 1.0)):
    w, h = size
    h = max(1, h)
    strip = Image.new("RGB", (1, h))
    d = ImageDraw.Draw(strip)
    for y in range(h):
        t = y / max(1, h - 1)
        if t <= stops[1]:
            tt = t / stops[1] if stops[1] else 0
            c = lerp(c1, c2, tt)
        else:
            tt = (t - stops[1]) / max(1e-6, (1 - stops[1]))
            c = lerp(c2, c3, tt)
        d.point((0, y), c)
    return strip.resize(size, Image.BILINEAR).convert("RGBA")


def radial(size, center=(0.5, 0.5), radius=0.5, power=2.0):
    """Smooth radial alpha blob (white on black) as an L mask."""
    W = max(16, size[0] // 8)
    H = max(16, size[1] // 8)
    img = Image.new("L", (W, H), 0)
    px = img.load()
    cx, cy = center[0] * W, center[1] * H
    rx = max(0.6, radius * W)
    ry = max(0.6, radius * H)
    for y in range(H):
        dy = (y + 0.5 - cy) / ry
        for x in range(W):
            dx = (x + 0.5 - cx) / rx
            d = math.hypot(dx, dy)
            v = 0.0 if d >= 1.0 else (1.0 - d) ** power
            px[x, y] = int(255 * v)
    img = img.filter(ImageFilter.GaussianBlur(max(0.5, W * 0.01)))
    return img.resize(size, Image.BICUBIC)


def noise(size, sigma=7):
    n = Image.effect_noise((max(2, size[0] // 2), max(2, size[1] // 2)), sigma)
    n = n.resize(size, Image.BILINEAR)
    # center around 128
    return n


# ---------------------------------------------------------------- compositing
def tint_alpha(color, alpha):
    """RGBA layer of a flat color with the given L alpha."""
    lay = Image.new("RGBA", alpha.size, tuple(color) + (0,))
    lay.putalpha(alpha)
    return lay


def screen_into(base, layer, opacity=1.0):
    """Screen a white-ish RGBA layer onto base (respecting its alpha)."""
    if opacity <= 0:
        return base
    l = layer
    if opacity < 1:
        a = l.getchannel("A").point(lambda v: int(v * opacity))
        l = l.copy()
        l.putalpha(a)
    rgb = ImageChops.screen(base.convert("RGB"), l.convert("RGB"))
    out = rgb.convert("RGBA")
    a = ImageChops.lighter(base.getchannel("A"), l.getchannel("A"))
    out.putalpha(a)
    return out


def over(base, layer):
    base.alpha_composite(layer)
    return base


def drop_shadow(img, offset=(0, 10), blur=14, color=SHADOW, alpha=110, grow=0):
    w, h = img.size
    pad = int(blur * 2.4 + grow + max(abs(offset[0]), abs(offset[1])))
    canvas = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    a = img.getchannel("A")
    if grow:
        a = dilate(a, grow)
    a = a.filter(ImageFilter.GaussianBlur(blur))
    if alpha < 255:
        a = a.point(lambda v: int(v * alpha / 255.0))
    sh = Image.new("RGBA", canvas.size, tuple(color) + (0,))
    sh.putalpha(Image.new("L", canvas.size, 0))
    sh.paste(tint_alpha(color, a), (pad + offset[0], pad + offset[1]))
    canvas.alpha_composite(sh)
    canvas.alpha_composite(img, (pad, pad))
    return canvas, pad


# ---------------------------------------------------------------- core clay
def clay(mask, c_top, c_bot, gloss=0.0, edge=0.30, grain=0.0,
         bottom_shade=0.0, gloss_pos=(0.34, 0.26), gloss_r=0.62, rim=None,
         top_light=0.0, ao=0.0, spec=None):
    """Build an RGBA 'clay' render for the given L mask.

    Layering: vertical body gradient -> grain -> ambient occlusion at the base
    -> inner top light -> broad gloss -> specular -> crisp alpha.
    """
    size = mask.size
    m = soft_mask(mask, 1.1)
    base = grad_v(size, c_top, c_bot)

    if grain > 0:
        n = noise(size, 8)
        sh = n.point(lambda v: max(0, 128 - v)).convert("RGB")
        hi = n.point(lambda v: max(0, v - 128)).convert("RGB")
        base_rgb = base.convert("RGB")
        dark = ImageChops.multiply(base_rgb, sh.point(lambda v: 255 - min(255, int(v * 2.6))))
        base = Image.blend(base_rgb, dark, grain).convert("RGBA")
        lit = ImageChops.screen(base.convert("RGB"), hi.point(lambda v: int(v * 1.1)))
        base = Image.blend(base.convert("RGB"), lit, grain * 0.7).convert("RGBA")

    img = Image.new("RGBA", size, (0, 0, 0, 0))
    img.paste(base, (0, 0), m)

    # ambient occlusion: darker toward the bottom inside the silhouette
    if ao > 0:
        h = size[1]
        occ = Image.new("L", size, 0)
        d = ImageDraw.Draw(occ)
        for i in range(32):
            t = i / 31.0
            a = int(255 * (t ** 2.1) * ao)
            y0 = h - (h * 0.45) * (1 - t)
            d.rectangle([0, y0, size[0], h], fill=max(a, 0))
        occ = occ.filter(ImageFilter.GaussianBlur(max(3, h * 0.05)))
        a = ImageChops.multiply(occ, m)
        img.alpha_composite(tint_alpha(darken(c_bot, 0.45), a.point(lambda v: int(v * 0.75))))

    if bottom_shade > 0:
        bs = radial(size, center=(0.5, 1.05), radius=0.9)
        a = ImageChops.multiply(bs, m).point(lambda v: int(v * bottom_shade))
        img.alpha_composite(tint_alpha(darken(c_bot, 0.4), a))

    if edge > 0:
        inv = ImageChops.invert(m)
        r = max(1.2, min(size) * 0.03)
        ish = ImageChops.multiply(inv.filter(ImageFilter.GaussianBlur(r)), m)
        img.alpha_composite(tint_alpha(darken(c_bot, 0.62), ish.point(lambda v: int(v * edge))))

    # inner top light: a bright rim hugging the upper edge
    if top_light > 0:
        sh = int(max(2, min(size) * 0.035))
        moved = ImageChops.offset(m, 0, sh)
        ring = ImageChops.subtract(m, moved.filter(ImageFilter.GaussianBlur(sh * 0.45)))
        a = ImageChops.multiply(ring, m).point(lambda v: int(v * top_light))
        img.alpha_composite(tint_alpha(lighten(c_top, 0.7), a))

    if gloss > 0:
        g = radial(size, center=gloss_pos, radius=gloss_r)
        a = ImageChops.multiply(g, m).point(lambda v: int(v * gloss))
        img.alpha_composite(tint_alpha((255, 255, 255), a))

    if rim:
        rc, ra = rim[:3], rim[3]
        inv = ImageChops.invert(m)
        rr = max(1.0, min(size) * 0.01)
        rr_ring = ImageChops.subtract(m, ImageChops.multiply(m, inv.filter(ImageFilter.GaussianBlur(rr))))
        img.alpha_composite(tint_alpha(rc, rr_ring.point(lambda v: int(v * ra))))

    if spec:
        sx, sy, srx, sry, sa = spec
        w, h = size
        sm = Image.new("L", size, 0)
        ImageDraw.Draw(sm).ellipse([sx * w - srx * w, sy * h - sry * h,
                                    sx * w + srx * w, sy * h + sry * h], fill=255)
        sm = sm.filter(ImageFilter.GaussianBlur(max(2, min(size) * 0.045)))
        a = ImageChops.multiply(sm, m).point(lambda v: int(v * sa / 255))
        img.alpha_composite(tint_alpha((255, 255, 255), a))

    img.putalpha(Image.composite(img.getchannel("A"), Image.new("L", size, 0), mask))
    return img


def sticker(img, keyline=(255, 247, 233), kpx=None, sh=True, sh_off=None, sh_blur=None,
            sh_alpha=105, sh_grow=0):
    """Wrap art with a chunky cream keyline + warm shadow (toy sticker look)."""
    w, h = img.size
    if kpx is None:
        kpx = max(3, int(min(w, h) * 0.022))
    base = img
    out = Image.new("RGBA", (w + kpx * 2, h + kpx * 2), (0, 0, 0, 0))
    km = dilate(base.getchannel("A"), kpx)
    kl = Image.new("RGBA", out.size, tuple(keyline) + (0,))
    kl.putalpha(Image.new("L", out.size, 0))
    kl.paste(tint_alpha(keyline, km), (kpx, kpx))
    out.alpha_composite(kl)
    out.alpha_composite(base, (kpx, kpx))
    if sh:
        if sh_off is None:
            sh_off = (0, max(3, kpx))
        if sh_blur is None:
            sh_blur = max(4, kpx * 1.6)
        out, _ = drop_shadow(out, offset=sh_off, blur=sh_blur, alpha=sh_alpha, grow=sh_grow)
    return out


def fit(img, size, bleed=True):
    """Place art into a canvas of `size`, centered, scaled down if needed."""
    w, h = size
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    iw, ih = img.size
    if iw > w or ih > h:
        s = min(w / iw, h / ih)
        img = img.resize((max(1, int(iw * s)), max(1, int(ih * s))), Image.LANCZOS)
    canvas.alpha_composite(img, ((w - img.size[0]) // 2, (h - img.size[1]) // 2))
    return canvas


def fit_bbox(img, size, bbox):
    """Scale+place art exactly into bbox (x0,y0,x1,y1) of a `size` canvas."""
    x0, y0, x1, y1 = bbox
    bw, bh = max(1, x1 - x0), max(1, y1 - y0)
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    small = img
    s = min(bw / small.size[0], bh / small.size[1])
    nw, nh = max(1, int(small.size[0] * s)), max(1, int(small.size[1] * s))
    small = small.resize((nw, nh), Image.LANCZOS)
    canvas.alpha_composite(small, (x0 + (bw - nw) // 2, y0 + (bh - nh) // 2))
    return canvas


# ---------------------------------------------------------------- drawing shapes
def m_rounded(size, r, bbox=None, ss=3):
    w, h = size
    if bbox:
        x0, y0, x1, y1 = bbox
    else:
        x0, y0, x1, y1 = 0, 0, w, h
    big = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(big)
    d.rounded_rectangle([x0 * ss, y0 * ss, x1 * ss - 1, y1 * ss - 1], radius=r * ss, fill=255)
    return big.resize(size, Image.LANCZOS)


def m_poly(size, pts, smooth=0.0, ss=3):
    w, h = size
    big = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(big)
    d.polygon([(x * ss, y * ss) for x, y in pts], fill=255)
    m = big.resize(size, Image.LANCZOS)
    if smooth <= 0:
        return m.point(lambda v: 255 if v > 110 else 0)
    return m.point(lambda v: 255 if v > 150 - smooth * 100 else 0)


def m_ellipse(size, bbox, ss=3):
    w, h = size
    big = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(big)
    d.ellipse([bbox[0] * ss, bbox[1] * ss, bbox[2] * ss, bbox[3] * ss], fill=255)
    return big.resize(size, Image.LANCZOS)


def m_rrect_pts(pts, radius, ss=3):
    """Rounded polygon: draw polygon then round corners by blurring+threshold."""
    return None


def m_star(size, cx, cy, rout, rin, points=5, rot=-90, ss=3, round_r=0.0):
    pts = []
    for i in range(points * 2):
        a = math.radians(rot + i * 180.0 / points)
        r = rout if i % 2 == 0 else rin
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    m = m_poly(size, pts, ss=ss)
    if round_r > 0:
        m = m.filter(ImageFilter.GaussianBlur(round_r)).point(lambda v: 255 if v > 118 else 0)
    return m


def m_heart(size, bbox, ss=4):
    w, h = size
    big = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(big)
    x0, y0, x1, y1 = [v * ss for v in bbox]
    bw, bh = x1 - x0, y1 - y0
    # two lobes + triangle-ish bottom, rounded
    d.ellipse([x0, y0, x0 + bw * 0.56, y0 + bh * 0.56], fill=255)
    d.ellipse([x0 + bw * 0.44, y0, x1, y0 + bh * 0.56], fill=255)
    d.polygon([(x0 + bw * 0.02, y0 + bh * 0.42), (x1 - bw * 0.02, y0 + bh * 0.42),
               (x0 + bw * 0.5, y1)], fill=255)
    m = big.resize(size, Image.LANCZOS)
    return m.filter(ImageFilter.GaussianBlur(min(w, h) * 0.006)).point(lambda v: 255 if v > 120 else 0)


def add_gloss_dot(img, pos, r, strength=190):
    """Small round specular."""
    size = img.size
    g = radial(size, center=pos, radius=r)
    a = g.point(lambda v: int(v * strength / 255))
    img.alpha_composite(tint_alpha((255, 255, 255), ImageChops.multiply(a, img.getchannel("A"))))
    return img
