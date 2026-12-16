import os
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
V = os.environ.get('GEN4_OW_DIR', '/tmp/g4ow_zip') + '/'

FPAL = [(115, 197, 164),
        (248, 208, 184), (216, 156, 116), (40, 52, 60), (120, 64, 64),   # 1-2 skin, 3 socks, 4 skin dark
        (108, 100, 102), (70, 62, 64), (44, 38, 40),                     # 5-7 hoodie / shorts
        (0, 0, 0),                                                        # 8 outline
        (184, 112, 80), (128, 80, 56), (96, 48, 40),                      # 9-11 hair
        (232, 232, 248), (214, 72, 72),                                   # 12 white, 13 red
        (200, 200, 216), (168, 160, 200)]                                 # 14-15 greys

HAT = [(232, 232, 248), (200, 200, 216), (168, 160, 200)]
PIG = [(120, 64, 64), (88, 32, 32)]
T9 = load_half(V + 'trchar009.png', (0, 1))
T9_CHIN = {0: 21, 1: 22, 2: 22, 3: 21}
K = {0: 16, 1: 15, 2: 15, 3: 15}

BASE = {(0, 0, 0): 8, (248, 208, 184): 1, (216, 152, 112): 2, (216, 160, 120): 2,
        (120, 64, 64): 4, (88, 32, 32): 11,
        (184, 112, 80): 9, (128, 80, 56): 10, (96, 48, 40): 11, (248, 96, 48): 9,
        (248, 104, 96): 5, (200, 56, 56): 6,
        (56, 96, 136): 7, (56, 64, 80): 8,
        (248, 216, 88): 5, (200, 152, 56): 6,
        (232, 232, 248): 12, (200, 200, 216): 14, (168, 160, 200): 15}

def t9_head(direction):
    f = cell(T9, 0, direction)
    f[T9_CHIN[direction]+1:] = 0
    return f

def head_cx(f, top):
    m = f[top:top+6, :, 3] > 0
    xs = np.where(m.any(0))[0]
    return (xs.min() + xs.max()) / 2

T9_TOP = {d: opaque_rows(cell(T9, 0, d)).min() for d in range(4)}
T9_CX = {d: head_cx(cell(T9, 0, d), T9_TOP[d]) for d in range(4)}

def drop_orphans(f, upto):
    out = f.copy(); H, W = f.shape[:2]
    for y in range(min(upto+1, H)):
        for x in range(W):
            if f[y, x, 3] and f[y, x, :3].sum() == 0:
                ok = False
                for dy, dx in ((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
                    yy, xx = y+dy, x+dx
                    if 0 <= yy < H and 0 <= xx < W and f[yy, xx, 3] and f[yy, xx, :3].sum() > 0:
                        ok = True; break
                if not ok: out[y, x] = 0
    return out

def regirl(frame, direction, keep=None):
    """Replace Lyra's hat + pigtails with the short messy bob of trchar009."""
    hatm = mask_of(frame, HAT)
    hatm[frame.shape[0]//2 + 4:] = False
    ys = np.where(hatm.any(1))[0]
    top = ys.min()
    hm = np.zeros_like(hatm); hm[top:top+6] = hatm[top:top+6]
    xs = np.where(hm.any(0))[0]; cx = (xs.min()+xs.max())/2
    chin = top + K[direction]
    head = t9_head(direction)
    dy = chin - T9_CHIN[direction]; dx = int(round(cx - T9_CX[direction]))
    hx = np.where(head[:, :, 3].any(0))[0]; hx0, hx1 = hx.min()+dx, hx.max()+dx
    out = frame.copy()
    out[:chin+1] = 0
    for y in range(chin+1, min(chin+6, frame.shape[0])):
        for x in range(frame.shape[1]):
            if (x < hx0+3 or x > hx1-3) and rgb(frame[y, x]) in PIG and frame[y, x, 3]:
                out[y, x] = 0
    if keep is not None:
        k = keep.copy(); k[chin+1:] = False
        out[k] = frame[k]
    out = paste(out, head, dx, dy)
    return drop_orphans(out, chin+6), chin

def recolor(f, chin, direction):
    """Lyra outfit -> black hoodie, black shorts, dark socks and sneakers."""
    out = np.zeros_like(f)
    rows = opaque_rows(f)
    bottom = rows.max()
    for y in range(f.shape[0]):
        for x in range(f.shape[1]):
            if not f[y, x, 3]: continue
            c = rgb(f[y, x])
            i = BASE[c]
            if y > chin:
                if y >= bottom - 1 and c in [(200, 56, 56), (248, 104, 96)]:
                    i = 7          # sneakers
                elif y >= bottom - 4 and c in HAT and y < bottom - 1:
                    i = 3          # socks
                elif y >= bottom - 1 and c in HAT:
                    i = 12         # white sneaker trim
                elif c in HAT:
                    i = 12 if (c == HAT[0] and direction == 0) else 5   # hoodie (white drawstrings in front)
            out[y, x] = FPAL[i] + (255,)
    return out

def girl_frame(f, direction, keep=None):
    g, chin = regirl(f, direction, keep)
    return recolor(g, chin, direction)

ROD = [(248, 104, 96), (200, 56, 56)]
def fish_keep(f):
    hatm = mask_of(f, HAT); hatm[f.shape[0]//2 + 4:] = False
    ys, xs = np.where(hatm)
    rod = mask_of(f, ROD)
    keep = np.zeros_like(rod)
    for y, x in zip(*np.where(rod)):
        if True:
            keep[y, x] = True
    # dark outline next to kept rod pixels
    dark = mask_of(f, [(0, 0, 0)])
    near = np.zeros_like(keep)
    near[1:] |= keep[:-1]; near[:-1] |= keep[1:]; near[:, 1:] |= keep[:, :-1]; near[:, :-1] |= keep[:, 1:]
    return keep | (dark & near & ~hatm)
