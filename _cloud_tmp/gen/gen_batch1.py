# -*- coding: utf-8 -*-
"""
第一批: 核心UI + 棋子 + 图标
按原图尺寸生成, 输出到 _cloud_tmp/gen/out/  (保持相对路径)
"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, os.path.dirname(__file__))
from cloud_style import *

ROOT = "D:/unitystudy/project/泡泡弹射"
IMG  = os.path.join(ROOT, "Assets/Project Data/Game/Images")
OUT  = os.path.join(ROOT, "_cloud_tmp/gen/out")

def size_of(rel):
    """读取原图尺寸"""
    p = os.path.join(IMG, rel)
    im = Image.open(p)
    return im.size

def save(img, rel):
    """保存生成的图片到 out 对应路径"""
    dst = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    img.convert('RGBA').save(dst)
    print("  OK", rel, img.size)

# ============ 1. UI 按钮 ============
def gen_buttons():
    print("\n[按钮]")
    specs = {
        'UI/btn_green.png':  (C.SKY,       C.SKY_DEEP),
        'UI/btn_orange.png': (C.GOLD,      C.GOLD_DEEP),
        'UI/btn_purple.png': (C.LAVENDER,  (150,140,205)),
        'UI/btn_close.png':  ((255,205,210),(238,130,145)),
    }
    for rel,(c1,c2) in specs.items():
        w,h = size_of(rel)
        if 'close' in rel:
            # 关闭按钮: 圆形 + X
            img = Image.new('RGBA',(w,h),(0,0,0,0))
            m = ellipse_mask((w,h), int(min(w,h)*0.05))
            g = radial((w,h), c1, c2, (w*0.4,h*0.35))
            img.paste(g,(0,0),m)
            add_stroke(img,m,(255,255,255,240),max(2,w//32))
            d=ImageDraw.Draw(img)
            lw=max(3,w//12)
            d.line([w*0.32,h*0.32,w*0.68,h*0.68],fill=(255,255,255,245),width=lw)
            d.line([w*0.68,h*0.32,w*0.32,h*0.68],fill=(255,255,255,245),width=lw)
            # 圆头
            for x,y in [(w*0.32,h*0.32),(w*0.68,h*0.68),(w*0.68,h*0.32),(w*0.32,h*0.68)]:
                d.ellipse([x-lw/2,y-lw/2,x+lw/2,y+lw/2],fill=(255,255,255,245))
        else:
            img = gummy_button((w,h), c1, c2)
        save(img, rel)

# ============ 2. UI 面板 ============
def gen_panels():
    print("\n[面板]")
    specs = {
        'UI/panel.png':           (C.CREAM,       (255,255,255,240)),
        'UI/panel_blue.png':      (C.SKY_PALE,    (255,255,255,240)),
        'UI/panel_dark.png':      (C.SKY_DEEP,    (255,255,255,230)),
        'UI/panel_red.png':       ((255,205,210), (255,255,255,240)),
        'UI/panel_gradient.png':  (C.SKY_LIGHT,   (255,255,255,220)),
        'UI/panel_outlined_dark.png': (C.SKY_DEEP,(255,255,255,230)),
        'UI/panel_alpha_grad.png':(C.CREAM,       (255,255,255,200)),
        'Base/Store/item_background.png': (C.CREAM_WARM,(255,255,255,230)),
        'Base/Store/gradient.png':(C.SKY_PALE,    (255,255,255,180)),
    }
    for rel,(fill,border) in specs.items():
        w,h = size_of(rel)
        img = soft_panel((w,h), fill=fill+(245,), border=border, radius=min(w,h)//5)
        save(img, rel)

# ============ 3. UI 图标 ============
def gen_ui_icons():
    print("\n[UI图标]")
    # 爱心
    for rel in ['UI/heart.png','UI/heart_broken.png','UI/heart_small.png']:
        w,h=size_of(rel)
        save(heart_icon((w,h), broken='broken' in rel), rel)
    # 星币
    for rel in ['Base/Currency/coin.png','UI/ic_star_small.png']:
        w,h=size_of(rel)
        save(cloud_coin((w,h)), rel)
    # 勾
    rel='UI/checkmark.png'; w,h=size_of(rel)
    img=Image.new('RGBA',(w,h),(0,0,0,0))
    d=ImageDraw.Draw(img)
    lw=max(2,w//6)
    d.line([w*0.2,h*0.5,w*0.45,h*0.75,w*0.82,h*0.25],fill=(126,200,227,255),width=lw,joint='curve')
    for x,y in [(w*0.2,h*0.5),(w*0.45,h*0.75),(w*0.82,h*0.25)]:
        d.ellipse([x-lw/2,y-lw/2,x+lw/2,y+lw/2],fill=(126,200,227,255))
    save(img,rel)
    # 加号
    rel='UI/ic_plus.png'; w,h=size_of(rel)
    img=Image.new('RGBA',(w,h),(0,0,0,0))
    m=ellipse_mask((w,h),int(min(w,h)*0.05))
    g=radial((w,h),C.SKY_LIGHT,C.SKY_DEEP,(w*0.4,h*0.35))
    img.paste(g,(0,0),m)
    add_stroke(img,m,(255,255,255,240),max(1,w//24))
    d=ImageDraw.Draw(img); lw=max(2,w//7)
    d.line([w*0.5,h*0.28,w*0.5,h*0.72],fill=(255,255,255,245),width=lw)
    d.line([w*0.28,h*0.5,w*0.72,h*0.5],fill=(255,255,255,245),width=lw)
    save(img,rel)
    # 视频图标(播放键 云朵圆)
    rel='UI/ic_video.png'; w,h=size_of(rel)
    img=Image.new('RGBA',(w,h),(0,0,0,0))
    m=ellipse_mask((w,h),int(min(w,h)*0.04))
    g=radial((w,h),C.SKY_LIGHT,C.SKY_DEEP,(w*0.35,h*0.3))
    img.paste(g,(0,0),m)
    add_stroke(img,m,(255,255,255,240),max(2,w//32))
    d=ImageDraw.Draw(img)
    d.polygon([(w*0.42,h*0.35),(w*0.42,h*0.65),(w*0.68,h*0.5)],fill=(255,253,244,255))
    save(img,rel)
    # 商店图标
    rel='UI/ic_store.png'; w,h=size_of(rel)
    img=soft_panel((w,h),fill=(*C.SKY_LIGHT,245),border=(255,255,255,240))
    d=ImageDraw.Draw(img)
    # 小云
    m=cloud_mask((w,h))
    save(cloud_coin((w,h)),rel)
    # 指示三角
    rel='UI/ic_indicator.png'; w,h=size_of(rel)
    img=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(img)
    d.polygon([(w*0.5,h*0.75),(w*0.15,h*0.3),(w*0.85,h*0.3)],fill=(*C.SKY,255))
    save(img,rel)
    # 手型
    rel='UI/hand.png'; w,h=size_of(rel)
    img=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(img)
    d.ellipse([w*0.15,h*0.15,w*0.85,h*0.85],fill=(*C.CREAM,235),outline=(*C.SKY_DEEP,255),width=max(1,w//16))
    d.ellipse([w*0.35,h*0.3,w*0.65,h*0.6],fill=(*C.SKY,255))
    save(img,rel)

# ============ 4. 设置图标 ============
def gen_settings_icons():
    print("\n[设置图标]")
    base='Base/Settings/'
    for rel in ['ui_icon_settings.png','exit.png','ui_icon_revert.png',
                'ui_icon_sound_on.png','ui_icon_sound_off.png',
                'ui_icon_vibro_on.png','ui_icon_vibro_off.png']:
        p=rel
        w,h=size_of(base+p)
        img=Image.new('RGBA',(w,h),(0,0,0,0))
        m=ellipse_mask((w,h),int(min(w,h)*0.08))
        g=radial((w,h),C.SKY_LIGHT,C.SKY_DEEP,(w*0.35,h*0.3))
        img.paste(g,(0,0),m)
        add_stroke(img,m,(255,255,255,235),max(1,min(w,h)//24))
        d=ImageDraw.Draw(img)
        col=(255,253,244,255); lw=max(2,min(w,h)//12)
        if 'settings' in p:
            # 齿轮简化
            import math
            cx,cy=w/2,h/2; ro=min(w,h)*0.3; ri=ro*0.6
            pts=[]
            for i in range(16):
                a=math.pi*2*i/16; r=ro if i%2==0 else ri
                pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
            d.polygon(pts,fill=col)
            d.ellipse([cx-ri*0.5,cy-ri*0.5,cx+ri*0.5,cy+ri*0.5],fill=(*C.SKY_DEEP,255))
        elif 'exit' in p:
            d.line([w*0.55,h*0.25,w*0.35,h*0.5,w*0.55,h*0.75],fill=col,width=lw,joint='curve')
            d.line([w*0.35,h*0.5,w*0.75,h*0.5],fill=col,width=lw)
        elif 'revert' in p:
            import math
            cx,cy=w/2,h/2; r=min(w,h)*0.28
            d.arc([cx-r,cy-r,cx+r,cy+r],-60,240,fill=col,width=lw)
            d.polygon([(cx-r,h*0.3),(cx-r+min(w,h)*0.18,h*0.28),(cx-r,h*0.5)],fill=col)
        elif 'sound' in p:
            d.polygon([(w*0.28,h*0.42),(w*0.28,h*0.58),(w*0.45,h*0.58),(w*0.6,h*0.75),(w*0.6,h*0.25),(w*0.45,h*0.42)],fill=col)
            if 'off' in p:
                d.line([w*0.68,h*0.35,w*0.85,h*0.65],fill=col,width=lw)
                d.line([w*0.85,h*0.35,w*0.68,h*0.65],fill=col,width=lw)
            else:
                d.arc([w*0.55,h*0.32,w*0.85,h*0.68],-50,50,fill=col,width=lw//2)
        elif 'vibro' in p:
            d.rounded_rectangle([w*0.42,h*0.28,w*0.58,h*0.72],radius=w*0.06,outline=col,width=lw//2)
            if 'off' in p:
                d.line([w*0.25,h*0.25,w*0.75,h*0.75],fill=col,width=lw)
            else:
                d.line([w*0.22,h*0.4,w*0.3,h*0.4],fill=col,width=lw//2)
                d.line([w*0.7,h*0.4,w*0.78,h*0.4],fill=col,width=lw//2)
        save(img, base+p)

# ============ 5. 几何棋子(Ingredients) ============
def gen_ingredients():
    print("\n[棋子]")
    # 各食材对应形状与云朵配色
    cfg = {
        'Bat':          (3, (255,205,210), (238,140,155), C.BLUSH),       # 三角-粉
        'Bones':        (6, (252,230,170), (222,172,84),  C.GOLD_DEEP),   # 六边形-金
        'Clover_leaf':  (0, (168,220,200), (110,180,158), C.MINT),        # 花朵-薄荷
        'Crystal_blue': (4, (176,222,238), (74,158,196),  C.SKY_DEEP),    # 菱形-天蓝
        'Crystal_yellow':(4,(252,230,170), (222,172,84),  C.GOLD_DEEP),   # 菱形-金
        'Eyeball':      (5, (255,253,244), (176,222,238), C.SKY_DEEP),    # 五边形-奶白
        'Feather':      (5, (168,220,200), (110,180,158), C.MINT),        # 五边形-薄荷
        'Flower_petal': (0, (196,190,232), (150,140,205), C.LAVENDER),    # 花朵-淡紫
        'Shroom_purple':(5, (196,190,232), (150,140,205), C.LAVENDER),    # 五边形-淡紫
        'Shroom_red':   (5, (255,205,210), (238,140,155), C.BLUSH),       # 五边形-粉
    }
    for name,(sides,c1,c2,dot) in cfg.items():
        for i in (1,2,3):
            rel='Ingredients/%s/%s_%d.png'%(name,name,i)
            w,h=size_of(rel)
            img=polygon_bubble((w,h),sides,c1,c2,dot_color=dot)
            save(img,rel)

# ============ 6. 泡泡 ============
def gen_bubbles():
    print("\n[泡泡]")
    # bubble.png 白圆遮罩 -> 有表情小云
    rel='bubble.png'; w,h=size_of(rel)
    save(draw_cloud((w,h),C.CREAM,C.SKY_LIGHT,face='happy'),rel)
    rel='bubble_2.png'; w,h=size_of(rel)
    save(polygon_bubble((w,h),0,C.CREAM,C.SKY_LIGHT),rel)
    rel='bubble_4.png'; w,h=size_of(rel)
    save(draw_cloud((w,h),C.CREAM,C.SKY_PALE,face=None),rel)
    # 冰泡泡
    for rel in ['ice_bubble_3.png','ice_bubble_3_cracked2.png','ice_bubble_3_cracked3.png']:
        w,h=size_of(rel)
        img=draw_cloud((w,h),C.WHITE,C.SKY_LIGHT,face=None)
        if 'cracked' in rel:
            d=ImageDraw.Draw(img)
            n=2 if 'cracked2' in rel else 3
            import random; random.seed(13)
            for _ in range(n):
                x1,y1=random.uniform(w*0.2,w*0.8),random.uniform(h*0.2,h*0.4)
                d.line([x1,y1,x1+w*0.15,y1+h*0.2,x1+w*0.05,y1+h*0.35],fill=(255,255,255,200),width=max(1,w//64))
        save(img,rel)

# ============ 7. 道具 ============
def gen_items():
    print("\n[道具]")
    # 炸弹 -> 云朵炸弹
    rel='Items/bomb.png'; w,h=size_of(rel)
    img=Image.new('RGBA',(w,h),(0,0,0,0))
    m=ellipse_mask((w,h),int(min(w,h)*0.04))
    g=radial((w,h),C.LAVENDER,(120,110,175),(w*0.35,h*0.3))
    img.paste(g,(0,0),m)
    add_stroke(img,m,(255,255,255,235),max(2,w//32))
    d=ImageDraw.Draw(img)
    d.arc([w*0.6,h*0.18,w*0.82,h*0.42],-100,60,fill=(*C.GOLD_DEEP,255),width=max(2,w//24))
    save(img,rel)
    # 弹跳平台 / 冰平台 / 尖刺
    rel='Items/bounce_platform.png'; w,h=size_of(rel)
    img=soft_panel((w,h),fill=(*C.MINT,240),border=(255,255,255,240),radius=min(w,h)//3)
    save(img,rel)
    rel='Items/ice_platform.png'; w,h=size_of(rel)
    img=soft_panel((w,h),fill=(*C.SKY_LIGHT,240),border=(255,255,255,240),radius=min(w,h)//3)
    save(img,rel)
    rel='Items/spike.png'; w,h=size_of(rel)
    img=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(img)
    for i in range(4):
        x=w*(0.15+i*0.23)
        d.polygon([(x,h*0.8),(x+w*0.1,h*0.25),(x+w*0.2,h*0.8)],fill=(*C.SKY_LIGHT,255),outline=(*C.SKY_DEEP,255))
    save(img,rel)

# ============ 8. 道具能力图标 ============
def gen_powerups():
    print("\n[能力图标]")
    cfg={
        'Powerups/arrows_power.png': C.SKY,
        'Powerups/bomb_power.png':   C.LAVENDER,
        'Powerups/looking_glass_power.png': C.MINT,
        'Powerups/magnet_power.png': C.GOLD,
    }
    for rel,col in cfg.items():
        w,h=size_of(rel)
        img=draw_cloud((w,h),C.CREAM,col,face=None)
        save(img,rel)

# ============ 9. 结果星星 ============
def gen_results():
    print("\n[结算]")
    for i in (1,2,3):
        rel='Results/Result_%d.png'%i
        w,h=size_of(rel)
        img=Image.new('RGBA',(w,h),(0,0,0,0))
        # 云朵底 + 星星
        cloud=draw_cloud((w,h),C.CREAM,C.SKY_LIGHT,face=None)
        img.alpha_composite(cloud)
        star=star_icon((int(w*0.6),int(h*0.6)),C.GOLD)
        img.alpha_composite(star,(int(w*0.2),int(h*0.18)))
        save(img,rel)

if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    gen_buttons()
    gen_panels()
    gen_ui_icons()
    gen_settings_icons()
    gen_ingredients()
    gen_bubbles()
    gen_items()
    gen_powerups()
    gen_results()
    print("\n第一批完成, 输出目录:", OUT)
