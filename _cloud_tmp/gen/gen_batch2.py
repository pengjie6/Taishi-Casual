# -*- coding: utf-8 -*-
"""
第二批: 贴图和装饰 - 地图/场景/粒子/商店/图集/结晶/笼子等
策略: 技术性贴图用 remap_palette 保护结构; 装饰性用云朵主题重绘
"""
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, os.path.dirname(__file__))
from cloud_style import *

ROOT = "D:/unitystudy/project/泡泡弹射"
IMG  = os.path.join(ROOT, "Assets/Project Data/Game/Images")
TEX  = os.path.join(ROOT, "Assets/Project Data/Game/Textures")
OUT  = os.path.join(ROOT, "_cloud_tmp/gen/out")

def read(path):
    return Image.open(path).convert('RGBA')

def size_of(rel, base=IMG):
    return Image.open(os.path.join(base,rel)).size

def save(img, rel, base=OUT):
    dst=os.path.join(base,rel)
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    img.convert('RGBA').save(dst)
    print("  OK",rel,img.size)

def remap(rel, mode='sky', base=IMG):
    """保留原图结构和alpha, 重新映射颜色"""
    src=read(os.path.join(base,rel))
    out=remap_palette(src,mode)
    save(out,rel)

# ============ 1. 粒子/技术贴图 (重映射配色, 保护结构) ============
def gen_particles():
    print("\n[粒子/技术贴图]")
    mapping={
        'Particles/Fog.png': 'cream',
        'Particles/board.png': 'sky',
        'Particles/ice_spritesheet.png': 'sky',
        'Particles/pop.png': 'cream',
        'Particles/pop_death.png': 'sky',
        'Particles/round.png': 'cream',
        'Particles/round_gradient.png': 'sky',
        'Particles/round_half.png': 'sky',
        'Particles/round_small_blurry.png': 'cream',
        'Particles/snow_01.png': 'cream',
        'Particles/star2.png': 'gold',
        'Particles/text_back.png': 'sky',
        'Base/Misc/Shine.png': 'gold',
        'Base/Misc/circle_glow.png': 'cream',
        'Base/Misc/square.png': 'cream',
        'Projectile/background_mask.png': 'sky',
        'Projectile/projectile_mask.png': 'sky',
        'Projectile/dot.png': 'sky',
        'Projectile/line.png': 'sky',
        'Projectile/arrow.png': 'gold',
        'Prop/light.png': 'gold',
        'Prop/light_blurry.png': 'gold',
        'Prop/light 1.png': 'gold',
        'Store/blinder.png': 'sky',
        'Store/background_gradient_store.png': 'sky',
    }
    for rel,mode in mapping.items():
        remap(rel,mode)

# ============ 2. 图集 (保护切分结构, 仅重映射颜色) ============
def gen_atlas():
    print("\n[图集]")
    remap('bubble_map_atlas.png','sky',base=TEX)
    remap('puzzle_atlas.png','sky',base=TEX)
    remap('light_gradient.png','gold',base=TEX)

