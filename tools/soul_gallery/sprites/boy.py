import os,sys,copy; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *

def symrows(d):
    out={}
    for y,s in d.items():
        assert len(s)==16,(y,s)
        out[y]=s+s[::-1]
    return out
def full(d):
    for y,s in d.items(): assert len(s)==32,(y,len(s),s)
    return d

# ---------- heads (rows 0-16) ----------
def head_front():
    R=symrows({
     1:"............kkkk",
     2:"..........kkwwww",
     3:".........kwwwwhh",
     4:"........kwwhhhhh",
     5:".......kwwhhhhhh",
     6:"......kwwhhhhhhh",
     7:"......kwhhhhhhhh",
     8:"......kHhhhhhhhh",
     9:"......kggggggggg",
    10:"......kGGGGGGGGG",
    11:"......kNNNNNNNNN",
    12:"......kNNNsNNsNs",
    13:".......kNssskkss",
    14:".......kbssskkss",
    15:".......kbSssssss",
    16:"........kkbdSSSS",
    })
    g={y:list(s) for y,s in R.items()}
    g[0]=list('.'*32)
    # tuft
    for (y,x,c) in [(0,19,'k'),(0,20,'k'),(1,18,'w'),(1,19,'h'),(1,20,'h'),(1,21,'k')]: g[y][x]=c
    # right side shading
    for y in range(2,9):
        xs=[x for x in range(16,31) if g[y][x] in 'hw']
        for x in xs: 
            if g[y][x]=='w': g[y][x]='h'
        for x in xs[-3:]: g[y][x]='H'
    for x in range(16,26):
        if g[8][x]=='h': g[8][x]='H'
    for (y,x) in [(3,13),(4,12),(5,12),(3,18),(4,19),(5,19),(6,20)]: g[y][x]='H'
    g[9][8]='w'; g[9][9]='w'
    # eyes: keep the shine on the same side for both eyes
    # cheeks
    g[15][10]='S'; g[15][21]='d'
    for y in (15,16):
        for x in range(18,24):
            if g[y][x]=='s': g[y][x]='S'
    return g

def head_back():
    R=symrows({
     1:"............kkkk",
     2:"..........kkwwww",
     3:".........kwwwwhh",
     4:"........kwwhhhhh",
     5:".......kwwhhhhhh",
     6:"......kwwhhhhhhh",
     7:"......kwhhhhhhhh",
     8:"......kHhhhhhhhh",
     9:"......kggggggggg",
    10:"......kGGGGGGGGG",
    11:"......kNNNNNNNNN",
    12:"......kNNONNNNON",
    13:".......kNONNNNON",
    14:".......kNNNNNNNN",
    15:"........kNNNNNNN",
    16:".........kkNNNdd",
    })
    g={y:list(s) for y,s in R.items()}
    g[0]=list('.'*32)
    for (y,x,c) in [(0,19,'k'),(0,20,'k'),(1,18,'w'),(1,19,'h'),(1,20,'h'),(1,21,'k')]: g[y][x]=c
    for y in range(2,9):
        xs=[x for x in range(16,31) if g[y][x] in 'hw']
        for x in xs:
            if g[y][x]=='w': g[y][x]='h'
        for x in xs[-3:]: g[y][x]='H'
    for x in range(16,26):
        if g[8][x]=='h': g[8][x]='H'
    for (y,x) in [(3,13),(4,12),(5,12),(3,18),(4,19),(5,19),(6,20),(4,15),(5,16)]: g[y][x]='H'
    g[9][8]='w'; g[9][9]='w'
    # hair strands lean right on the right half
    for y in (12,13):
        for x in range(16,26):
            if g[y][x]=='O': g[y][x]='N'
    g[12][21]='O'; g[13][20]='O'; g[12][17]='O'; g[13][17]='O'
    return g

def head_side():
    R=full({
     0:"....................kk..........",
     1:"............kkkkkkkkwhk.........",
     2:"..........kkwwwwwwhhhhk.........",
     3:".........kwwwwhhhhhhhHHk........",
     4:"........kwwhhhHhhhhhhhHk........",
     5:".......kwwhhhhhHhhhhhhHHk.......",
     6:"......kwwhhhhhhhHhhhhhhHk.......",
     7:"......kwhhhhhhhhhhhhhhHHk.......",
     8:"......kHhhhhhhhhhhhhhHHHk.......",
     9:"......kwwgggggggggggggggk.......",
    10:"......kGGGGGGGGGGGGGGGGGk.......",
    11:"......kNNNNNNNNNNNNNNNNNk.......",
    12:"......kNsNNsNNNNNNNNNNNNk.......",
    13:"......bssssssbSNNNONNNNk........",
    14:"......bskksssbSNNNNONNNk........",
    15:"......bskksssSbNNNNNNNk.........",
    16:".......bbdSSSSdkkNNNkk..........",
    })
    return {y:list(s) for y,s in R.items()}

# ---------- bodies (rows 17-26) ----------
def body_front(pose='stand'):
    base={
    17:"..........kkrrOo",
    18:".........krrrOoo",
    19:"........kbkrROoo",
    20:"........bsbkOooo",
    21:"........bdbkNNNN",
    22:"..........kOOOOO",
    23:"..........kOOOOk",
    24:"..........kNNNk.",
    25:"..........kRrrk.",
    26:"..........kkkkk.",
    }
    g={y:list(s+s[::-1]) for y,s in base.items()}
    for y in range(17,24):
        for x in range(16,23):
            if g[y][x]=='o': g[y][x]='O'
    for y in (18,19,20): g[y][15]='h'
    return g

