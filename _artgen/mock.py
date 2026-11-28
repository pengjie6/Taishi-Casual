# -*- coding: utf-8 -*-
"""Mock preview board (composited illustration, not an engine screenshot)."""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont
import engine as E

ROOT = r"D:/unitystudy/project/泡泡弹射"
NEW = os.path.join(ROOT, "_art_new")


def load(rel, size=None):
    im = Image.open(os.path.join(NEW, rel)).convert("RGBA")
    if size:
        im.thumbnail(size, Image.LANCZOS)
    return im


def font(sz, bold=True):
    for p in ["C:/Windows/Fonts/msyhbd.ttc", "C:/Windows/Fonts/msyh.ttc"]:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, sz, index=0)
            except Exception:
                continue
    return ImageFont.load_default()


def title_text(size, text, fs):
    W, H = size
    f = font(fs)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # underlay glow
    d.text((W // 2, H // 2), text, font=f, fill=(255, 109, 89, 130), anchor="mm",
           stroke_width=int(fs * 0.10), stroke_fill=(255, 109, 89, 130))
    img = img.filter(ImageFilter.GaussianBlur(fs * 0.06))
    d = ImageDraw.Draw(img)
    d.text((W // 2, H // 2), text, font=f, fill=(255, 224, 131, 255), anchor="mm",
           stroke_width=int(fs * 0.085), stroke_fill=(156, 59, 74, 255))
    d.text((W // 2, H // 2 - fs * 0.02), text, font=f, fill=(255, 240, 170, 255), anchor="mm",
           stroke_width=int(fs * 0.045), stroke_fill=(186, 74, 86, 255))
    return img


def build():
    import build as B
    W, H = 760, 1340
    canvas = Image.new("RGB", (W, H), (34, 22, 38))
    wall = Image.open(os.path.join(NEW, "wall_1.png")).convert("RGB").resize((W, H), Image.LANCZOS)
    canvas.paste(wall, (0, 0))
    d = ImageDraw.Draw(canvas)
    # tinted candy bubbles (like the in-game bubble shader)
    for pos, sz, col in [((30, 150), 130, (250, 140, 118)), ((590, 210), 100, (140, 219, 205)),
                         ((600, 880), 120, (250, 200, 102)), ((24, 950), 90, (198, 158, 242)),
                         ((640, 470), 70, (252, 160, 204))]:
        orb = Image.open(os.path.join(NEW, "bubble_4.png")).convert("RGBA")
        orb = orb.resize((sz, sz), Image.LANCZOS)
        tint = Image.new("RGBA", orb.size, col + (255,))
        orb = Image.composite(ImageChops.multiply(orb.convert("RGB"), tint.convert("RGB")).convert("RGBA"), orb, orb.getchannel("A"))
        canvas.paste(orb, pos, orb)

    # top bar
    bar = B.panel9((250, 76), 38, (74, 50, 88), (52, 34, 64), kpx=3)
    canvas.paste(bar, (24, 40), bar)
    coin = Image.open(os.path.join(NEW, "Base/Currency/coin.png")).convert("RGBA")
    coin.thumbnail((64, 64))
    canvas.paste(coin, (34, 46), coin)
    d = ImageDraw.Draw(canvas)
    d.text((112, 78), "1280", font=font(30), fill=(255, 244, 224), anchor="lm")
    d.text((318, 78), "第 12 关", font=font(26), fill=(255, 232, 208), anchor="lm")
    gear = Image.open(os.path.join(NEW, "Base/Settings/ui_icon_settings.png")).convert("RGBA")
    gear.thumbnail((56, 56))
    canvas.paste(gear, (W - 80, 48), gear)

    # logo
    t = title_text((W, 230), "乐捏趣玩闯关", 92)
    t = t.filter(ImageFilter.GaussianBlur(0.4))
    canvas.paste(t, (0, 300), t)

    # level chip card
    chip = B.panel9((340, 120), 54, (255, 246, 232), (240, 214, 186), kpx=5)
    canvas.paste(chip, (W // 2 - 170, 560), chip)
    d = ImageDraw.Draw(canvas)
    d.text((W // 2, 620), "第 12 关 · 黏土小径", font=font(30), fill=(96, 62, 84), anchor="mm")

    # main button
    btn = B.button9((360, 150), 62, (46, 182, 148), lip=0.34, kpx=7)
    canvas.paste(btn, (W // 2 - 180, 760), btn)
    d = ImageDraw.Draw(canvas)
    d.text((W // 2, 836), "开始闯关", font=font(48), fill=(255, 252, 244), anchor="mm",
           stroke_width=4, stroke_fill=(28, 122, 98))

    # power-up row
    hx = 96
    for rel in ["Powerups/magnet_power.png", "Powerups/bomb_power.png", "Powerups/looking_glass_power.png",
                "Powerups/arrows_power.png"]:
        im = Image.open(os.path.join(NEW, rel)).convert("RGBA")
        im.thumbnail((96, 96))
        canvas.paste(im, (hx, 1060), im)
        hx += 150
    d.text((W - 44, 1104), "黏土小铺", font=font(28), fill=(255, 232, 206), anchor="rm")

    # recipe icons strip
    hx = 78
    for i, n in enumerate(["Bat/Bat_3", "Bones/Bones_2", "Clover_leaf/Clover_leaf_1",
                           "Crystal_blue/Crystal_blue_2", "Shroom_red/Shroom_red_1"]):
        im = Image.open(os.path.join(NEW, f"Ingredients/{n}.png")).convert("RGBA")
        im.thumbnail((88, 88))
        canvas.paste(im, (hx, 1188), im)
        hx += 108

    d.text((W // 2, H - 26), "拼贴示意图 · 非引擎截图", font=font(22), fill=(206, 176, 178), anchor="mm")
    canvas.save(os.path.join(ROOT, "_artgen", "mock_main.png"))
    print("ok", canvas.size)


def board():
    """Asset style board."""
    groups = [
        ("界面 / 按钮", ["UI/panel_dark.png", "UI/btn_green.png", "UI/btn_orange.png", "UI/btn_purple.png",
                     "UI/btn_close.png", "UI/panel_blue.png", "Base/Currency/coin.png", "UI/heart.png"]),
        ("泡泡 / 冰泡 / 方块", ["bubble_2.png", "bubble_4.png", "ice_bubble_3.png", "Crate/crate_01.png",
                          "Cage/cage_default.png", "Items/spike.png", "Items/bomb.png", "Items/bounce_platform.png"]),
        ("配方图标", ["Ingredients/Bat/Bat_1.png", "Ingredients/Bones/Bones_1.png", "Ingredients/Clover_leaf/Clover_leaf_1.png",
                  "Ingredients/Crystal_blue/Crystal_blue_1.png", "Ingredients/Crystal_yellow/Crystal_yellow_1.png",
                  "Ingredients/Eyeball/Eyeball_1.png", "Ingredients/Feather/Feather_1.png", "Ingredients/Flower_petal/Flower_petal_1.png",
                  "Ingredients/Shroom_purple/Shroom_purple_1.png", "Ingredients/Shroom_red/Shroom_red_1.png"]),
        ("道具 / 商店", ["Powerups/arrows_power.png", "Powerups/bomb_power.png", "Powerups/looking_glass_power.png",
                     "Powerups/magnet_power.png", "Store/ic_coins_pack_3.png", "Store/ic_infinity.png",
                     "Results/Result_1.png", "UI/ic_store.png"]),
    ]
    cell = 150
    pad = 24
    W = pad * 2 + cell * 8 + 140
    H = pad * 2 + len(groups) * (cell + 58) + 60
    board = Image.new("RGB", (W, H), (255, 247, 233))
    d = ImageDraw.Draw(board)
    d.text((pad, 18), "乐捏趣玩闯关 · 黏土玩具风 UI 套件", font=font(38), fill=(74, 56, 84))
    y = 78
    for name, items in groups:
        d.text((pad, y), name, font=font(24), fill=(150, 100, 90))
        x = pad + 150
        for it in items:
            try:
                im = load(it, (cell - 16, cell - 16))
            except Exception:
                continue
            tile = Image.new("RGBA", (cell, cell), (250, 236, 218, 255))
            tile.alpha_composite(im, ((cell - im.width) // 2, (cell - im.height) // 2))
            board.paste(tile.convert("RGB"), (x, y - 6))
            x += cell + 6
        y += cell + 52
    board.save(os.path.join(ROOT, "_artgen", "board.png"))
    print("board", board.size)


if __name__ == "__main__":
    build()
    board()
