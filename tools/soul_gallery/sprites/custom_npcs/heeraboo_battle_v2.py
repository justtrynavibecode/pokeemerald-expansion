#!/usr/bin/env python3
"""PREVIEW ONLY (not in the game): Gym Leader Heeraboo front battle pic, v2.

Drawn from scratch at 64x64, following TRAINER_SPRITE_GUIDE.md. carti asked for
a "cool rival" kind of stance (like the HGSS rival-leader sprite): 3/4 view
facing right, walking stride, near hand in his pocket, Poke Ball held out.
Nothing is traced. The figure is built from my own shapes, then given
selective outlines and shading by rule:

- feet on row 62, about 58 px tall (leader tier), <= 15 colours
- light from the upper left, base + shadow + one highlight per material
- near-black outline on shadow/bottom edges, dark hue on lit edges
"""
import os
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PREVIEW = '/mnt/project-files/soul-gallery/heeraboo'
W = H = 64

# material id -> (highlight, base, shadow, edge-dark)
MAT = {
    'hair':  ((248, 184, 88), (232, 128, 48), (176, 80, 32), (104, 40, 24)),
    'skin':  ((248, 216, 176), (240, 192, 152), (200, 144, 112), (120, 72, 56)),
    'scarf': ((240, 88, 72), (216, 48, 48), (152, 24, 40), (88, 16, 32)),
    'flan':  ((224, 200, 152), (192, 160, 112), (136, 104, 72), (64, 48, 40)),
    'farm':  ((192, 160, 112), (136, 104, 72), (112, 80, 56), (64, 48, 40)),
    'shirt': ((248, 248, 248), (248, 248, 248), (200, 200, 216), (104, 104, 128)),
    'pants': ((80, 80, 96), (56, 56, 72), (32, 32, 48), (16, 16, 24)),
    'shoe':  ((248, 248, 248), (248, 248, 248), (184, 184, 200), (88, 88, 104)),
    'ball':  ((248, 88, 72), (216, 48, 48), (152, 24, 40), (88, 16, 32)),
}
OUTLINE = (16, 16, 24)
EYE = (40, 32, 48)

layers = []   # (material, polygon) painted in order, later ones on top


def poly(mat, pts):
    layers.append((mat, pts))


# ---- back leg (far, behind) : stride backwards to the left, slight knee bend
poly('pants', [(27, 37), (33, 37), (31, 47), (27, 57), (22, 57), (25, 47)])
poly('shoe',  [(20, 56), (27, 56), (28, 61), (18, 62), (18, 59)])
# ---- front leg : forward step to the right
poly('pants', [(32, 37), (39, 37), (40, 47), (42, 57), (37, 57), (35, 48)])
poly('shoe',  [(36, 56), (43, 56), (47, 59), (47, 62), (36, 62)])
# ---- torso: open flannel over white shirt, tapering to the waist
poly('flan',  [(26, 20), (40, 20), (41, 26), (39, 38), (28, 38), (26, 27)])
poly('shirt', [(34, 21), (37, 21), (37, 37), (34, 37)])
poly('pants', [(27, 36), (40, 36), (40, 39), (27, 39)])          # waistband
# ---- far arm: elbow out, hand in back pocket
poly('farm',  [(25, 21), (28, 22), (27, 29), (29, 34), (26, 36), (23, 29)])
poly('skin',  [(25, 33), (29, 33), (29, 36), (26, 36)])
# ---- near arm: forearm raised, holding the ball out in front
poly('flan',  [(37, 21), (42, 21), (46, 27), (50, 27), (51, 31), (44, 32), (39, 27)])
poly('skin',  [(49, 26), (53, 26), (54, 30), (50, 31)])
# ---- scarf + its tail blowing back
poly('scarf', [(27, 17), (39, 17), (40, 21), (27, 22)])
poly('scarf', [(26, 18), (29, 18), (25, 27), (21, 28), (22, 24)])
# ---- head (3/4 to the right): jaw narrows to the chin on the right
poly('skin',  [(31, 8), (40, 8), (42, 11), (42, 14), (40, 17), (37, 19), (33, 18), (30, 14)])
# ---- hair: full mass over the back of the head, spikes up and back, fringe over the brow
poly('hair',  [(27, 17), (24, 14), (21, 13), (23, 10), (19, 7), (24, 7), (23, 3), (28, 5),
               (30, 2), (33, 5), (37, 2), (38, 6), (43, 4), (41, 8), (45, 9), (42, 11),
               (43, 14), (39, 11), (36, 12), (34, 10), (32, 13), (31, 17)])
# ---- rasterise to a material map
order = list(MAT)
mm = np.full((H, W), -1, int)
for mat, pts in layers:
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).polygon(pts, fill=1, outline=1)
    mm[np.array(m) > 0] = order.index(mat)

img = np.zeros((H, W, 4), np.uint8)
solid = mm >= 0

# shading: per material region, light from the upper left
for y in range(H):
    for x in range(W):
        k = mm[y, x]
        if k < 0:
            continue
        hi, base, sh, dk = MAT[order[k]]
        # distance to the region's right / bottom edge decides shadow
        right = x + 1 < W and mm[y, x + 1] != k
        right2 = x + 2 < W and mm[y, x + 2] != k
        left = x > 0 and mm[y, x - 1] != k
        up = y > 0 and mm[y - 1, x] != k
        down = y + 1 < H and mm[y + 1, x] != k
        c = base
        if right or right2 or down:
            c = sh
        elif (left or up) and order[k] not in ('pants',):
            c = hi
        img[y, x, :3] = c
        img[y, x, 3] = 255

