# -*- coding: utf-8 -*-
"""
修复局内文字可读性:
把 UI Game.prefab 里浅色背景上的白色文字改为深蓝灰(带浅色描边底衬效果)
只改 m_fontColor / m_fontColor32 颜色值, 不改任何结构/引用
"""
import os, re

ROOT="D:/unitystudy/project/泡泡弹射"
PREFAB=os.path.join(ROOT,"Assets/Project Data/Game/Prefabs/UI/Canvas/UI Game.prefab")

# 目标文字 -> 新颜色 (RGB 0-1)
TARGETS={
    '漫游步数': (0.20, 0.38, 0.48),
    '云朵妙招': (0.20, 0.38, 0.48),
    '妙招不足': (0.85, 0.35, 0.40),
    '第 1 关':  (0.20, 0.38, 0.48),
}
# 数字类文字(步数25等)也改深色
NUMERIC=True

# 深蓝灰 text color -> rgba32
def to_rgba32(rgb,a=1.0):
    r=int(rgb[0]*255);g=int(rgb[1]*255);b=int(rgb[2]*255);aa=int(a*255)
    return (aa<<24)|(b<<16)|(g<<8)|r

def unesc(s):
    s=s.strip()
    if s.startswith('"') and s.endswith('"'):
        s=s[1:-1];s=re.sub(r'\\u([0-9a-fA-F]{4})',lambda m:chr(int(m.group(1),16)),s)
    return s

def main():
    raw=open(PREFAB,encoding='utf-8',errors='ignore').read()
    lines=raw.splitlines(keepends=True)
    changed=0

    # 找每个 m_text 所属组件块, 判断是否需要改色
    for i,line in enumerate(lines):
        if 'm_text:' not in line: continue
        txt=unesc(line.split('m_text:',1)[1])
        newcolor=None
        if txt in TARGETS:
            newcolor=TARGETS[txt]
        elif NUMERIC and re.fullmatch(r'\d+',txt) and len(txt)<=3:
            newcolor=(0.20,0.38,0.48)
        if not newcolor: continue

        # 在组件块内找 m_fontColor (向下找, 直到下一个 --- !u!)
        for j in range(i,min(len(lines),i+80)):
            if lines[j].startswith('--- !u!') and j>i: break
            if 'm_fontColor:' in lines[j] and lines[j].strip().startswith('m_fontColor:'):
                indent=lines[j][:len(lines[j])-len(lines[j].lstrip())]
                eol='\r\n' if lines[j].endswith('\r\n') else '\n'
                lines[j]=f"{indent}m_fontColor: {{r: {newcolor[0]}, g: {newcolor[1]}, b: {newcolor[2]}, a: 1}}{eol}"
                changed+=1
            if 'rgba:' in lines[j] and j>i:
                # 只改紧跟 m_fontColor32 的 rgba
                if 'm_fontColor32' in lines[j-1]:
                    indent=lines[j][:len(lines[j])-len(lines[j].lstrip())]
                    eol='\r\n' if lines[j].endswith('\r\n') else '\n'
                    lines[j]=f"{indent}rgba: {to_rgba32(newcolor)}{eol}"
            if 'm_fontColorGradient:' in lines[j]:
                break  # 渐变配置之后不再改
        print("  改色:",repr(txt),newcolor)

    if changed:
        open(PREFAB,'w',encoding='utf-8',newline='').write(''.join(lines))
    print("\n共修改 %d 处文字颜色"%changed)

if __name__=='__main__': main()
