import numpy as np
from PIL import Image
def neighbors(lab,y,x):
    H,W=lab.shape
    return [lab[y+dy,x+dx] for dy in (-1,0,1) for dx in (-1,0,1) if (dy or dx) and 0<=y+dy<H and 0<=x+dx<W]
def cleanup(lab, outline, keep_inner=(), passes=2):
    lab=lab.copy(); H,W=lab.shape
    # drop specks
    for _ in range(2):
        new=lab.copy()
        for y in range(H):
            for x in range(W):
                if lab[y,x] and sum(1 for n in neighbors(lab,y,x) if n)<=1: new[y,x]=0
        lab=new
    # fill pinholes
    new=lab.copy()
    for y in range(H):
        for x in range(W):
            if not lab[y,x]:
                n=neighbors(lab,y,x)
                if sum(1 for v in n if v)>=7:
                    vals=[v for v in n if v]; new[y,x]=max(set(vals),key=vals.count)
    lab=new
    # majority filter for isolated pixels
    for _ in range(passes):
        new=lab.copy()
        for y in range(H):
            for x in range(W):
                v=lab[y,x]
                if not v or v==outline: continue
                n=[q for q in neighbors(lab,y,x) if q]
                if len(n)<6: continue
                same=n.count(v)
                if same==0:
                    best=max(set(n),key=n.count)
                    if n.count(best)>=4 and best!=0: new[y,x]=best
        lab=new
    # silhouette outline
    new=lab.copy()
    for y in range(H):
        for x in range(W):
            if lab[y,x] and lab[y,x] not in keep_inner:
                for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
                    yy,xx=y+dy,x+dx
                    if not(0<=yy<H and 0<=xx<W) or lab[yy,xx]==0:
                        new[y,x]=outline; break
    return new
def render(lab, pal, scale=10, bg=(255,0,255)):
    out=np.zeros(lab.shape+(3,),np.uint8); out[:]=bg
    for i in range(1,len(pal)): out[lab==i]=pal[i]
    im=Image.fromarray(out); return im.resize((im.width*scale,im.height*scale),Image.NEAREST)
