#!/usr/bin/env python3
"""Gym Leader Heeraboo, overworld preview in the Platinum NPC style.

Base body: the Platinum spiky-haired teen (library npc029, green_spiky_boy).
Look from carti's Roblox reference: spiky orange hair, red scarf, beige/black
plaid flannel over a white shirt, black pants, white shoes. Recoloured by
region (row offsets from the top of each frame), then cleaned to <=15 colours.
Not hooked into the game yet. Writes:
  graphics/object_events/pics/people/platinum/custom/heeraboo.png (+ .pal)
"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import platinum_npcs as P

ORANGE = [(248, 168, 72), (232, 120, 40), (168, 72, 24)]   # light, mid, dark
BEIGE, PLAID_D, PLAID_M = (208, 184, 136), (48, 44, 48), (136, 112, 88)
RED, RED_D = (216, 48, 48), (144, 24, 32)
WHITE = (248, 248, 248)
PANTS, PANTS_L = (40, 40, 48), (80, 80, 96)


HAIR_SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'heeraboo_v1_hair_source.png')


def swap_head(frames):
    """carti picked the hair of the first Heeraboo preview (Brendan-based,
    swept spikes with a tuft): put that whole head on the Platinum body.
    Heads are aligned on the scarf (first red row) and the head's centre."""
    old = np.array(Image.open(HAIR_SRC).convert('RGBA'))
    old[np.all(old[:, :, :3] == P.KEYCOLOR, -1)] = 0
    def scarf_row(fr):
        red = (fr[:, :, 0] > 180) & (fr[:, :, 1] < 80) & (fr[:, :, 3] > 0)
        return int(np.nonzero(red.any(1))[0].min())
    def centre(fr, upto):
        xs = np.nonzero(fr[:upto, :, 3].any(0))[0]
        return (xs.min() + xs.max()) / 2
    out = []
    for f, new in enumerate(frames):
        o = old[:, 32 * f:32 * f + 32]
        ns, os_ = scarf_row(new), scarf_row(o)
        dy = ns - os_
        dx = int(round(centre(new, ns) - centre(o, os_)))
        fr = new.copy()
        fr[:ns] = 0
        for y in range(os_):
            for x in range(32):
                if o[y, x, 3] and 0 <= y + dy < ns and 0 <= x + dx < 32:
                    fr[y + dy, x + dx] = o[y, x]
        out.append(fr)
    return out


def build():
    src = Image.open(os.path.join(P.LIB, 'civilians', 'green_spiky_boy.png'))
    pal = src.getpalette()[:48]
    pal = [tuple(pal[3 * i:3 * i + 3]) for i in range(16)]
    a = np.array(src)
    frames = []
    for f in range(9):
        idx = a[:, 32 * f:32 * f + 32]
        rgb = np.zeros((32, 32, 4), np.uint8)
        ys = np.nonzero(idx.any(1))[0]
        top, bot = ys.min(), ys.max()
        north = f in (1, 5, 6)
        side = f in (2, 7, 8)
        head_end = top + 14                 # chin / bottom of the hair
        for y in range(32):
            xs = np.nonzero(idx[y])[0]
            if len(xs) == 0:
                continue
            cx = (xs.min() + xs.max()) // 2
            for x in xs:
                v = int(idx[y, x])
                c = pal[v]
                lum = sum(c)
                outline = lum < 60
                if y <= head_end and v in (8, 9, 11):
                    c = ORANGE[{8: 0, 9: 1, 11: 2}[v]]
                elif head_end < y <= head_end + 2 and not outline and abs(x - cx) <= 4:
                    c = RED if y == head_end + 1 else RED_D          # scarf round the neck
                elif head_end + 2 < y < bot - 3 and not outline:
                    if v in (2, 6):
                        pass                                          # hands keep skin
                    elif not north and not side and x == cx:
                        c = WHITE                                     # shirt under the open flannel
                    elif x % 3 == 0:
                        c = PLAID_D                                   # plaid lines
                    elif y % 3 == 0:
                        c = PLAID_M
                    else:
                        c = BEIGE
                elif y >= bot - 3 and not outline:
                    c = WHITE if y >= bot - 1 else (PANTS if lum < 500 else PANTS_L)
                rgb[y, x, :3] = c
                rgb[y, x, 3] = 255
        frames.append(rgb)
    frames = swap_head(frames)
    plt, lut = P.quantise(frames)
    out = np.zeros((32, 288), np.uint8)
    for k, fr in enumerate(frames):
        ys, xs = np.nonzero(fr[:, :, 3])
        for y, x in zip(ys, xs):
            out[y, 32 * k + x] = lut[tuple(int(v) for v in fr[y, x, :3])]
    full = [P.KEYCOLOR] + plt + [(0, 0, 0)] * (15 - len(plt))
    im = Image.fromarray(out, 'P')
    im.putpalette([v for c in full for v in c])
    os.makedirs(os.path.join(P.LIB, 'custom'), exist_ok=True)
    im.save(os.path.join(P.LIB, 'custom', 'heeraboo.png'))
    P.write_pal(os.path.join(P.PALDIR, 'heeraboo.pal'), full)
    return im


if __name__ == '__main__':
    im = build()
    print('heeraboo', im.size, 'colours', len(set(np.array(im).ravel())) - 1)
