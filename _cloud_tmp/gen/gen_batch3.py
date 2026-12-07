# -*- coding: utf-8 -*-
"""
第三批: ADSDK 中的游戏UI(侧边栏按钮/背景栏/激励视频按钮) + logo + 游戏名图
注意: 只重绘游戏UI部分, SDK功能素材(close/×/vd/ima/coin/upgrades_frame)不动
"""
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, os.path.dirname(__file__))
from cloud_style import *

ROOT = "D:/unitystudy/project/泡泡弹射"
AD   = os.path.join(ROOT, "Assets/AdSDK/AdSDK/Resources")
OUT  = os.path.join(ROOT, "_cloud_tmp/gen/out/ADSDK")

def size_of(rel):
    return Image.open(os.path.join(AD,rel)).size

def save(img, rel):
    dst=os.path.join(OUT,rel)
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    img.convert('RGBA').save(dst)
    print("  OK",rel,img.size)

# ============ 1. 侧边栏按钮(绿色圆形菜单) ============
def gen_sidebar_btn():
    print("\n[侧边栏按钮]")
    rel='侧边栏 (2).png'; w,h=size_of(rel)
    img=Image.new('RGBA',(w,h),(0,0,0,0))
    m=ellipse_mask((w,h),int(min(w,h)*0.06))
    g=radial((w,h),C.SKY_LIGHT,C.SKY_DEEP,(w*0.35,h*0.3))
    img.paste(g,(0,0),m)
    add_stroke(img,m,(255,255,255,245),max(1,w//16))
    d=ImageDraw.Draw(img)
    col=(255,253,244,255)
    for i in range(3):
        y=h*(0.35+i*0.15)
        d.rounded_rectangle([w*0.28,y-h*0.025,w*0.72,y+h*0.025],radius=h*0.025,fill=col)
    # 小云装饰
    save(img,rel)

# ============ 2. 背景栏(侧边栏底板) ============
def gen_sidebar_panel():
    print("\n[背景栏]")
    rel='侧边栏底板.png'; w,h=size_of(rel)
    img=soft_panel((w,h),fill=(*C.CREAM,250),border=(*C.SKY,255),radius=min(w,h)//6)
    # 顶部云朵标签
    d=ImageDraw.Draw(img)
    tab=draw_cloud((w//2,h//5),C.SKY_LIGHT,C.SKY,face=None)
    img.alpha_composite(tab,(w//4,0))
    save(img,rel)

# ============ 3. 激励视频按钮 ============
def gen_reward_buttons():
    print("\n[激励视频按钮]")
    # 领取按钮(红色胶囊 -> 淡金软糖)
    rel='领取按钮.png'; w,h=size_of(rel)
    img=gummy_button((w,h),C.GOLD,C.GOLD_DEEP,radius=h//2)
    save(img,rel)
    # 按钮(绿色胶囊 -> 天蓝软糖)
    rel='按钮.png'; w,h=size_of(rel)
    img=gummy_button((w,h),C.SKY,C.SKY_DEEP,radius=h//2)
    save(img,rel)
    # ui_button_blue / brown -> 天蓝/淡金
    for rel,c1,c2 in [('ui_button_blue.png',C.SKY_LIGHT,C.SKY_DEEP),
                      ('ui_button_brown.png',C.GOLD_LIGHT,C.GOLD_DEEP)]:
        w,h=size_of(rel)
        img=gummy_button((w,h),c1,c2,radius=min(w,h)//4)
        save(img,rel)

# ============ 4. logo (云朵漫享时光) ============
def draw_art_text(img, text, cx, cy, size, outline=(255,255,255,255), shadow=True):
    """艺术字: 描边+渐变填充+阴影"""
    f=font(size)
    d=ImageDraw.Draw(img)
    bb=d.textbbox((0,0),text,font=f)
    tw,th=bb[2]-bb[0],bb[3]-bb[1]
    x=cx-tw/2-bb[0]; y=cy-th/2-bb[1]
    if shadow:
        d.text((x+size*0.06,y+size*0.06),text,font=f,fill=(74,158,196,120))
    # 粗描边
    sw=max(2,int(size*0.14))
    for dx in range(-sw,sw+1,2):
        for dy in range(-sw,sw+1,2):
            if dx*dx+dy*dy<=sw*sw:
                d.text((x+dx,y+dy),text,font=f,fill=outline)
    # 渐变文字(用蒙版)
    mask=Image.new('L',img.size,0)
    ImageDraw.Draw(mask).text((x,y),text,font=f,fill=255)
    grad=vgrad(img.size,C.SKY_DEEP,C.SKY_LIGHT)
    layer=Image.new('RGBA',img.size,(0,0,0,0))
    layer.paste(grad,(0,0),mask)
    img.alpha_composite(layer)

def gen_logo():
    print("\n[logo - 云朵漫享时光]")
    rel='logo.png'; w,h=size_of(rel)  # 600x600
    img=Image.new('RGBA',(w,h),(0,0,0,0))
    # 云朵底衬(多朵云组成, 自然融入)
    random.seed(2026)
    for i in range(7):
        cx=random.randint(int(w*0.15),int(w*0.85)); cy=random.randint(int(h*0.2),int(h*0.8))
        r=random.randint(int(w*0.18),int(w*0.3))
        c=draw_cloud((r*2,r*2),C.CREAM,C.SKY_LIGHT,face=None)
        img.alpha_composite(c,(int(cx-r),int(cy-r)))
    # 主云朵(居中大云)
    main=draw_cloud((int(w*0.9),int(h*0.55)),C.WHITE,C.SKY_LIGHT,face=None)
    img.alpha_composite(main,(int(w*0.05),int(h*0.22)))
    # 标题文字
    draw_art_text(img,'云朵漫享时光',w/2,h*0.45,int(w*0.135))
    draw_art_text(img,'Cloudland · 悠享时光',w/2,h*0.63,int(w*0.055),outline=(255,253,244,255),shadow=False)
    # 淡金星星点缀
    d=ImageDraw.Draw(img)
    for x,y,r in [(w*0.15,h*0.3,w*0.03),(w*0.85,h*0.35,w*0.025),(w*0.2,h*0.7,w*0.02)]:
        d.ellipse([x-r,y-r,x+r,y+r],fill=(*C.GOLD,255))
    save(img,rel)

    # 雪落无声闯关600.png -> 通关图(云朵主题)
    rel='雪落无声闯关600.png'; w,h=size_of(rel)
    img=Image.new('RGBA',(w,h),(0,0,0,0))
    g=vgrad((w,h),C.SKY,C.CREAM)
    m=rounded_mask((w,h),w//10); img.paste(g,(0,0),m)
    for i in range(5):
        x=random.randint(0,w); y=random.randint(0,h)
        r=random.randint(w//6,w//4)
        c=draw_cloud((r*2,r*2),C.WHITE,C.SKY_LIGHT,face=None)
        img.alpha_composite(c,(x-r,y-r))
    draw_art_text(img,'云朵漫享时光',w/2,h*0.4,int(w*0.11))
    draw_art_text(img,'通关啦',w/2,h*0.6,int(w*0.1),outline=(*C.GOLD,255))
    save(img,rel)

    # 巧摆图形.png / 乐捏趣玩闯关cbl.png -> 游戏名条
    for rel in ['巧摆图形.png','乐捏趣玩闯关cbl.png']:
        w,h=size_of(rel)
        img=gummy_button((w,h),C.SKY,C.SKY_DEEP,radius=h//3)
        d=ImageDraw.Draw(img)
        # 自适应字号, 确保文字在框内
        fs=int(h*0.55)
        while fs>8:
            f=font(fs); bb=d.textbbox((0,0),'云朵漫享时光',font=f)
            if bb[2]-bb[0] <= w*0.88: break
            fs-=1
        f=font(fs); bb=d.textbbox((0,0),'云朵漫享时光',font=f)
        tw=bb[2]-bb[0]
        sw=max(1,int(h*0.06))
        x=(w-tw)//2-bb[0]; y=(h-(bb[3]-bb[1]))//2-bb[1]
        for dx in range(-sw,sw+1):
            for dy in range(-sw,sw+1):
                d.text((x+dx,y+dy),'云朵漫享时光',font=f,fill=(255,255,255,255))
        d.text((x,y),'云朵漫享时光',font=f,fill=C.TEXT_DARK+(255,))
        save(img,rel)

if __name__=='__main__':
    gen_sidebar_btn()
    gen_sidebar_panel()
    gen_reward_buttons()
    gen_logo()
    print("\n第三批完成")
