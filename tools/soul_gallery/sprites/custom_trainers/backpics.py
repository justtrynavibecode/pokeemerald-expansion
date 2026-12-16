import os
# Repaint Emerald's Brendan/May back pics (4 frames: idle, wind-up, throw, after)
# as the Soul Gallery trainers, using the battle-picture palettes.
import sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from collections import deque

BASE = 'b54616f9'   # vanilla expansion commit that still has Emerald's back pics

def frames_of(root, path):
    import io, subprocess
    raw = subprocess.run(['git', '-C', root, 'show', '%s:%s' % (BASE, path)], check=True, capture_output=True).stdout
    a = np.array(Image.open(io.BytesIO(raw)))
    return [a[i*64:(i+1)*64].copy() for i in range(4)]

def component(mask, seed):
    out = np.zeros_like(mask); q = deque([seed])
    if not mask[seed]: return out
    out[seed] = True
    while q:
        y, x = q.popleft()
        for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
            yy, xx = y+dy, x+dx
            if 0 <= yy < 64 and 0 <= xx < 64 and mask[yy, xx] and not out[yy, xx]:
                out[yy, xx] = True; q.append((yy, xx))
    return out

def reoutline(f, erased):
    """Pixels left next to an erased area become outline, so the cut edge stays closed."""
    out = f.copy()
    for y in range(64):
        for x in range(64):
            if f[y, x] == 0: continue
            for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
                yy, xx = y+dy, x+dx
                if 0 <= yy < 64 and 0 <= xx < 64 and erased[yy, xx]:
                    out[y, x] = 8; break
    return out

# ---------------- boy ----------------
# Brendan: 1-4 skin, 5-8 navy, 9/14 white hat, 10/11 green, 12/13 red, 15 black
B_NECK = [38, 40, 42, 40]                       # rows below which we are on the body
B_HEADX = [(0, 64), (17, 64), (0, 46), (0, 64)] # x-range of the head area
B_COLLAR = [(22, 44, 40, 50), (22, 44, 40, 50), (30, 44, 40, 64), (22, 46, 40, 50)]

def boy_frame(f, i):
    out = np.zeros_like(f)
    hx0, hx1 = B_HEADX[i]
    green = np.isin(f, [10, 11])
    head = np.zeros_like(green); head[:B_NECK[i], hx0:hx1] = True
    gy = np.where((green & head).any(1))[0]
    g_bot = gy.max()
    cx0, cx1, cy0, cy1 = B_COLLAR[i]
    for y in range(64):
        for x in range(64):
            v = f[y, x]
            if v == 0: continue
            inhead = head[y, x]
            if v in (1, 2, 3, 4): n = v
            elif v == 15: n = 8
            elif inhead:
                if v in (14,): n = 9
                elif v == 9: n = 10
                elif v in (5, 6): n = 10
                elif v in (7, 8): n = 8
                elif v in (10, 11):
                    if y >= g_bot - 4:            # bottom of the band area: the headband
                        n = 12 if (y == g_bot - 4 or v == 10) else 11
                    else:
                        n = 9 if v == 10 else 10   # rest of the hat: spiky black hair
                elif v in (12, 13): n = 13
                else: n = v
            else:
                if v in (5, 6, 7): n = v          # jacket: navy shades -> teal shades
                elif v == 8: n = 7
                elif v == 10: n = 5               # backpack -> jacket
                elif v == 11: n = 6
                elif v == 9: n = 14
                elif v == 14: n = 12
                elif v in (12, 13):
                    n = 13 if (cx0 <= x < cx1 and cy0 <= y < cy1) else (6 if v == 12 else 7)
                else: n = v
            out[y, x] = n
    return out

# ---------------- girl ----------------
# May: 1-4 skin, 5 grey, 6 dark, 7/8 brown hair, 9/14 white, 10/11 green, 12/13 red, 15 black
G_BOW = [(0, 19, 16, 35), (12, 26, 16, 29), (0, 17, 16, 36), (7, 22, 16, 35)]
G_BOW2 = {1: (17, 27, 29, 32)}
G_FACE_SEED = [(34, 34), (34, 38), (40, 34), (34, 36)]
G_HEAD_BOTTOM = [38, 38, 40, 38]
G_GLOVE = [[(0, 16, 36, 60), (36, 60, 40, 62)], [(0, 24, 24, 42), (40, 64, 52, 64)],
           [(40, 64, 22, 42), (8, 30, 50, 64)], []]

def girl_frame(f, i):
    out = np.zeros_like(f)
    bx0, bx1, by0, by1 = G_BOW[i]
    erased = np.zeros(f.shape, bool)
    skin = np.isin(f, [1, 2, 3, 4])
    face = component(skin, G_FACE_SEED[i])
    def in_glove(x, y):
        return any(a <= x < b and c <= y < d for a, b, c, d in G_GLOVE[i])
    for y in range(64):
        for x in range(64):
            v = f[y, x]
            if v == 0: continue
            b2 = G_BOW2.get(i)
            if b2 and b2[0] <= x < b2[1] and b2[2] <= y < b2[3] and v not in (1, 2, 3, 4, 7):
                erased[y, x] = True; continue
            if bx0 <= x < bx1 and by0 <= y < by1 and v not in (1, 2, 3, 4, 7):
                erased[y, x] = True; continue       # the bandana bow
            glove = in_glove(x, y)
            if v in (1, 2, 3, 4):
                if face[y, x] or glove: n = v
                else: n = {1: 5, 2: 5, 3: 6, 4: 7}[v]   # bare arms -> hoodie sleeves
            elif v == 15: n = 8
            elif v == 7: n = 10
            elif v == 8: n = 11
            elif glove and v in (9, 14, 5): n = 7    # black fingerless gloves
            elif glove and v in (10, 11): n = 6
            elif y < G_HEAD_BOTTOM[i] and v in (10, 11, 9, 14):
                n = {10: 9, 11: 10, 9: 9, 14: 9}[v]  # bandana -> messy brown hair
            elif v in (10, 11): n = 7               # shorts
            elif v == 12: n = 5
            elif v == 13: n = 6
            elif v == 5: n = 6
            elif v == 6: n = 7
            elif v in (9, 14): n = 14
            else: n = v
            out[y, x] = n
    out = reoutline(out, erased)
    # drop stray outline specks left from the bow
    for _ in range(2):
        o2 = out.copy()
        for y in range(64):
            for x in range(64):
                if out[y, x] != 8: continue
                n = sum(1 for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx) and 0 <= y+dy < 64 and 0 <= x+dx < 64 and out[y+dy, x+dx])
                if n <= 2: o2[y, x] = 0
        out = o2
    return out

def build(root):
    import common
    from front_pals import MALE_PAL, FEM_PAL
    for who, fn, pal in (('brendan', boy_frame, MALE_PAL), ('may', girl_frame, FEM_PAL)):
        fr = frames_of(root, 'graphics/trainers/back_pics/%s.png' % who)
        new = [fn(f, i) for i, f in enumerate(fr)]
        common.save_indexed(np.concatenate(new, 0), pal, root + '/graphics/trainers/back_pics/%s.png' % who)

if __name__ == '__main__':
    build(sys.argv[1])
