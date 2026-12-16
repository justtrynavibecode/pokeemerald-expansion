from PIL import Image
# Soul Gallery Gen 4 style boy palette (Brendan slots; 7 becomes dark green, 10 hat shade)
PAL=[(115,197,164),(255,218,186),(246,186,146),(214,138,106),(128,66,58),
     (70,88,148),(46,60,108),(36,112,64),(22,30,62),
     (226,232,242),(160,170,198),(80,172,92),(236,82,74),(170,44,52),(255,255,255),(30,30,42)]
KEY={'.':0,' ':0,'s':1,'S':2,'d':3,'b':4,'o':5,'O':6,'G':7,'N':8,'h':9,'H':10,'g':11,'r':12,'R':13,'w':14,'k':15}
W=H=32
def grid(): return [['.']*W for _ in range(H)]
def put(g,y,s,x0=0):
    for i,ch in enumerate(s):
        if ch!=' ': g[y][x0+i]=ch
def sym(g,y,left):
    assert len(left)==16,(y,left,len(left))
    for i,ch in enumerate(left):
        g[y][i]=ch; g[y][31-i]=ch
def flip(g): return [list(reversed(r)) for r in g]
def shift(g,dy):
    if dy>0: return [['.']*W]*dy+[r[:] for r in g[:-dy]]
    return [r[:] for r in g]
def idx(g): return [[KEY[c] for c in r] for r in g]
def sheet(frames,pal=PAL):
    im=Image.new('P',(W*len(frames),H)); im.putpalette([v for c in pal for v in c])
    px=im.load()
    for f,g in enumerate(frames):
        gi=idx(g)
        for y in range(H):
            for x in range(W): px[f*W+x,y]=gi[y][x]
    return im
def preview(frames,out,scale=8,bg=(132,200,112),pal=PAL):
    p=sheet(frames,pal); rgb=p.convert('RGB'); a=Image.new('RGB',p.size,bg)
    pp=p.load(); ap=a.load(); rp=rgb.load()
    for y in range(p.height):
        for x in range(p.width):
            if pp[x,y]: ap[x,y]=rp[x,y]
    a=a.resize((a.width*scale,a.height*scale),Image.NEAREST)
    a.save(out); return a