def body_back():
    base={
    17:"..........kkrrkG",
    18:".........krrrkGg",
    19:"........kbkrRkgg",
    20:"........bsbkOkgg",
    21:"........bdbkNkGG",
    22:"..........kOOkkk",
    23:"..........kOOOOk",
    24:"..........kNNNk.",
    25:"..........kRRRk.",
    26:"..........kkkkk.",
    }
    g={y:list(s+s[::-1]) for y,s in base.items()}
    for y in range(17,23):
        for x in range(16,23):
            if g[y][x]=='g' and x>=18: g[y][x]='G'
    g[18][14]='w'
    return g

def body_side():
    R=full({
    17:".........kkoOOOOkkGggk..........",
    18:"........kooooOOOkGgggGk.........",
    19:"........kooRRrOOkGgggGk.........",
    20:"........koobsbOOkGgggGk.........",
    21:".........kkbdbNNkGGGGk..........",
    22:"..........kOOOOOOkkkk...........",
    23:"..........kOOOOOOk..............",
    24:"..........kNNNkNNk..............",
    25:"..........kRrrkRRk..............",
    26:"..........kkkkkkkk..............",
    })
    return {y:list(s) for y,s in R.items()}

def compose(head, body, y0=4):
    g=grid()
    for y,row in head.items():
        for x,c in enumerate(row):
            if c!='.': g[y0+y][x]=c
    for y,row in body.items():
        for x,c in enumerate(row):
            if c!='.': g[y0+y][x]=c
    return g

# ---------- walking poses ----------
def legs_front(g, step, back=False):
    """step: 0 stand, 1 viewer-left leg forward, 2 viewer-right leg forward"""
    shoe='RRR' if back else 'Rrr'
    for y in (23,24,25,26): g[y]=list('.'*32)
    L=[ "kOOOO", "kNNNk", "k%sk"%shoe, "kkkkk" ]
    Rl=[ "OOOOk", "kNNNk", "k%sk"%shoe, "kkkkk" ]
    def leg(x0, rows, top, part):
        for i,s in enumerate(part):
            y=top+i
            if y>26: break
            for j,c in enumerate(s):
                if c!='.': g[y][x0+j]=c
    lt = 23; rt = 23
    if step==1: rt=22   # right leg lifted (it is further back)
    if step==2: lt=22
    leg(10,L,lt,L) if False else None
    # left leg
    for i,s in enumerate(L):
        y=lt+i
        if y<=26:
            for j,c in enumerate(s): g[y][10+j]=c
    for i,s in enumerate(Rl):
        y=rt+i
        if y<=26:
            for j,c in enumerate(s): g[y][17+j]=c
    # crotch line
    g[23][15]='k'; g[23][16]='k'
    if step==1:
        # lifted leg: trim its bottom so the foot looks raised
        pass
    return g

def body_front_pose(step):
    g=body_front(); legs_front(g, step)
    # arm swing: the arm opposite the forward leg comes forward (lower hand)
    return g

def body_back_pose(step):
    g=body_back(); legs_front(g, step, back=True)
    return g

def body_side_pose(step):
    """step 0 stand, 1 stride with near leg forward, 2 stride with far leg forward"""
    if step==0: return body_side()
    if step==1:
        R=full({
        17:".........kkoOOOOkkGggk..........",
        18:"........kooooOOOkGgggGk.........",
        19:".......kRRooOOOOkGgggGk.........",
        20:".......kbsbOOOOOkGgggGk.........",
        21:"........kkbNNNNNkGGGGk..........",
        22:"..........kOOOOOOkkkk...........",
        23:".........kOOOkOOOk..............",
        24:"........kNNNk.kNNNk.............",
        25:".......kRrrk...kRRk.............",
        26:".......kkkk....kkkk.............",
        })
    else:
        R=full({
        17:".........kkoOOOOkkGggk..........",
        18:"........kooooOOOkGgggGk.........",
        19:"........kooORRkOkGgggGk.........",
        20:"........kooOkbsbkGgggGk.........",
        21:".........kkNNkkkkGGGGk..........",
        22:"..........kOOOOOOkkkk...........",
        23:".........kNNNkOOOk..............",
        24:"........kNNNk.kOOOk.............",
        25:".......kRRRk...kRrrk............",
        26:".......kkkk.....kkkk............",
        })
    return {y:list(s) for y,s in R.items()}

def walk_frames():
    hf,hb,hs=head_front(),head_back(),head_side()
    f=[]
    f.append(compose(hf,body_front_pose(0)))         # 0 down
    f.append(compose(hb,body_back_pose(0)))          # 1 up
    f.append(compose(hs,body_side_pose(0)))          # 2 left
    f.append(compose(hf,body_front_pose(1),y0=5))    # 3 down step
    f.append(compose(hf,body_front_pose(2),y0=5))    # 4 down step
    f.append(compose(hb,body_back_pose(1),y0=5))     # 5 up step
    f.append(compose(hb,body_back_pose(2),y0=5))     # 6 up step
    f.append(compose(hs,body_side_pose(1),y0=5))     # 7 left step
    f.append(compose(hs,body_side_pose(2),y0=5))     # 8 left step
    return f
