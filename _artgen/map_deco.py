# -*- coding: utf-8 -*-
"""替换关卡地图两侧的装饰。

旧装饰是骷髅/蜡烛/药瓶线稿；新装饰是「黏土糖果画框」——
把 Pollinations 生成的糖果小景装进奶油色黏土相框，挂在墙上。
路径与尺寸完全保持不变。
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "Assets", "Project Data", "Game", "Images", "Map")
BASE = os.path.join(ROOT, "_artgen", "map_src")
POLL = os.path.join(ROOT, "_artgen", "poll")

CREAM = (247, 231, 199)
CREAM_MID = (228, 205, 166)
CREAM_DARK = (188, 158, 120)


# ------------------------------------------------------------ 旧装饰擦除
def split_masks(img):
    a = np.array(img.convert("RGB")).astype(np.float32)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    cream = (r - b > 22) & (r > 120) & (g > 95)

    h, w = cream.shape
    path = np.zeros_like(cream)
    x0 = x1 = None
    for y in range(h):
        xs = np.nonzero(cream[y])[0]
        if len(xs) == 0:
            continue
        runs = []
        s = p = xs[0]
        for x in xs[1:]:
            if x != p + 1:
                runs.append((s, p))
                s = x
            p = x
        runs.append((s, p))
        if x0 is None:
            best = max(runs, key=lambda t: t[1] - t[0])
        else:
            best = None
            for t in runs:
                if t[1] >= x0 - 35 and t[0] <= x1 + 35:
                    if best is None or (t[1] - t[0]) > (best[1] - best[0]):
                        best = t
            if best is None:
                best = max(runs, key=lambda t: t[1] - t[0])
        x0, x1 = best
        path[y, x0:x1 + 1] = True
    return cream, path, cream & ~path


def dilate(mask, r):
    m = Image.fromarray((mask * 255).astype(np.uint8), "L")
    m = m.filter(ImageFilter.MaxFilter(r * 2 + 1))
    return np.array(m) > 127


def erase(img, mask, blur=8):
    a = np.array(img.convert("RGB")).astype(np.float32)
    h, w, _ = a.shape
    filled = a.copy()
    for y in range(h):
        keep = ~mask[y]
        med = np.median(a[y][keep], axis=0) if keep.sum() > 40 else np.median(a[y], axis=0)
        filled[y][mask[y]] = med
    b = np.array(Image.fromarray(filled.astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))).astype(np.float32)
    filled[mask] = b[mask]
    rng = np.random.default_rng(7)
    noise = rng.normal(0, 1.6, (h, w, 1))
    filled = filled + noise * mask[:, :, None]
    return Image.fromarray(np.clip(filled, 0, 255).astype(np.uint8))


# ------------------------------------------------------------ 画框
def make_picture(path, size, crop=(0, 0, 700, 700), grade=(0.90, 0.84, 0.90), tilt=0.0):
    im = Image.open(path).convert("RGB").crop(crop).resize((size, size), Image.LANCZOS)
    a = np.array(im).astype(np.float32)
    a *= np.array(grade, dtype=np.float32)

    # 内暗角，让它像画在墙上的小画而不是照片
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    cx = cy = (size - 1) / 2
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (size * 0.72)
    vig = np.clip(1.0 - 0.30 * np.clip(d, 0, 1) ** 2, 0, 1)[:, :, None]
    a *= vig
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

    radius = int(size * 0.055)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], radius, fill=255)
    inner = im.convert("RGBA")
    inner.putalpha(mask)

    border = int(size * 0.055)
    outer = size + border * 2
    tile = Image.new("RGBA", (outer, outer), (0, 0, 0, 0))
    dr = ImageDraw.Draw(tile)
    dr.rounded_rectangle([0, 0, outer - 1, outer - 1], radius + border, fill=CREAM + (255,))
    dr.rounded_rectangle([0, outer - border, outer - 1, outer - 1], radius + border,
                         fill=CREAM_MID + (255,))
    dr.rounded_rectangle([border - 1, border - 1, outer - border, outer - border],
                         radius + 1, outline=CREAM_DARK + (110,), width=max(1, border // 6))
    tile.alpha_composite(inner, (border, border))

    r = max(3, border // 3)
    for cx_, cy_ in ((border * 0.62, border * 0.62), (outer - border * 0.62, border * 0.62),
                     (border * 0.62, outer - border * 0.62), (outer - border * 0.62, outer - border * 0.62)):
        dr.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], fill=CREAM_DARK + (190,))

    if tilt:
        tile = tile.rotate(tilt, resample=Image.BICUBIC, expand=True)
    return tile


def hang(bg, tile, cx, cy):
    x = int(cx - tile.width / 2)
    y = int(cy - tile.height / 2)

    sh = Image.new("RGBA", (tile.width + 44, tile.height + 44), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        [32, 36, 32 + tile.width, 36 + tile.height],
        int(tile.width * 0.09), fill=(26, 12, 22, 135))
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    bg.alpha_composite(sh, (x - 22, y - 20))

    bg.alpha_composite(tile, (x, y))


def deco_rects(deco, path, margin=26):
    """把旧装饰按左右两侧聚成矩形块，整块擦掉最干净。"""
    h, w = deco.shape
    pas = dilate(path, 2)
    rects = []
    for x_from, x_to in ((0, 470), (554, w)):
        rows = np.nonzero(deco[:, x_from:x_to].sum(1) > 1)[0]
        if len(rows) == 0:
            continue
        groups = []
        s = pv = rows[0]
        for y in rows[1:]:
            if y - pv > 30:
                groups.append((s, pv))
                s = y
            pv = y
        groups.append((s, pv))
        for y0, y1 in groups:
            if y1 - y0 < 12:
                continue
            band = deco[y0:y1 + 1, x_from:x_to]
            xs = np.nonzero(band.sum(0) > 0)[0]
            if len(xs) == 0:
                continue
            rects.append((x_from + xs.min() - margin, y0 - margin,
                          x_from + xs.max() + margin, y1 + margin))
    m = np.zeros((h, w), bool)
    for x0, y0, x1, y1 in rects:
        m[max(0, y0):y1, max(0, x0):x1] = True
    return m & ~pas, rects


def rebuild(name):
    """重建干净墙纸：按行取背景中值 + 同强度颗粒，再把原路径原样贴回。"""
    img = Image.open(os.path.join(BASE, name + ".png")).convert("RGB")
    a = np.array(img).astype(np.float32)
    h, w, _ = a.shape

    cream, path, deco = split_masks(img)
    ignore = dilate(path, 3) | dilate(deco, 6)
    keep = ~ignore

    med = np.zeros((h, 3), np.float32)
    for y in range(h):
        ks = keep[y]
        med[y] = np.median(a[y][ks], axis=0) if ks.sum() > 30 else np.median(a[y], axis=0)

    bg = np.repeat(med[:, None, :], w, axis=1)

    # 颗粒
    resid = (a - bg)[keep]
    std = resid.std(axis=0) if len(resid) else np.array([2, 2, 2], np.float32)
    rng = np.random.default_rng(11)
    bg = bg + rng.normal(0, 1, (h, w, 3)).astype(np.float32) * std[None, None, :] * 1.1

    # 路径贴回（带羽化）
    pm = Image.fromarray((dilate(path, 2) * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(1.6))
    pa = (np.array(pm).astype(np.float32) / 255.0)[:, :, None]
    out = a * pa + bg * (1 - pa)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def decorate(name, tiles, layout):
    clean = rebuild(name)

    canvas = clean.convert("RGBA")
    for i, (cx, cy) in enumerate(layout):
        hang(canvas, tiles[i % len(tiles)], cx, cy)

    canvas.convert("RGB").save(os.path.join(SRC, name + ".png"))


if __name__ == "__main__":
    pics = [
        make_picture(os.path.join(POLL, "decoL.img"), 225, tilt=-3),
        make_picture(os.path.join(POLL, "decoL.img"), 210, crop=(30, 400, 700, 700), tilt=2),
        make_picture(os.path.join(POLL, "decoR.img"), 215, crop=(60, 120, 700, 700), tilt=-2),
    ]
    for i, p in enumerate(pics):
        p.save(os.path.join(POLL, f"tile{i}.png"))
        print("tile", i, p.size)

    decorate("map_c1", pics, [(215, 716), (800, 1022), (190, 1420)])
    decorate("map_c2", pics[1:] + pics[:1], [(800, 435), (195, 840), (790, 1645)])
    print("done")
