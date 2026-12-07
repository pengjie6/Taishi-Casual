# -*- coding: utf-8 -*-
"""
重绘 ic_store.png（主界面右上角商店按钮）
目标：一眼能看出是"商店" —— 淡金圆底 + 深蓝灰描边的店铺图形（遮阳棚 + 店面 + 门）
风格：天蓝 / 奶白 / 淡金，软糖圆角
"""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

S = 4                      # 超采样倍数
W = 512 * S
CX = CY = W // 2
R = int(240 * S)           # 圆半径（原图外径 240/256）

GOLD_TOP = (252, 233, 186)
GOLD_BOT = (232, 188, 118)
GOLD_DEEP = (222, 168, 92)
INK = (44, 93, 120)        # 深蓝灰描边 #2C5D78
INK_SOFT = (58, 112, 141)
CREAM = (255, 253, 246)
WHITE = (255, 255, 255)


def vgrad(size, top, bot):
    """竖向线性渐变"""
    w, h = size
    t = np.linspace(0, 1, h, dtype=np.float32).reshape(h, 1, 1)
    top = np.array(top, dtype=np.float32).reshape(1, 1, 3)
    bot = np.array(bot, dtype=np.float32).reshape(1, 1, 3)
    arr = top + (bot - top) * t
    arr = np.repeat(arr, w, axis=1)
    return Image.fromarray(np.uint8(np.clip(arr, 0, 255)), 'RGB')


def s(v):
    """逻辑坐标 -> 超采样坐标"""
    return int(round(v * S))


# ---- 1. 圆形淡金底 ----
base = vgrad((W, W), GOLD_TOP, GOLD_BOT).convert('RGBA')
mask = Image.new('L', (W, W), 0)
ImageDraw.Draw(mask).ellipse([CX - R, CY - R, CX + R, CY + R], fill=255)
canvas = Image.new('RGBA', (W, W), (0, 0, 0, 0))
canvas.paste(base, (0, 0), mask)

d = ImageDraw.Draw(canvas)

# 底部轻微内阴影，增加"软糖"厚度感
shadow = Image.new('RGBA', (W, W), (0, 0, 0, 0))
ds = ImageDraw.Draw(shadow)
ds.ellipse([CX - R, CY - R + s(26), CX + R, CY + R + s(26)], fill=(190, 140, 74, 70))
shadow = shadow.filter(ImageFilter.GaussianBlur(s(12)))
shadow.putalpha(Image.composite(shadow.split()[3], Image.new('L', (W, W), 0), mask))
canvas = Image.alpha_composite(canvas, Image.composite(shadow, Image.new('RGBA', (W, W), (0, 0, 0, 0)), mask))
d = ImageDraw.Draw(canvas)

# ---- 2. 店铺图形 ----
# 逻辑坐标（以 512 为基准）
LX0, LX1 = 128, 384          # 店面左右
TOP_Y = 150                  # 遮阳棚顶
AWN_BOT = 236                # 遮阳棚底（扇贝起点）
BODY_BOT = 396               # 店面底
STROKE = 15                  # 描边粗细（逻辑像素）


def rr(box, radius, fill=None, outline=None, width=0):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


# --- 2.1 店面主体（奶白 + 深蓝灰描边）---
rr([s(LX0), s(TOP_Y + 40), s(LX1), s(BODY_BOT)],
   radius=s(26), fill=CREAM + (255,), outline=INK + (255,), width=s(STROKE))

# 店内地面阴影（很淡）
d.rectangle([s(LX0 + STROKE), s(BODY_BOT - 30), s(LX1 - STROKE), s(BODY_BOT - STROKE)], fill=(228, 214, 194, 255))

# --- 2.2 门（深蓝灰，带把手）---
DOOR_L, DOOR_R = 216, 296
DOOR_T = 292
rr([s(DOOR_L), s(DOOR_T), s(DOOR_R), s(BODY_BOT)],
   radius=s(10), fill=INK + (255,))
rr([s(DOOR_L), s(DOOR_T), s(DOOR_R), s(DOOR_T + 22)],
   radius=s(10), fill=INK_SOFT + (255,))
