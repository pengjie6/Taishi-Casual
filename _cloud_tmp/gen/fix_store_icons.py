# -*- coding: utf-8 -*-
"""
修复商店4个道具图标内容不明确:
bomb/magnet/looking_glass/arrows 首轮都画成同款云朵剪影, 无法区分。
本脚本保留云朵漫享时光配色(天蓝/奶白/淡金), 但明确画出每种道具的特征形状。
"""
import os, sys, math
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_style import *

ROOT="D:/unitystudy/project/泡泡弹射"
IMG=os.path.join(ROOT,"Assets/Project Data/Game/Images/Powerups")
OUT=os.path.join(ROOT,"_cloud_tmp/gen/out/Powerups")

def save(img,name):
    img.convert('RGBA').save(os.path.join(IMG,name))
    os.makedirs(OUT,exist_ok=True)
    img.convert('RGBA').save(os.path.join(OUT,name))
    print("  已重绘",name,img.size)

def base_cloud(w,h,top,bottom,face=None):
    """柔和云朵底衬"""
    return draw_cloud((w,h),top,bottom,face=face)

def draw_bomb(size):
    """炸弹: 深蓝紫圆球 + 淡金引线 + 火花, 云朵底衬"""
    w,h=size
    img=Image.new('RGBA',size,(0,0,0,0))
    # 云朵底
    img.alpha_composite(base_cloud(w,h,C.SKY_PALE,C.SKY_LIGHT))
    d=ImageDraw.Draw(img)
    cx,cy=w*0.5,h*0.56
    r=min(w,h)*0.26
    # 炸弹球体
    g=radial((w,h),(105,108,150),(58,62,100),(w*0.42,h*0.48))
    m=ellipse_mask((w,h),int(min(w,h)*0.06))
    ball=Image.new('RGBA',size,(0,0,0,0));ball.paste(g,(0,0),m)
    # 裁剪到球区域
    bm=Image.new('L',size,0)
    ImageDraw.Draw(bm).ellipse([cx-r,cy-r,cx+r,cy+r],fill=255)
    ball.putalpha(bm)
    img.alpha_composite(ball)
    add_stroke(img,bm,(255,255,255,235),max(2,min(w,h)//48))
    d=ImageDraw.Draw(img)
    # 高光
    d.ellipse([cx-r*0.55,cy-r*0.6,cx-r*0.1,cy-r*0.2],fill=(255,255,255,150))
    # 引线(淡金)
    d.line([cx+r*0.3,cy-r*0.8,cx+r*0.6,cy-r*1.3,cx+r*0.35,cy-r*1.75],fill=(*C.GOLD_DEEP,255),width=max(2,int(w*0.035)),joint='curve')
    # 火花
    sx,sy=cx+r*0.35,cy-r*1.75
    sr=max(3,int(w*0.05))
    for a in range(0,360,60):
        rad=math.radians(a)
        d.line([sx,sy,sx+sr*1.8*math.cos(rad),sy+sr*1.8*math.sin(rad)],fill=(*C.GOLD,255),width=max(1,int(w*0.018)))
    d.ellipse([sx-sr,sy-sr,sx+sr,sy+sr],fill=(*C.GOLD_LIGHT,255))
    return img

def draw_magnet(size):
    """磁铁: 蓝色U型马蹄磁铁, 红蓝两极, 云朵底衬"""
    w,h=size
    img=base_cloud(w,h,C.SKY_PALE,C.SKY_LIGHT)
    d=ImageDraw.Draw(img)
    cx,cy=w*0.5,h*0.56
    ow=min(w,h)*0.20   # 半宽
    oh=min(w,h)*0.26   # 高
    t=min(w,h)*0.09    # 厚度
    # U型: 左臂 + 右臂 + 底部连接
    col=(*C.SKY_DEEP,255)
    d.rectangle([cx-ow,cy-oh,cx-ow+t,cy+oh],fill=col)
    d.rectangle([cx+ow-t,cy-oh,cx+ow,cy+oh],fill=col)
    d.rectangle([cx-ow,cy+oh-t,cx+ow,cy+oh],fill=col)
    # 圆角
    d.ellipse([cx-ow-t*0.3,cy-oh-t*0.3,cx-ow+t*1.3,cy-oh+t*0.5],fill=col)
    d.ellipse([cx+ow-t*1.3,cy-oh-t*0.3,cx+ow+t*0.3,cy-oh+t*0.5],fill=col)
    # 两极: 左红右金
    d.rectangle([cx-ow,cy+oh-t*0.1,cx-ow+t,cy+oh+t*0.55],fill=(*C.BLUSH,255))
    d.rectangle([cx+ow-t,cy+oh-t*0.1,cx+ow,cy+oh+t*0.55],fill=(*C.GOLD,255))
    # 高光
    d.line([cx-ow+t*0.3,cy-oh+t,cx-ow+t*0.3,cy+oh-t*1.5],fill=(255,255,255,130),width=max(1,int(w*0.015)))
    return img

def draw_looking_glass(size):
    """放大镜: 青绿镜片 + 手柄, 云朵底衬"""
    w,h=size
    img=base_cloud(w,h,C.SKY_PALE,C.MINT)
    d=ImageDraw.Draw(img)
    cx,cy=w*0.44,h*0.46
    r=min(w,h)*0.22
    # 镜框
    d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(*C.SKY_DEEP,255),width=max(3,int(w*0.055)))
    # 镜片(半透明)
    d.ellipse([cx-r*0.8,cy-r*0.8,cx+r*0.8,cy+r*0.8],fill=(*C.SKY_LIGHT,180))
    # 手柄
    hx1,hy1=cx+r*0.7,cy+r*0.7
    hx2,hy2=cx+r*1.5,cy+r*1.6
    d.line([hx1,hy1,hx2,hy2],fill=(*C.GOLD_DEEP,255),width=max(4,int(w*0.09)))
    d.ellipse([hx2-min(w,h)*0.04,hy2-min(w,h)*0.04,hx2+min(w,h)*0.04,hy2+min(w,h)*0.04],fill=(*C.GOLD,255))
    # 镜片高光
    d.arc([cx-r*0.65,cy-r*0.65,cx-r*0.15,cy-r*0.15],120,240,fill=(255,255,255,200),width=max(1,int(w*0.02)))
    return img

def draw_arrows(size):
    """箭头: 双向上箭头, 云朵底衬"""
    w,h=size
    img=base_cloud(w,h,C.SKY_PALE,C.SKY_LIGHT)
    d=ImageDraw.Draw(img)
    cx=w*0.5
    lw=max(4,int(w*0.075))
    for off in (-min(w,h)*0.13, min(w,h)*0.13):
        y=h*0.56+off
        d.line([cx-min(w,h)*0.22,y+min(w,h)*0.16,cx,y-min(w,h)*0.14,cx+min(w,h)*0.22,y+min(w,h)*0.16],
               fill=(*C.SKY_DEEP,255),width=lw,joint='curve')
        # 圆头
        for x,yy in [(cx-min(w,h)*0.22,y+min(w,h)*0.16),(cx,y-min(w,h)*0.14),(cx+min(w,h)*0.22,y+min(w,h)*0.16)]:
            d.ellipse([x-lw/2,yy-lw/2,x+lw/2,yy+lw/2],fill=(*C.SKY_DEEP,255))
    return img

if __name__=='__main__':
    for name,fn in [('bomb_power.png',draw_bomb),('magnet_power.png',draw_magnet),
                    ('looking_glass_power.png',draw_looking_glass),('arrows_power.png',draw_arrows)]:
        w,h=512,512
        save(fn((w,h)),name)
    print("\n商店道具图标修复完成")
