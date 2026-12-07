import os
g2p={}
for root,dirs,files in os.walk('Assets'):
    for f in files:
        mf=os.path.join(root,f+'.meta')
        if os.path.exists(mf):
            try:
                for line in open(mf,encoding='utf-8',errors='ignore'):
                    if line.startswith('guid:'):
                        g2p[line.split(':',1)[1].strip()]=f
                        break
            except: pass
print("guid映射数:",len(g2p))
p='Assets/Project Data/Game/Prefabs/ComboText.prefab'
seen=[]
for line in open(p,encoding='utf-8',errors='ignore'):
    if 'guid:' in line:
        idx=line.find('guid:')
        g=line[idx+5:].strip().split(',')[0].strip()
        if g in g2p and g not in seen:
            seen.append(g)
print("ComboText 引用的资源:")
for g in seen:
    print("  ",g2p[g])
