# -*- coding: utf-8 -*-
"""
文本内容替换 (只改显示文本, 不改代码逻辑/结构)
1) prefab/unity/asset 中的 m_text / m_Text 字段 (Unicode转义), 保留 CRLF
2) .cs 中的显示文本常量
3) project.config.json 游戏名
用法: python3 replace_text.py [--apply]   不带 --apply 为预览模式
"""
import os, re, sys

ROOT="D:/unitystudy/project/泡泡弹射"
APPLY='--apply' in sys.argv

# ============ 文案映射表 ============
TEXT_MAP={
    '乐捏趣玩闯关':'云朵漫享时光',
    '开始闯关':'开始漫游',
    '目标':'心愿',
    '先不要':'下次吧',
    '关卡':'云程',
    '已完成':'已抵达',
    '继续':'继续漫游',
    '领取 x3':'领取 x3',
    '看广告领奖励':'看好景领云币',
    '黏黏累啦！':'云朵飘累啦！',
    '泡泡垒啦！':'云朵堆好啦！',
    '再试一次':'再飘一次',
    '道具提示':'云朵妙招',
    '重新开始':'重新漫游',
    '生成冰球':'凝出云团',
    '道具不足':'妙招不足',
    '尺寸':'云朵大小',
    '步数':'漫游步数',
    '购买':'兑换',
    '隐藏':'收起',
    '额外获得 5 步！':'额外获得 5 步云路！',
    '新手黏土包':'新手云绒包',
    '黏土礼盒':'云绒礼盒',
    '连击 X{0}！':'云涌 X{0}！',
    '连击 x5！':'云涌 x5！',
    '正在攀爬黏土…':'正在编织云朵…',
    '添加金币':'添加云币',
    '看广告获得奖励':'看好景获得云币',
    '确认':'好的',
    '进入侧边栏':'进入云朵乐园',
    '前往侧边栏':'前往云朵乐园',
    '侧边栏':'云朵乐园',
    '1，点击抖音主界面侧边栏图标':'1，点击抖音主界面云朵图标',
    '2，点击同款小游戏进入':'2，点击同款小游戏进入云端',
    '退出关卡？':'离开云程？',
    '你会失去一条生命！':'会失去一片云羽哦！',
    '退出':'离开',
    '获取更多生命！':'获取更多云羽！',
    '下一条生命：':'下一片云羽：',
    '补充':'补充',
    '道具文本':'妙招说明',
    '已激活':'已生效',
    '道具礼包':'云朵妙招包',
    '新手礼包':'新手云礼包',
    '网络错误，请稍后重试':'云端开小差了，稍后再试',
    '提示':'云朵提示',
    '商店':'云朵小铺',
}

# C# 显示文本映射 (只替换字符串字面量)
CS_MAP={
    '"第 " + (levelId + 1) + " 关"':'"云程 " + (levelId + 1) + " · 晨风"',
    '"第 {0} 关"':'"云程 {0} · 晨风"',
    '"第 " + (level + 1) + " 关"':'"云程 " + (level + 1) + " · 晨风"',
    '"第 " + level + 1 + " 关"':'"云程 " + (level + 1) + " · 晨风"',
    '"第 " + level + " 关"':'"云程 " + level + " · 晨风"',
}
for k,v in TEXT_MAP.items():
    CS_MAP['"'+k+'"']='"'+v+'"'

def esc(s):
    out=[]
    for ch in s:
        o=ord(ch)
        if o<128 and ch not in '"\n\\': out.append(ch)
        elif ch=='\n': out.append('\\n')
        elif ch=='"': out.append('\\"')
        else: out.append('\\u%04X'%o)
    return '"'+''.join(out)+'"'

def unesc(s):
    s=s.strip()
    if not (s.startswith('"') and s.endswith('"')): return s
    s=s[1:-1]
    s=re.sub(r'\\u([0-9a-fA-F]{4})',lambda m:chr(int(m.group(1),16)),s)
    return s.replace('\\n','\n').replace('\\"','"')

def replace_unity_text(path):
    raw=open(path,encoding='utf-8',errors='ignore').read()
    lines=raw.splitlines(keepends=True)
    changed=0; logs=[]
    for i,line in enumerate(lines):
        content=line.rstrip('\r\n'); eol=line[len(content):]
        m=re.match(r'^(\s*)(m_text|m_Text|comboText):\s*(.*)$',content)
        if not m: continue
        indent,key,val=m.groups()
        txt=unesc(val)
        new=TEXT_MAP.get(txt)
        if new and new!=txt:
            lines[i]=indent+key+': '+esc(new)+eol
            changed+=1; logs.append("    %s -> %s"%(txt,new))
    if changed and APPLY:
        open(path,'w',encoding='utf-8',newline='').write(''.join(lines))
    for l in logs: print(l)
    return changed

def replace_cs(path):
    raw=open(path,encoding='utf-8',errors='ignore').read()
    orig=raw
    for old,new in CS_MAP.items():
        raw=raw.replace(old,new)
    if raw!=orig:
        if APPLY: open(path,'w',encoding='utf-8',newline='').write(raw)
        return 1
    return 0

if __name__=='__main__':
    print("模式:", "应用修改" if APPLY else "预览(不写入)")
    total=0
    print("\n=== prefab/unity/asset 文本 ===")
    for root,dirs,files in os.walk(os.path.join(ROOT,'Assets')):
        for f in files:
            if f.endswith(('.prefab','.unity','.asset')):
                p=os.path.join(root,f)
                c=replace_unity_text(p)
                if c: print("  [%s] %d处"%(f,c)); total+=c
    print("\n=== C# 显示文本 ===")
    csroot=os.path.join(ROOT,'Assets/Project Data/Game/Scripts')
    for root,dirs,files in os.walk(csroot):
        for f in files:
            if f.endswith('.cs'):
                p=os.path.join(root,f)
                c=replace_cs(p)
                if c: print("  [%s] 已更新"%f); total+=c
    print("\n总计 %d 处"%total)
    if not APPLY: print("(预览模式, 未写入。加 --apply 执行)")