# 门把手
d.ellipse([s(DOOR_R - 22), s(DOOR_T + 68), s(DOOR_R - 10), s(DOOR_T + 80)], fill=CREAM + (255,))

# --- 2.3 左右橱窗 ---
for (wl, wr) in ((152, 206), (306, 360)):
    rr([s(wl), s(300), s(wr), s(372)], radius=s(9), fill=(186, 224, 240, 255),
       outline=INK + (255,), width=s(11))
    # 窗内云朵反光
    d.ellipse([s(wl + 10), s(312), s(wr - 34), s(336)], fill=(255, 255, 255, 210))

# --- 2.4 遮阳棚（深蓝灰棚布 + 三条对称白布幅 + 扇贝边）---
AW_L, AW_R = LX0 - 14, LX1 + 14
FESTOON = 5
span = AW_R - AW_L
sc_w = span / FESTOON

awning = Image.new('RGBA', (W, W), (0, 0, 0, 0))
da = ImageDraw.Draw(awning)
# 棚布主体（圆角条）
da.rounded_rectangle([s(AW_L), s(TOP_Y), s(AW_R), s(AWN_BOT)],
                     radius=s(18), fill=INK + (255,))
# 底部 6 个深蓝灰扇贝
for k in range(FESTOON):
    x0 = AW_L + sc_w * k
    da.pieslice([s(x0), s(AWN_BOT - sc_w / 2), s(x0 + sc_w), s(AWN_BOT + sc_w / 2)],
                start=0, end=180, fill=INK + (255,))
# 三条白色布幅（只覆盖棚布主体，扇贝保持深色，轮廓更干净）
STRIPE_W = 34
stripe = Image.new('RGBA', (W, W), (0, 0, 0, 0))
dstrip = ImageDraw.Draw(stripe)
for i in range(3):
    mid = AW_L + span * (i + 1) / 4.0
    dstrip.rectangle([s(mid - STRIPE_W / 2), s(TOP_Y), s(mid + STRIPE_W / 2), s(AWN_BOT)],
                     fill=CREAM + (255,))
body_mask = Image.new('L', (W, W), 0)
ImageDraw.Draw(body_mask).rounded_rectangle([s(AW_L), s(TOP_Y), s(AW_R), s(AWN_BOT)],
                                            radius=s(18), fill=255)
stripe.putalpha(Image.composite(stripe.split()[3], Image.new('L', (W, W), 0), body_mask))
awning = Image.alpha_composite(awning, stripe)

canvas = Image.alpha_composite(canvas, awning)

# --- 2.5 遮阳棚顶部高光条 ---
hl = Image.new('RGBA', (W, W), (0, 0, 0, 0))
dh = ImageDraw.Draw(hl)
dh.rounded_rectangle([s(AW_L + 6), s(TOP_Y + 5), s(AW_R - 6), s(TOP_Y + 20)],
                     radius=s(7), fill=(255, 255, 255, 46))
hl.putalpha(Image.composite(hl.split()[3], Image.new('L', (W, W), 0), body_mask))
canvas = Image.alpha_composite(canvas, hl)

# ---- 3. 外圈白描边 + 整体高光 ----
d = ImageDraw.Draw(canvas)
d.ellipse([CX - R, CY - R, CX + R, CY + R], outline=(255, 255, 255, 235), width=s(10))
# 顶部柔光
glow = Image.new('RGBA', (W, W), (0, 0, 0, 0))
dg = ImageDraw.Draw(glow)
dg.ellipse([CX - R * 0.92, CY - R * 1.02, CX + R * 0.92, CY + R * 0.1], fill=(255, 255, 255, 46))
glow = glow.filter(ImageFilter.GaussianBlur(s(26)))
glow.putalpha(Image.composite(glow.split()[3], Image.new('L', (W, W), 0), mask))
canvas = Image.alpha_composite(canvas, glow)

# ---- 4. 缩回 512 ----
out = canvas.resize((512, 512), Image.LANCZOS)
out.save(r'D:\unitystudy\project\泡泡弹射\Assets\Project Data\Game\Images\UI\ic_store.png')
out.save(r'D:\unitystudy\project\泡泡弹射\_cloud_tmp\gen\preview_ic_store.png')
print('done', out.size)
