# -*- coding: utf-8 -*-
"""
修复地图路径与关卡节点错位:
原版 map_c1/c2 的黄色路径走向是固定的(关卡节点按此摆放),
首轮重绘改变了路径走向导致节点脱线。
本脚本基于原版图片做精确颜色替换, 完整保留路径走向, 只换主题配色。
"""
import os, sys, random
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_style import C

ROOT="D:/unitystudy/project/泡泡弹射"
BAK=os.path.join(ROOT,"_backup_ref","Map")  # 临时: 从备份读
SRC="D:/unitystudy/project/泡泡弹射_backup_云朵漫享时光_20261207/Assets/Project Data/Game/Images/Map"
DST=os.path.join(ROOT,"Assets/Project Data/Game/Images/Map")
OUT=os.path.join(ROOT,"_cloud_tmp/gen/out/Map")

def recolor_map(name, variant):
    src=np.array(Image.open(os.path.join(SRC,name)).convert('RGB')).astype(np.int16)
    h,w=src.shape[:2]
    r,g,b=src[:,:,0],src[:,:,1],src[:,:,2]

    # 像素分类
    # 1) 黄色路径: R高 G中 B较低, 且接近 (247,205,146)
    is_path=(r>200)&(g>165)&(g<235)&(b>100)&(b<190)&((r-b)>50)
    # 2) 深紫背景: 暗色
    is_bg=(r<120)&(g<100)&(b<120)
    # 3) 相框: 浅灰白
    is_frame=(r>180)&(g>180)&(b>180)&(~is_path)

    # 新配色
    out=np.zeros((h,w,4),dtype=np.uint8)
    # 背景: 天蓝->奶白垂直渐变
    for y in range(h):
        t=y/(h-1)
        if variant==1:
            top,bot=C.SKY_LIGHT,C.CREAM       # c1 浅
        else:
            top,bot=C.SKY,C.SKY_PALE           # c2 稍深
        c=tuple(int(top[i]*(1-t)+bot[i]*t) for i in range(3))
        out[y,:,:3]=c
    out[:,:,3]=255

    # 路径: 淡金(保留原路径走向) + 白色内芯
    path_col=np.array([250,215,150],dtype=np.uint8)
    # 路径中心更亮
    out[is_path,:3]=path_col
    # 相框区域 -> 柔和云白(保留矩形形状)
    out[is_frame,:3]=np.array([255,253,244],dtype=np.uint8)

    img=Image.fromarray(out,'RGBA')
    # 加淡淡的云纹背景(不影响路径): 用极浅的云朵斑点
    random.seed(11+variant)
    cloudlayer=Image.new('RGBA',(w,h),(0,0,0,0))
    cd=ImageDraw.Draw(cloudlayer)
    for _ in range(10):
        x=random.randint(0,w);y=random.randint(0,h);rad=random.randint(int(w*0.08),int(w*0.18))
        cd.ellipse([x-rad,y-rad,x+rad,y+rad],fill=(255,255,255,28))
    cloudlayer=cloudlayer.filter(ImageFilter.GaussianBlur(18))
    img=Image.alpha_composite(img,cloudlayer)

    dst=os.path.join(DST,name)
    img.save(dst)
    os.makedirs(os.path.dirname(os.path.join(OUT,name)),exist_ok=True)
    img.save(os.path.join(OUT,name))
    print("  已修复",name,img.size,"路径像素",is_path.sum())

if __name__=='__main__':
    recolor_map('map_c1.png',1)
    recolor_map('map_c2.png',2)
    print("地图修复完成")
