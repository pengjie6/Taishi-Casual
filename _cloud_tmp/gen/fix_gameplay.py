# -*- coding: utf-8 -*-
"""
修复两个可玩性问题:
1) 关卡场地边界看不清: black.png (Field.mat 场地贴图) 从浅蓝改回深蓝灰, 与浅色背景形成对比
2) 棋子等级难分辨: 按 stageId 画 1/2/3 个明显的云朵标记点 + 等级明度递增
保持所有图片尺寸和 .meta 不变
"""
import os, sys, math
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_style import *

ROOT="D:/unitystudy/project/泡泡弹射"
IMG=os.path.join(ROOT,"Assets/Project Data/Game/Images")
OUT=os.path.join(ROOT,"_cloud_tmp/gen/out")

# ============ 1. 场地边界: black.png 用深色云影 ============
def fix_field():
    print("[场地边界]")
    w,h=512,512
    # 深蓝灰云影色 - 与浅蓝奶白背景强对比, 平滑渐变无斑驳
    top=(62,102,132)
    bottom=(44,78,104)
    img=vgrad((w,h),top,bottom)
    dst=os.path.join(IMG,"black.png")
    img.convert('RGBA').save(dst)
    os.makedirs(os.path.join(OUT),exist_ok=True)
    img.convert('RGBA').save(os.path.join(OUT,"black.png"))
    print("  black.png -> 深蓝灰云影 (58,96,124)")

# ============ 2. 棋子等级标记 ============
def draw_level_dots(img, stage, w, h, color):
    """在棋子中间画 1/2/3 个明显的云朵标记点"""
    d=ImageDraw.Draw(img)
    n=stage+1  # stage 0/1/2 -> 1/2/3 个点
    cy=h*0.52
    er=max(5,int(min(w,h)*0.055))
    if n==1:
        xs=[w*0.5]
    elif n==2:
        xs=[w*0.40,w*0.60]
    else:
        xs=[w*0.34,w*0.5,w*0.66]
    # 三点对应 stage3 时更大间距
    for x in xs:
        # 白底圆 + 彩色内点 + 描边, 保证在浅色棋子上清晰
        d.ellipse([x-er*1.5,cy-er*1.5,x+er*1.5,cy+er*1.5],fill=(255,255,255,240))
        d.ellipse([x-er,cy-er,x+er,cy+er],fill=(*color,255),outline=(255,255,255,255),width=max(1,er//3))
        # 高光
        d.ellipse([x-er*0.5,cy-er*0.6,x-er*0.05,cy-er*0.15],fill=(255,255,255,200))

def polygon_bubble_v2(size, sides, top, bottom, stage, dot_color):
    """带等级标记的棋子"""
    w,h=size
    cx,cy=w/2,h*0.48
    R=min(w,h)*0.42
    mask=Image.new('L',size,0)
    d=ImageDraw.Draw(mask)
    if sides==0:
        bumps=[(0.5,0.32,0.20),(0.72,0.5,0.19),(0.5,0.62,0.20),(0.28,0.5,0.19)]
        for bx,by,br in bumps:
            x,y=bx*w,by*h; rr=br*min(w,h)
            d.ellipse([x-rr,y-rr,x+rr,y+rr],fill=255)
        d.ellipse([cx-R*0.6,cy-R*0.5,cx+R*0.6,cy+R*0.7],fill=255)
    else:
        pts=[]
        start=-math.pi/2
        for i in range(sides):
            a=start+2*math.pi*i/sides
            pts.append((cx+R*math.cos(a),cy+R*math.sin(a)))
        d.polygon(pts,fill=255)
    mask=mask.filter(ImageFilter.GaussianBlur(max(0,min(w,h)//128)))
    grad=vgrad(size,top,bottom)
    img=Image.new('RGBA',size,(0,0,0,0))
    img.paste(grad,(0,0),mask)
    add_stroke(img,mask,(255,255,255,235),max(2,min(w,h)//48))
    # 高光
    hi=Image.new('L',size,0)
    ImageDraw.Draw(hi).ellipse([w*0.28,h*0.22,w*0.55,h*0.42],fill=110)
    hi=hi.filter(ImageFilter.GaussianBlur(max(1,min(w,h)//16)))
    hi=ImageChops.multiply(hi,mask)
    hl=Image.new('RGBA',size,(255,255,255,0));hl.putalpha(hi)
    img.alpha_composite(hl)
    # 等级标记
    draw_level_dots(img,stage,w,h,dot_color)
    return img

def fix_ingredients():
    print("[棋子等级]")
    # 品类: (形状, 基础色, 等级加深色)
    cfg={
        'Bat':           (3,(255,205,210),(238,140,155)),
        'Bones':         (6,(252,230,170),(222,172,84)),
        'Clover_leaf':   (0,(168,220,200),(110,180,158)),
        'Crystal_blue':  (4,(176,222,238),(74,158,196)),
        'Crystal_yellow':(0,(252,230,170),(222,172,84)),   # 星形改云团避免与Crystal_blue混淆
        'Eyeball':       (5,(255,253,244),(176,222,238)),
        'Feather':       (5,(168,220,200),(110,180,158)),
        'Flower_petal':  (0,(196,190,232),(150,140,205)),
        'Shroom_purple': (5,(196,190,232),(150,140,205)),
        'Shroom_red':    (5,(255,205,210),(238,140,155)),
    }
    for name,(sides,base,deep) in cfg.items():
        for stage in (0,1,2):
            rel='Ingredients/%s/%s_%d.png'%(name,name,stage+1)
            p=os.path.join(IMG,rel)
            w,h=Image.open(p).size
            # 等级越高颜色越深/越饱和, 加强区分
            t=stage*0.22
            top=tuple(int(base[i]*(1-t)+deep[i]*t) for i in range(3))
            bot=tuple(int(base[i]*0.75*(1-t)+deep[i]*0.85*t) for i in range(3))
            img=polygon_bubble_v2((w,h),sides,top,bot,stage,deep)
            img.save(p)
            os.makedirs(os.path.dirname(os.path.join(OUT,rel)),exist_ok=True)
            img.save(os.path.join(OUT,rel))
            print("  %s_%d: %d个标记点"%(name,stage+1,stage+1))

if __name__=='__main__':
    fix_field()
    fix_ingredients()
    print("\n修复完成")
