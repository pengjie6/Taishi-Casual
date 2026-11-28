import os, shutil
NEW=r'D:/unitystudy/project/泡泡弹射/_art_new'
IMG=r'D:/unitystudy/project/泡泡弹射/Assets/Project Data/Game/Images'
n=0
for r,d,fs in os.walk(NEW):
    for f in fs:
        if not f.lower().endswith('.png'): continue
        src=os.path.join(r,f)
        rel=os.path.relpath(src,NEW).replace('\\','/')
        if rel.startswith('_'): continue
        if rel.startswith('Textures/'):
            dst=os.path.join('D:/unitystudy/project/泡泡弹射/Assets/Project Data/Game',rel)
        else:
            dst=os.path.join(IMG,rel)
        os.makedirs(os.path.dirname(dst),exist_ok=True)
        shutil.copy2(src,dst); n+=1
print('applied',n)