# flannel plaid as 2-pixel clusters (not a per-pixel grid)
k = order.index('flan')
for y in range(H):
    for x in range(W):
        if mm[y, x] == k and (y % 5 in (0, 1)) and (x % 5 in (0, 1)):
            img[y, x, :3] = MAT['flan'][2]
        elif mm[y, x] == k and (y % 5 == 0 or x % 5 == 0) and tuple(img[y, x, :3]) == MAT['flan'][1]:
            img[y, x, :3] = (168, 56, 48)            # red check line

# inner boundaries: darkest shade of the lighter-indexed material, 1 px
for y in range(1, H - 1):
    for x in range(1, W - 1):
        k = mm[y, x]
        if k < 0:
            continue
        for dx, dy in ((1, 0), (0, 1)):
            n = mm[y + dy, x + dx]
            if n >= 0 and n != k and order[k] not in ('shirt',):
                img[y, x, :3] = MAT[order[k]][3]

# silhouette outline: selective (lit top-left edges get the hue dark, rest near-black)
edge = np.zeros_like(solid)
for y in range(H):
    for x in range(W):
        if not solid[y, x]:
            continue
        nb = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        if any(not (0 <= a < W and 0 <= b < H) or not solid[b, a] for a, b in nb):
            edge[y, x] = True
for y in range(H):
    for x in range(W):
        if edge[y, x]:
            lit = (x == 0 or not solid[y, x - 1]) or (y == 0 or not solid[y - 1, x])
            dark_side = (x + 1 >= W or not solid[y, x + 1]) or (y + 1 >= H or not solid[y + 1, x])
            mat = order[mm[y, x]]
            img[y, x, :3] = MAT[mat][3] if (lit and not dark_side and mat in ('hair', 'skin', 'shirt', 'shoe', 'flan')) else OUTLINE

# face details
img[12, 38, :3] = EYE; img[13, 38, :3] = EYE; img[12, 39, :3] = EYE
img[13, 39, :3] = (248, 248, 248)                    # eye shine
img[11, 38, :3] = MAT['hair'][3]; img[11, 39, :3] = MAT['hair'][3]  # brow
img[16, 39, :3] = MAT['skin'][3]; img[16, 40, :3] = MAT['skin'][3]; img[15, 41, :3] = MAT['skin'][3]  # smirk
img[13, 33, :3] = MAT['skin'][2]; img[14, 33, :3] = MAT['skin'][2]  # ear shadow
for (x, y) in ((27, 9), (28, 10), (29, 11), (31, 7), (32, 8), (35, 6), (25, 12), (26, 13)):
    img[y, x, :3] = MAT['hair'][2]                   # strand shadows
for (x, y) in ((28, 6), (33, 4), (24, 9)):
    img[y, x, :3] = MAT['hair'][0]                   # shine
# Poke Ball in the hand
BALL = {(51, 23): MAT['ball'][0], (52, 23): MAT['ball'][1], (53, 23): MAT['ball'][1],
                  (50, 24): MAT['ball'][1], (51, 24): MAT['ball'][0], (52, 24): MAT['ball'][1], (53, 24): MAT['ball'][2], (54, 24): OUTLINE,
                  (50, 25): OUTLINE, (51, 25): OUTLINE, (52, 25): (248, 248, 248), (53, 25): OUTLINE, (54, 25): OUTLINE,
                  (51, 22): OUTLINE, (52, 22): OUTLINE, (53, 22): OUTLINE, (50, 23): OUTLINE, (54, 23): OUTLINE}
for (x, y), c in BALL.items():
    img[y + 1, x - 1, :3] = c; img[y + 1, x - 1, 3] = 255

# ---- quantise check (<= 15 colours) and save
def merge_to(img, n=15):
    # merge the closest pair of colours (weighted by use) until <= n remain
    while True:
        px = img[img[:, :, 3] > 0][:, :3]
        cols, cnt = np.unique(px, axis=0, return_counts=True)
        if len(cols) <= n:
            return
        best = None
        for i in range(len(cols)):
            for j in range(i + 1, len(cols)):
                d = int(((cols[i].astype(int) - cols[j]) ** 2).sum())
                if best is None or d < best[0]:
                    best = (d, i, j)
        _, i, j = best
        keep, drop = (i, j) if cnt[i] >= cnt[j] else (j, i)
        m = (img[:, :, :3] == cols[drop]).all(2) & (img[:, :, 3] > 0)
        img[m, :3] = cols[keep]


merge_to(img)
cols = {tuple(c) for c in img[img[:, :, 3] > 0][:, :3]}
assert len(cols) <= 15, len(cols)
ys, xs = np.where(img[:, :, 3] > 0)
print('colours', len(cols), 'bbox', xs.min(), ys.min(), xs.max(), ys.max(), 'height', ys.max() - ys.min() + 1)
out = Image.fromarray(img, 'RGBA')
out.save(os.path.join(HERE, 'heeraboo_front_pic_v2_preview.png'))
if os.path.isdir('/mnt/project-files'):
    os.makedirs(OUT_PREVIEW, exist_ok=True)
    big = out.resize((W * 6, H * 6), Image.NEAREST)
    bg = Image.new('RGBA', big.size, (232, 232, 240, 255)); bg.alpha_composite(big)
    bg.convert('RGB').save(os.path.join(OUT_PREVIEW, 'heeraboo_battle_v2_preview_6x.png'))