# ============ 3. 地图/场景 (云海主题) ============
def gen_map():
    print("\n[地图场景]")
    # wall_1/2: 云海纹理背景 -> 用渐变+云朵重绘
    for rel in ['wall_1.png','wall_2.png']:
        w,h=size_of(rel)
        img=Image.new('RGBA',(w,h),(*C.SKY_PALE,255))
        d=ImageDraw.Draw(img)
        # 天蓝渐变
        g=vgrad((w,h),C.SKY_LIGHT,C.CREAM)
        img.paste(g)
        # 点缀云朵
        random.seed(7 if '1' in rel else 13)
        for _ in range(28):
            cx=random.randint(0,w); cy=random.randint(0,h)
            r=random.randint(w//40,w//14)
            c=draw_cloud((r*2,r*2),C.WHITE,C.SKY_PALE,face=None)
            c.putalpha(c.getchannel('A').point(lambda v:int(v*random.uniform(0.3,0.7))))
            img.alpha_composite(c,(cx-r,cy-r))
        save(img,rel)
    # map_c1/c2: 竖长地图背景 -> 云中小径
    for rel in ['Map/map_c1.png','Map/map_c2.png']:
        w,h=size_of(rel)
        g=vgrad((w,h),C.SKY,C.SKY_PALE)
        img=Image.new('RGBA',(w,h)); img.paste(g)
        d=ImageDraw.Draw(img)
        # 淡金蜿蜒小路
        pts=[]
        for y in range(0,h,h//20):
            x=w*0.5 + w*0.22*math.sin(y/h*math.pi*3 + (0 if 'c1' in rel else 1.5))
            pts.append((x,y))
        d.line(pts,fill=(*C.GOLD_LIGHT,180),width=w//8,joint='curve')
        d.line(pts,fill=(*C.CREAM,200),width=w//12,joint='curve')
        # 云朵节点
        for x,y in pts[::4]:
            c=draw_cloud((w//3,w//3),C.WHITE,C.SKY_LIGHT,face=None)
            img.alpha_composite(c,(int(x-w//6),int(y-w//6)))
        save(img,rel)
    # map_bottom
    rel='Map/map_bottom.png'; w,h=size_of(rel)
    img=soft_panel((w,h),fill=(*C.SKY_LIGHT,255),border=(255,255,255,240),radius=h//3)
    save(img,rel)
    # chain / level_circle / window
    rel='Map/chain.png'; w,h=size_of(rel)
    img=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(img)
    for x in range(0,w,w//10):
        d.ellipse([x,h*0.3,x+w//8,h*0.7],outline=(*C.SKY_DEEP,255),width=max(1,h//16))
    save(img,rel)
    rel='Map/level_circle.png'; w,h=size_of(rel)
    img=radial((w,h),C.CREAM,C.SKY,(w*0.4,h*0.35))
    m=ellipse_mask((w,h),int(min(w,h)*0.04)); img.putalpha(m)
    add_stroke(img,m,(255,255,255,240),max(1,w//16))
    save(img,rel)
    rel='Map/window.png'; w,h=size_of(rel)
    img=soft_panel((w,h),fill=(*C.SKY_PALE,240),border=(255,255,255,240),radius=w//4)
    save(img,rel)

# ============ 4. 局内背景 (Level Backgrounds) ============
def gen_levelbg():
    print("\n[局内背景]")
    # 晨风/午后/晚霞 三套
    themes=[
        ((176,222,238),(255,253,244)),   # 晨风: 天蓝->奶白
        ((252,230,170),(255,248,226)),   # 午后: 淡金->暖奶白
        ((196,190,232),(255,230,215)),   # 晚霞: 淡紫->暖粉
    ]
    for i,rel in enumerate(['蓝天背景','绿地背景']):
        # 用通用名生成到 out, 后面统一覆盖
        pass
    # 实际场景里的背景prefab引用的是 board/round 等贴图, 已在粒子中处理
    # 生成三张主题背景备用(供后续替换 wall 使用)
    for i,(c1,c2) in enumerate(themes):
        img=vgrad((1080,1920),c1,c2)
        d=ImageDraw.Draw(img)
        random.seed(100+i)
        for _ in range(20):
            x=random.randint(0,1080); y=random.randint(0,1920)
            r=random.randint(60,180)
            c=draw_cloud((r*2,r*2),C.WHITE,c1,face=None)
            c.putalpha(c.getchannel('A').point(lambda v:int(v*0.5)))
            img.alpha_composite(c,(x-r,y-r))
        save(img,'_theme/levelbg_%d.png'%(i+1))

# ============ 5. 商店 (云朵商店) ============
def gen_store():
    print("\n[商店]")
    for rel in ['Store/panel_blue_store.png','Store/panel_purple_store.png',
                'Store/panel_red_white.png','Store/panel_yellow_white.png']:
        w,h=size_of(rel)
        cols={'blue':C.SKY_LIGHT,'purple':C.LAVENDER,'red':C.BLUSH,'yellow':C.GOLD_LIGHT}
        col=cols[rel.split('_')[1].split('.')[0]]
        img=soft_panel((w,h),fill=(*col,245),border=(255,255,255,245),radius=min(w,h)//5)
        save(img,rel)
    for rel in ['Store/badge_orange.png','Store/header_orange.png']:
        w,h=size_of(rel)
        img=gummy_button((w,h),C.GOLD,C.GOLD_DEEP,radius=min(w,h)//4)
        save(img,rel)
    # 金币包
    for i,rel in enumerate(['Store/ic_coins_pack_1.png','Store/ic_coins_pack_2.png','Store/ic_coins_pack_3.png']):
        w,h=size_of(rel)
        img=Image.new('RGBA',(w,h),(0,0,0,0))
        c=draw_cloud((int(w*0.9),int(h*0.7)),C.GOLD_LIGHT,C.GOLD_DEEP,face=None)
        img.alpha_composite(c,(int(w*0.05),int(h*0.15)))
        save(img,rel)
    rel='Store/ic_infinity.png'; w,h=size_of(rel)
    img=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(img)
    d.arc([w*0.1,h*0.2,w*0.55,h*0.8],90,270,fill=(*C.SKY_DEEP,255),width=max(1,h//8))
    d.arc([w*0.45,h*0.2,w*0.9,h*0.8],270,90,fill=(*C.SKY_DEEP,255),width=max(1,h//8))
    save(img,rel)
    rel='Store/ic_noads_small.png'; w,h=size_of(rel)
    img=Image.new('RGBA',(w,h),(0,0,0,0))
    m=ellipse_mask((w,h),int(min(w,h)*0.05))
    img.paste(radial((w,h),C.SKY_LIGHT,C.SKY_DEEP),(0,0),m)
    add_stroke(img,m,(255,255,255,240),max(1,w//24))
    d=ImageDraw.Draw(img); lw=max(2,w//8)
    d.line([w*0.25,h*0.25,w*0.75,h*0.75],fill=(255,255,255,245),width=lw)
    save(img,rel)
    remap('Base/Store/store.png','sky')

# ============ 6. 笼子/结晶/箱子 ============
def gen_cage_crate():
    print("\n[笼子/箱子]")
    for rel in ['Cage/cage_default.png','Cage/cage_stun.png']:
        w,h=size_of(rel)
        img=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(img)
        # 云朵笼子
        c=draw_cloud((w,h),C.CREAM,C.SKY_LIGHT,face=None)
        img.alpha_composite(c)
        d=ImageDraw.Draw(img)
        for x in [w*0.25,w*0.5,w*0.75]:
            d.line([x,h*0.2,x,h*0.8],fill=(*C.SKY_DEEP,180),width=max(1,w//24))
        save(img,rel)
    for rel in ['Cage/wing_animation.png','Cage/wing_stunned.png']:
        w,h=size_of(rel)
        img=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(img)
        d.polygon([(w*0.15,h*0.5),(w*0.45,h*0.2),(w*0.45,h*0.8)],fill=(*C.CREAM,220),outline=(*C.SKY,255))
        d.polygon([(w*0.85,h*0.5),(w*0.55,h*0.2),(w*0.55,h*0.8)],fill=(*C.CREAM,220),outline=(*C.SKY,255))
        save(img,rel)
    for i,rel in enumerate(['Crate/crate_01.png','Crate/crate_02.png','Crate/crate_03.png']):
        w,h=size_of(rel)
        img=soft_panel((w,h),fill=(*C.GOLD_LIGHT,250),border=(255,255,255,240),radius=w//6)
        d=ImageDraw.Draw(img)
        d.line([w*0.2,h*0.2,w*0.8,h*0.8],fill=(*C.GOLD_DEEP,200),width=max(1,w//16))
        d.line([w*0.8,h*0.2,w*0.2,h*0.8],fill=(*C.GOLD_DEEP,200),width=max(1,w//16))
        save(img,rel)
    # Circle.png
    rel='Circle.png'; w,h=size_of(rel)
    img=radial((w,h),C.CREAM,C.SKY_LIGHT)
    m=ellipse_mask((w,h),int(min(w,h)*0.03)); img.putalpha(m)
    save(img,rel)

# ============ 7. 关卡编辑器图标 ============
def gen_leveleditor():
    print("\n[关卡编辑器]")
    cfg={'bounce zone editor.png':C.MINT,'cage editor.png':C.SKY,
         'ice zone editor.png':C.SKY_LIGHT,'spikes editor.png':C.BLUSH,
         'teleport editor (sprite).png':C.LAVENDER,'teleport editor.png':C.LAVENDER,
         'wind zone editor.png':C.CREAM}
    for name,col in cfg.items():
        rel='LevelEditor/'+name; w,h=size_of(rel)
        img=draw_cloud((w,h),C.CREAM,col,face=None)
        save(img,rel)

# ============ 8. 其余杂项 ============
def gen_misc():
    print("\n[杂项]")
    for rel in ['Base/Misc/universal_back.png','Base/Misc/close_icon.png','Base/Misc/ic_ad.png',
                'Base/Store/cross.png','Base/Store/store.png','UI/no_ads.png','UI/web.png',
                'UI/grad_shine_round.png','UI/grad_shine_square.png','UI/circle_frame_medium.png',
                'UI/ic_indicator.png','Prop/broom.png','Prop/candles.png']:
        try:
            remap(rel,'sky')
        except Exception as e:
            print("  跳过",rel,str(e)[:30])
    # loading_bg 特殊处理
    rel='UI/loading_bg.png'; w,h=size_of(rel)
    img=vgrad((w,h),C.SKY,C.CREAM)
    d=ImageDraw.Draw(img)
    random.seed(77)
    for _ in range(24):
        x=random.randint(0,w); y=random.randint(0,h)
        r=random.randint(80,220)
        c=draw_cloud((r*2,r*2),C.WHITE,C.SKY_LIGHT,face=None)
        c.putalpha(c.getchannel('A').point(lambda v:int(v*0.55)))
        img.alpha_composite(c,(x-r,y-r))
    save(img,rel)

if __name__=='__main__':
    gen_particles()
    gen_atlas()
    gen_map()
    gen_levelbg()
    gen_store()
    gen_cage_crate()
    gen_leveleditor()
    gen_misc()
    print("\n第二批完成")
