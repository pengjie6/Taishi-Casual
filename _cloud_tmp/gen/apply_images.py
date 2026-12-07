# -*- coding: utf-8 -*-
"""
将生成的图片覆盖到项目原路径 (保持文件名和 .meta 不变, 引用零风险)
- 只覆盖 _cloud_tmp/gen/out/ 中存在的图片
- 保留原图的 .meta 文件不动
- 记录每一步到日志
"""
import os, sys, shutil
from PIL import Image

ROOT="D:/unitystudy/project/泡泡弹射"
IMG=os.path.join(ROOT,"Assets/Project Data/Game/Images")
TEX=os.path.join(ROOT,"Assets/Project Data/Game/Textures")
AD =os.path.join(ROOT,"Assets/AdSDK/AdSDK/Resources")
OUT=os.path.join(ROOT,"_cloud_tmp/gen/out")

def find_target(rel):
    """根据相对路径找到项目中的原文件"""
    candidates=[
        os.path.join(IMG,rel),
        os.path.join(TEX,rel),
    ]
    parts=rel.split(os.sep)
    if parts and parts[0]=='ADSDK':
        candidates.insert(0,os.path.join(AD,os.sep.join(parts[1:])))
    for c in candidates:
        if os.path.exists(c): return c
    return None

def main():
    total=0; ok=0; skip=[]
    for root,dirs,files in os.walk(OUT):
        for f in files:
            if not f.endswith('.png'): continue
            total+=1
            src=os.path.join(root,f)
            rel=os.path.relpath(src,OUT)
            target=find_target(rel)
            if not target:
                skip.append(rel); continue
            # 校验图片有效
            try:
                im=Image.open(src); im.verify()
            except Exception as e:
                print("  无效图片跳过:",rel,str(e)[:30]); continue
            # 校验尺寸与原图一致
            orig=Image.open(target)
            new=Image.open(src)
            if orig.size!=new.size:
                print("  尺寸不符!",rel,orig.size,"vs",new.size)
                # 强制缩放到原尺寸
                new=new.resize(orig.size)
                new.save(src)
            shutil.copy2(src,target)
            ok+=1
            print("  OK",rel)
    print("\n完成: %d/%d 覆盖成功"%(ok,total))
    if skip:
        print("未找到目标(跳过) %d 个:"%len(skip))
        for s in skip: print("   ",s)

if __name__=='__main__': main()
