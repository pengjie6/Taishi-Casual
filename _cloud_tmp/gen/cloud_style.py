# -*- coding: utf-8 -*-
"""
云朵漫享时光 - 核心美术样式库
配色: 天蓝 + 奶白 + 淡金
提供: 云朵绘制、软糖按钮、渐变面板、图标、文字描边等原语
所有函数返回 RGBA Image, 尺寸严格匹配输入
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import math, random
import numpy as np

# ============ 配色系统 ============
class C:
    SKY        = (126, 200, 227)   # 天蓝主色
    SKY_DEEP   = (74, 158, 196)    # 深天蓝
    SKY_LIGHT  = (176, 222, 238)   # 浅天蓝
    SKY_PALE   = (214, 238, 246)   # 极浅天蓝
    CREAM      = (255, 253, 244)   # 奶白
    CREAM_WARM = (255, 248, 226)   # 暖奶白
    GOLD       = (245, 205, 120)   # 淡金
    GOLD_LIGHT = (252, 230, 170)   # 浅金
    GOLD_DEEP  = (222, 172, 84)    # 深金
    BLUSH      = (255, 183, 190)   # 腮红粉
    MINT       = (168, 220, 200)   # 薄荷点缀
    LAVENDER   = (196, 190, 232)   # 淡紫点缀
    TEXT_DARK  = (74, 107, 124)    # 深蓝灰文字
    TEXT_GOLD  = (150, 100, 40)    # 金色文字
    WHITE      = (255, 255, 255)
    STROKE     = (255, 255, 255)   # 白色描边

FONT_PATH = "C:/Windows/Fonts/msyhbd.ttc"
FONT_REG  = "C:/Windows/Fonts/msyh.ttc"

def font(size, bold=True):
    try:
        return ImageFont.truetype(FONT_PATH if bold else FONT_REG, size)
    except Exception:
        return ImageFont.load_default()

# ============ 通用工具 ============
def clamp(v, lo=0, hi=255):
    return max(lo, min(hi, int(v)))

def lerp_color(c1, c2, t):
    return tuple(clamp(c1[i] + (c2[i]-c1[i])*t) for i in range(3))

def vgrad(size, top, bottom):
    """垂直线性渐变 RGBA"""
    w, h = size
    img = Image.new('RGBA', (1, h))
    px = img.load()
    if h == 1:
        px[0,0] = (*top, 255)
    else:
        for y in range(h):
            t = y/(h-1)
            px[0,y] = (*lerp_color(top, bottom, t), 255)
    return img.resize((w, h))

def radial(size, inner, outer, center=None):
    """径向渐变 RGBA (numpy 向量化)"""
    w, h = size
    cx, cy = center or (w/2, h/2)
    maxd = math.sqrt(max(cx, w-cx)**2 + max(cy, h-cy)**2) or 1
    xs = np.arange(w, dtype=np.float32)[None, :]
    ys = np.arange(h, dtype=np.float32)[:, None]
    d = np.sqrt((xs-cx)**2 + (ys-cy)**2) / maxd
    d = np.clip(d, 0, 1)
    arr = np.empty((h, w, 4), dtype=np.uint8)
    for i in range(3):
        arr[:,:,i] = np.clip(inner[i] + (outer[i]-inner[i])*d, 0, 255).astype(np.uint8)
    arr[:,:,3] = 255
    return Image.fromarray(arr, 'RGBA')

def rounded_mask(size, radius):
    """圆角矩形蒙版"""
    w, h = size
    m = Image.new('L', size, 0)
    d = ImageDraw.Draw(m)
    r = min(radius, w//2, h//2)
    d.rounded_rectangle([0,0,w-1,h-1], radius=r, fill=255)
    return m

def ellipse_mask(size, inset=0):
    w,h = size
    m = Image.new('L', size, 0)
    d = ImageDraw.Draw(m)
    d.ellipse([inset, inset, w-1-inset, h-1-inset], fill=255)
    return m

def apply_inner_shadow(img, mask, color=(0,0,0,40), blur=8):
    """给 img 在 mask 区域加内阴影 (高斯近似, 避免 MinFilter 大图卡顿)"""
    blur = max(2, min(blur, 24))
    # 用高斯模糊的蒙版差异近似内边缘
    blurred = mask.filter(ImageFilter.GaussianBlur(blur))
    edge = ImageChops.subtract(mask, blurred)
    edge = edge.point(lambda v: min(255, int(v*1.6)))
    layer = Image.new('RGBA', img.size, color)
    layer.putalpha(ImageChops.multiply(edge, layer.getchannel('A')))
    img.alpha_composite(layer)
    return img

def add_stroke(img, mask, color=(255,255,255,230), width=3):
    """沿蒙版边缘加描边(向外) - 高斯膨胀近似, 避免大核 MaxFilter 卡顿"""
    w = max(1, min(width, 12))
    grown = mask.filter(ImageFilter.MaxFilter(2*w+1)) if w <= 6 \
            else mask.filter(ImageFilter.GaussianBlur(w*0.8)).point(lambda v: 255 if v>90 else 0)
    edge = ImageChops.subtract(grown, mask)
    layer = Image.new('RGBA', img.size, color)
    layer.putalpha(ImageChops.multiply(edge, layer.getchannel('A')))
    img.alpha_composite(layer)
    return img

# ============ 云朵绘制 ============
def cloud_mask(size, bumps=None, bottom_flat=0.72):
    """
    生成云朵蒙版。bumps: [(cx,cy,r) 相对0-1]，默认经典云形
    bottom_flat: 底部平直位置比例
    """
    w, h = size
    m = Image.new('L', size, 0)
    d = ImageDraw.Draw(m)
    if bumps is None:
        bumps = [
            (0.28, 0.55, 0.24), (0.50, 0.42, 0.30),
            (0.72, 0.55, 0.23), (0.38, 0.66, 0.22), (0.63, 0.66, 0.22),
        ]
    for cx, cy, r in bumps:
        x, y = cx*w, cy*h
        rr = r*min(w,h)
        d.ellipse([x-rr, y-rr, x+rr, y+rr], fill=255)
    # 底部填充成平直
    d.rectangle([int(w*0.16), int(h*bottom_flat), int(w*0.84), h], fill=255)
    return m

def draw_cloud(size, top=(255,255,255), bottom=(176,222,238), face=None,
               bumps=None, bottom_flat=0.72, stroke=True, shadow=True):
    """
    画一朵云: 渐变填充 + 可选表情 + 描边 + 高光
    face: None / 'happy' / 'sleep' / 'wink' / 'wow' / 'sad'
    """
    w, h = size
    mask = cloud_mask(size, bumps, bottom_flat)
    grad = vgrad(size, top, bottom)
    img = Image.new('RGBA', size, (0,0,0,0))
    img.paste(grad, (0,0), mask)
    if shadow:
        apply_inner_shadow(img, mask, (74,158,196,55), max(2, min(w,h)//32))
    if stroke:
        add_stroke(img, mask, (255,255,255,235), max(2, min(w,h)//64))
    # 顶部高光
    hi = Image.new('L', size, 0)
    hd = ImageDraw.Draw(hi)
    hd.ellipse([w*0.3, h*0.28, w*0.62, h*0.5], fill=90)
    hi = hi.filter(ImageFilter.GaussianBlur(max(1,min(w,h)//20)))
    hi = ImageChops.multiply(hi, mask)
    hl = Image.new('RGBA', size, (255,255,255,0)); hl.putalpha(hi)
    img.alpha_composite(hl)
    if face:
        draw_face(img, face, w, h)
    return img

def draw_face(img, face, w, h):
    d = ImageDraw.Draw(img)
    ec = (74,107,124,255)   # 眼睛颜色
    ex1, ex2 = w*0.38, w*0.62
    ey = h*0.60
    er = max(2, int(min(w,h)*0.035))
    def eye(x):
        d.ellipse([x-er, ey-er, x+er, ey+er], fill=ec)
        d.ellipse([x-er*0.3, ey-er*0.5, x+er*0.1, ey-er*0.05], fill=(255,255,255,240))
    if face in ('happy','wink','wow'):
        eye(ex1)
        if face == 'wink':
            d.arc([ex2-er*1.4, ey-er*0.5, ex2+er*1.4, ey+er*1.0], 190, 350, fill=ec, width=max(1,er//2))
        else:
            eye(ex2)
    elif face == 'sleep':
        for x in (ex1, ex2):
            d.arc([x-er*1.4, ey-er, x+er*1.4, ey+er], 10, 170, fill=ec, width=max(1,er//2))
    elif face == 'sad':
        for x in (ex1, ex2):
            eye(x)
            d.arc([x-er*1.4, ey+er*0.5, x+er*1.4, ey+er*2], 190, 350, fill=ec, width=max(1,er//2))
    # 腮红
    br = max(2, int(min(w,h)*0.05))
    for x in (w*0.28, w*0.72):
        d.ellipse([x-br, ey+br*0.5, x+br, ey+br*1.6], fill=(*C.BLUSH, 130))
    # 嘴
    my = ey + er*1.8
    if face == 'wow':
        d.ellipse([w*0.47, my, w*0.53, my+er*1.6], fill=ec)
    elif face == 'sad':
        d.arc([w*0.44, my-er, w*0.56, my+er], 190, 350, fill=ec, width=max(1,er//2))
    else:
        d.arc([w*0.44, my-er*0.5, w*0.56, my+er], 10, 170, fill=ec, width=max(1,er//2))

# ============ 软糖按钮 ============
def gummy_button(size, color=C.SKY, color2=None, label=None, label_size=None, radius=None):
    """
    圆角软糖质感按钮: 渐变 + 高光 + 描边 + 内阴影
    color: 主色, color2: 底部色(默认自动加深)
    """
    w, h = size
    if color2 is None:
        color2 = tuple(clamp(c*0.82) for c in color)
    # 软糖按钮: 大圆角矩形(非椭圆), 圆角约短边的1/3
    r = radius or (min(w,h)//3)
    mask = rounded_mask(size, r)
    grad = vgrad(size, tuple(clamp(c*1.12) for c in color), color2)
    img = Image.new('RGBA', size, (0,0,0,0))
    img.paste(grad, (0,0), mask)
    # 顶部高光带
    hi = Image.new('L', size, 0)
    hd = ImageDraw.Draw(hi)
    hd.rounded_rectangle([w*0.06, h*0.06, w*0.94, h*0.50], radius=r//2, fill=110)
    hi = hi.filter(ImageFilter.GaussianBlur(max(1,h//14)))
    hi = ImageChops.multiply(hi, mask)
    hl = Image.new('RGBA', size, (255,255,255,0)); hl.putalpha(hi)
    img.alpha_composite(hl)
    apply_inner_shadow(img, mask, (0,0,0,35), max(2, h//16))
    add_stroke(img, mask, (255,255,255,235), max(2, min(w,h)//32))
    if label:
        d = ImageDraw.Draw(img)
        fs = label_size or max(10, int(h*0.42))
        f = font(fs)
        bb = d.textbbox((0,0), label, font=f)
        tw, th = bb[2]-bb[0], bb[3]-bb[1]
        x, y = (w-tw)//2 - bb[0], (h-th)//2 - bb[1]
        # 文字描边
        sw = max(1, fs//12)
        for dx in range(-sw, sw+1):
            for dy in range(-sw, sw+1):
                if dx*dx+dy*dy <= sw*sw:
                    d.text((x+dx,y+dy), label, font=f, fill=C.STROKE+(255,))
        d.text((x,y), label, font=f, fill=C.TEXT_DARK+(255,))
    return img

# ============ 面板 ============
def soft_panel(size, fill=(255,253,244,240), border=(255,255,255,240), radius=None, grad=True):
    """柔软圆角面板"""
    w, h = size
    r = radius or min(w,h)//5
    mask = rounded_mask(size, r)
    img = Image.new('RGBA', size, (0,0,0,0))
    if grad:
        g = vgrad(size, fill[:3], tuple(clamp(c*0.95) for c in fill[:3]))
        g.putalpha(mask)
        img.paste(g)
        img.putalpha(ImageChops.multiply(img.getchannel('A'), Image.new('L',size,fill[3])))
    else:
        layer = Image.new('RGBA', size, fill); layer.putalpha(mask)
        img = layer
    if border:
        add_stroke(img, mask, border, max(1, min(w,h)//64))
    return img

# ============ 几何棋子(云朵质感) ============
def polygon_bubble(size, sides, top, bottom, dot_color=None, outline=None):
    """
    保持原几何形状, 换云朵柔和质感
    sides: 3=三角 4=菱形 5=五边形 6=六边形 0=花朵
    """
    w, h = size
    cx, cy = w/2, h*0.48
    R = min(w,h)*0.42
    mask = Image.new('L', size, 0)
    d = ImageDraw.Draw(mask)
    if sides == 0:  # 花朵形(云朵团)
        bumps = [(0.5,0.32,0.20),(0.72,0.5,0.19),(0.5,0.62,0.20),(0.28,0.5,0.19)]
        for bx,by,br in bumps:
            x,y=bx*w,by*h; rr=br*min(w,h)
            d.ellipse([x-rr,y-rr,x+rr,y+rr],fill=255)
        d.ellipse([cx-R*0.6,cy-R*0.5,cx+R*0.6,cy+R*0.7],fill=255)
    else:
        pts = []
        start = -math.pi/2
        for i in range(sides):
            a = start + 2*math.pi*i/sides
            pts.append((cx + R*math.cos(a), cy + R*math.sin(a)))
        d.polygon(pts, fill=255)
    # 柔化
    mask = mask.filter(ImageFilter.GaussianBlur(max(0, min(w,h)//128)))
    grad = vgrad(size, top, bottom)
    img = Image.new('RGBA', size, (0,0,0,0))
    img.paste(grad, (0,0), mask)
    add_stroke(img, mask, outline or (255,255,255,230), max(2, min(w,h)//48))
    # 左上高光
    hi = Image.new('L', size, 0)
    hd = ImageDraw.Draw(hi)
    hd.ellipse([w*0.28, h*0.22, w*0.55, h*0.42], fill=100)
    hi = hi.filter(ImageFilter.GaussianBlur(max(1,min(w,h)//16)))
    hi = ImageChops.multiply(hi, mask)
    hl = Image.new('RGBA', size, (255,255,255,0)); hl.putalpha(hi)
    img.alpha_composite(hl)
    if dot_color:
        d2 = ImageDraw.Draw(img)
        dr = max(3, int(min(w,h)*0.075))
        d2.ellipse([cx-dr, cy-dr, cx+dr, cy+dr], fill=(*dot_color,255))
        d2.ellipse([cx-dr*0.4, cy-dr*0.5, cx-dr*0.1, cy-dr*0.2], fill=(255,255,255,180))
    return img

# ============ 图标 ============
def cloud_coin(size):
    """云朵金币: 淡金圆币 + 云纹"""
    w,h=size
    img = Image.new('RGBA', size, (0,0,0,0))
    m = ellipse_mask(size, max(1,int(min(w,h)*0.06)))
    g = radial(size, C.GOLD_LIGHT, C.GOLD_DEEP, (w*0.4,h*0.35))
    img.paste(g,(0,0),m)
    add_stroke(img,m,(255,255,255,240),max(1,min(w,h)//24))
    d=ImageDraw.Draw(img)
    # 云纹
    r=min(w,h)*0.13
    for cx,cy in [(w*0.42,h*0.5),(w*0.58,h*0.46),(w*0.5,h*0.6)]:
        d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(255,255,255,150))
    return img

def heart_icon(size, broken=False):
    w,h=size
    img=Image.new('RGBA',size,(0,0,0,0))
    m=Image.new('L',size,0); d=ImageDraw.Draw(m)
    # 心形
    pts=[]
    for i in range(101):
        t=math.pi*2*i/100
        x=16*math.sin(t)**3
        y=13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t)
        pts.append((w/2+x*w/40, h/2-y*h/40))
    d.polygon(pts,fill=255)
    g=vgrad(size,(255,205,210),(240,130,145))
    img.paste(g,(0,0),m)
    add_stroke(img,m,(255,255,255,220),max(1,min(w,h)//24))
    if broken:
        d2=ImageDraw.Draw(img)
        d2.line([(w*0.5,h*0.15),(w*0.42,h*0.45),(w*0.56,h*0.55),(w*0.48,h*0.9)],fill=(0,0,0,0),width=max(1,w//20))
        # 用透明切口
        cut=Image.new('L',size,0); cd=ImageDraw.Draw(cut)
        cd.line([(w*0.5,h*0.15),(w*0.42,h*0.45),(w*0.56,h*0.55),(w*0.48,h*0.9)],fill=255,width=max(2,w//16))
        img.putalpha(ImageChops.subtract(img.getchannel('A'),cut))
    return img

def star_icon(size, color=C.GOLD):
    w,h=size
    img=Image.new('RGBA',size,(0,0,0,0))
    m=Image.new('L',size,0); d=ImageDraw.Draw(m)
    pts=[]
    for i in range(10):
        a=-math.pi/2+math.pi*i/5
        r=(min(w,h)*0.44) if i%2==0 else (min(w,h)*0.19)
        pts.append((w/2+r*math.cos(a),h/2+r*math.sin(a)))
    d.polygon(pts,fill=255)
    g=vgrad(size,tuple(clamp(c*1.1) for c in color),tuple(clamp(c*0.85) for c in color))
    img.paste(g,(0,0),m)
    add_stroke(img,m,(255,255,255,230),max(1,min(w,h)//24))
    return img

# ============ 色彩重映射(保护结构) ============
def remap_palette(img, mode='sky'):
    """
    保留原图形状与alpha, 只把颜色映射到新主题
    mode: sky / gold / cream / mint
    """
    img = img.convert('RGBA')
    r,g,b,a = img.split()
    # 用亮度做映射
    lum = Image.new('L', img.size)
    lum.paste(r)
    # 计算灰度
    gray = Image.merge('RGB',(r,g,b)).convert('L')
    schemes = {
        'sky':   ((74,158,196),(176,222,238),(255,253,244)),   # 深->中->浅
        'gold':  ((222,172,84),(245,205,120),(255,248,226)),
        'cream': ((196,190,164),(240,232,210),(255,253,244)),
        'mint':  ((110,180,158),(168,220,200),(235,248,242)),
    }
    c0,c1,c2 = schemes[mode]
    lut = []
    for i in range(256):
        t=i/255
        if t<0.5: c=lerp_color(c0,c1,t*2)
        else: c=lerp_color(c1,c2,(t-0.5)*2)
        lut.append((*c,255))
    lutarr = np.array(lut, dtype=np.uint8)   # 256x4
    grayarr = np.array(gray, dtype=np.uint8)
    rgb = lutarr[grayarr]                     # HxWx4
    out = Image.fromarray(rgb, 'RGBA')
    out.putalpha(a)
    return out

print("cloud_style 加载成功")
