#!/usr/bin/env python3
"""PREVIEW ONLY (not in the game): Gym Leader Heeraboo's 64x64 front battle
picture. Built on the pose of the boy's front picture
(graphics/trainers/front_pics/brendan.png), repainted region by region:
spiky orange hair (no headband), red scarf, beige/black plaid flannel over a
white shirt, black pants, white shoes. Cleaned to <=15 colours.
Writes /mnt/project-files/soul-gallery/heeraboo/ previews when run.
"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import platinum_npcs as P

REPO = P.REPO
OR_L, OR_M, OR_D = (248, 176, 80), (232, 120, 40), (168, 72, 24)
OUT = (8, 8, 16)
RED, RED_D = (216, 48, 48), (144, 24, 32)
BEIGE, BEIGE_D, LINE = (216, 192, 144), (168, 140, 100), (52, 44, 48)
WHITE = (248, 248, 248)
PANT, PANT_D = (64, 64, 80), (36, 36, 48)

src = Image.open(os.path.join(REPO, 'graphics/trainers/front_pics/brendan.png'))
pal = src.getpalette()[:48]
pal = [tuple(pal[3 * i:3 * i + 3]) for i in range(16)]
a = np.array(src)
H, W = a.shape
rgb = np.zeros((H, W, 4), np.uint8)
for y in range(H):
    for x in range(W):
        v = int(a[y, x])
        if not v:
            continue
        c = pal[v]
        if (y <= 17 and v in (5, 6, 7, 9, 10, 11, 12, 13, 14)) or (y <= 23 and v in (5, 6, 7, 9, 10, 11)):
            # hair (and the old headband) -> orange, lighter toward the top-left
            c = OR_L if (v in (9, 11, 12, 14) or (y < 9 and x < 30)) else (OR_D if v in (7, 6) else OR_M)
        elif 24 <= y <= 27 and 25 <= x <= 37 and v != 8:
            c = RED if y <= 25 else RED_D
        elif 28 <= y <= 45 and v in (5, 6, 7, 11):
            if 30 <= x <= 31 and y <= 38:
                c = WHITE
            elif x % 4 == 0 or y % 4 == 0:
                c = LINE
            else:
                c = BEIGE_D if v == 7 else BEIGE
        elif y >= 38 and 22 <= x <= 40 and v in (14, 15):
            c = PANT if v == 14 else PANT_D
        rgb[y, x, :3] = c
        rgb[y, x, 3] = 255


def spike(cx, cy, dx, dy, length):
    """Outward hair spike from (cx,cy), direction (dx,dy), with outline."""
    for i in range(length):
        w = max(0, (length - i) // 2)
        px, py = cx + dx * i, cy + dy * i
        for k in range(-w, w + 1):
            qx, qy = (px + k, py) if dy else (px, py + k)
            if 0 <= qx < W and 0 <= qy < H:
                edge = abs(k) == w
                rgb[qy, qx, :3] = OUT if edge else (OR_L if i > length // 2 else OR_M)
                rgb[qy, qx, 3] = 255
    tx, ty = cx + dx * length, cy + dy * length
    if 0 <= tx < W and 0 <= ty < H:
        rgb[ty, tx, :3] = OUT
        rgb[ty, tx, 3] = 255


# swept spikes: a tuft on top, two to the left, one to the right
spike(29, 5, 0, -1, 4)
spike(34, 5, 0, -1, 3)
spike(21, 8, -1, 0, 4)
spike(20, 13, -1, 0, 3)
spike(39, 9, 1, 0, 3)

plt, lut = P.quantise([rgb])
idx = np.zeros((H, W), np.uint8)
ys, xs = np.nonzero(rgb[:, :, 3])
for y, x in zip(ys, xs):
    idx[y, x] = lut[tuple(int(v) for v in rgb[y, x, :3])]
full = [P.KEYCOLOR] + plt + [(0, 0, 0)] * (15 - len(plt))
im = Image.fromarray(idx, 'P')
im.putpalette([v for c in full for v in c])
im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'heeraboo_front_pic_preview.png'))
print('colours', len(plt))
