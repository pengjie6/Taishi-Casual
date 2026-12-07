# -*- coding: utf-8 -*-
"""
用 Pollinations.ai 免费接口生成核心插画(后台排队, 每45秒1张)
生成后去除右下角 pollinations.ai 水印, 抠出透明背景
"""
import os, sys, time, urllib.request, urllib.parse, json
from PIL import Image, ImageDraw, ImageFilter, ImageChops

ROOT="D:/unitystudy/project/泡泡弹射"
OUT=os.path.join(ROOT,"_cloud_tmp/gen/ai")
os.makedirs(OUT,exist_ok=True)

# 核心插画 prompt (云朵主题, 纯白背景便于抠图)
TASKS=[
 ("hero_cloud", "A cute kawaii smiling little cloud character with big sparkling eyes and rosy cheeks, soft sky blue and cream white gradient body, tiny golden star accessories, flat vector game mascot illustration, isolated on pure white background, centered, no text, no shadow", 512, 512),
 ("logo_bg", "Dreamy cloudland landscape, fluffy white clouds floating in pastel sky blue gradient with soft golden sunlight, kawaii game background scenery, no characters, no text, wide composition", 768, 512),
 ("level_morning", "Morning sky theme game background, fresh sky blue gradient with soft cream white clouds and golden sunrise glow, pastel kawaii illustration, no text, no characters", 720, 1280),
 ("level_sunset", "Sunset sky theme game background, warm golden and peach gradient clouds, dreamy pastel illustration, no text, no characters", 720, 1280),
]

def remove_watermark(img):
    """去除右下角 pollinations.ai 水印: 用周围像素修补"""
    w,h=img.size
    # 水印约在右下角, 宽约35%, 高约8%
    rw=int(w*0.36); rh=int(h*0.10)
    box=(w-rw,h-rh,w,h)
    # 采样水印上方的背景区域, 缩放填充
    src=img.crop((w-rw,h-rh*3,w,h-rh))
    src=src.resize((rw,rh))
    img.paste(src,(w-rw,h-rh))
    return img

def make_transparent(img):
    """纯白背景 -> 透明 (保留云朵主体)"""
    img=img.convert('RGBA')
    import numpy as np
    a=np.array(img)
    rgb=a[:,:,:3].astype(int)
    # 白色度: 越接近255越透明
    whiteness=rgb.min(axis=2)
    alpha=np.clip((255-whiteness)*3,0,255).astype(np.uint8)
    a[:,:,3]=np.minimum(a[:,:,3],alpha)
    return Image.fromarray(a,'RGBA')

def fetch(prompt,w,h,seed):
    enc=urllib.parse.quote(prompt)
    url=f"https://image.pollinations.ai/prompt/{enc}?width={w}&height={h}&seed={seed}&nologo=true"
    for attempt in range(4):
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
            with urllib.request.urlopen(req,timeout=120) as r:
                data=r.read()
            open(os.path.join(OUT,'_raw.jpg'),'wb').write(data)
            return Image.open(os.path.join(OUT,'_raw.jpg')).convert('RGB')
        except Exception as e:
            print("  尝试%d失败: %s"%(attempt+1,str(e)[:80]),flush=True)
            time.sleep(48)
    return None

if __name__=='__main__':
    for i,(name,prompt,w,h) in enumerate(TASKS):
        print("[%d/%d] 生成 %s ..."%(i+1,len(TASKS),name),flush=True)
        img=fetch(prompt,w,h,seed=100+i)
        if img is None:
            print("  失败, 跳过",flush=True); continue
        img=remove_watermark(img)
        img.save(os.path.join(OUT,name+'_nowm.jpg'))
        if 'hero' in name:
            img=make_transparent(img)
            img.save(os.path.join(OUT,name+'.png'))
        else:
            img.save(os.path.join(OUT,name+'.jpg'))
        print("  完成",name,flush=True)
        if i<len(TASKS)-1:
            time.sleep(48)
    print("全部完成",flush=True)
