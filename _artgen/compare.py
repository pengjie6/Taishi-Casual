# -*- coding: utf-8 -*-
"""Before / after contact sheet for a list of relative image paths."""
import os, sys
from PIL import Image, ImageDraw
SRC = r"D:/unitystudy/project/泡泡弹射/Assets/Project Data/Game/Images"
NEW = r"D:/unitystudy/project/泡泡弹射/_art_new"


def sheet(paths, out, cell=190, cols=6, bg=(248, 240, 230)):
    rows = (len(paths) + cols - 1) // cols
    per_row_h = cell + 16
    S = Image.new("RGB", (cols * 2 * cell, rows * (cell + 16)), bg)
    d = ImageDraw.Draw(S)
    for i, p in enumerate(paths):
        o = os.path.join(SRC, p)
        n = os.path.join(NEW, p)
        y = (i // cols) * (cell + 16)
        x = (i % cols) * 2 * cell
        for j, src in enumerate([o, n]):
            if not os.path.exists(src):
                d.rectangle([x + j * cell, y, x + j * cell + cell - 4, y + cell], outline=(255, 0, 0))
                continue
            im = Image.open(src).convert("RGBA")
            im.thumbnail((cell - 10, cell - 10))
            tile = Image.new("RGBA", (cell, cell), (238, 230, 220, 255))
            tile.alpha_composite(im, ((cell - im.width) // 2, (cell - im.height) // 2))
            S.paste(tile.convert("RGB"), (x + j * cell, y))
            if j == 0:
                d.rectangle([x + cell - 3, y, x + cell, y + cell], fill=(120, 120, 120))
        d.rectangle([x, y + cell, x + cell * 2, y + cell + 15], fill=(255, 255, 255))
        d.text((x + 4, y + cell + 2), p[-46:], fill=(0, 0, 0))
    S.save(out)
    print(out, S.size)


if __name__ == "__main__":
    import glob
    paths = [l.strip() for l in open(sys.argv[1], encoding="utf-8") if l.strip()] if len(sys.argv) > 1 else []
    sheet(paths, sys.argv[2] if len(sys.argv) > 2 else "cmp.png")
