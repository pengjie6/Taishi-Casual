p='Assets/Project Data/Game/Prefabs/UI/Canvas/UI Game.prefab'
lines=open(p,encoding='utf-8',errors='ignore').read().split('\n')

def block_start(fid, cls):
    for i,l in enumerate(lines):
        if l.startswith('--- !u!%s &%s'%(cls,fid)):
            return i
    return None

def find_value(start, key, span=45):
    for j in range(start, min(start+span,len(lines))):
        if key in lines[j]:
            return lines[j].split(key)[1].strip().lstrip(':').strip()
    return None

def go_name(gofid):
    i=block_start(gofid,'1')
    if i is None: return '未知'
    return find_value(i,'m_Name:') or '?'

def parent_of(rtfid):
    i=block_start(rtfid,'224')
    if i is None: return None
    v=find_value(i,'m_Father:')
    if not v: return None
    return v.split('fileID:')[1].strip().rstrip('}').strip()

cur='575565981728345600'  # Text Backlight GameObject
# 找它的 RectTransform
rt=None
for i,l in enumerate(lines):
    if l.startswith('--- !u!224 &') and 'm_GameObject: {fileID: %s}'%cur in '\n'.join(lines[i:i+8]):
        rt=l.split('&')[1].strip(); break
print("Text Backlight RT:",rt,"name:",go_name(cur))
seen=0
while rt and seen<8:
    i=block_start(rt,'224')
    if i is None: break
    gof=find_value(i,'m_GameObject:').split('fileID:')[1].strip().rstrip('}')
    nm=go_name(gof)
    sz=find_value(i,'m_SizeDelta:')
    ap=find_value(i,'m_AnchoredPosition:')
    amin=find_value(i,'m_AnchorMin:')
    print("  [%d] %-26s sizeDelta=%s pos=%s anchorMin=%s"%(seen,nm,sz,ap,amin))
    par=parent_of(rt)
    if not par: break
    rt=par; seen+=1
