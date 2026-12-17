# Hand-made bits shared by both trainers: Poke Ball for the field-move pose,
# watering can, and the underwater silhouettes.
import numpy as np
from common import *

BALL = ["..###..",
        ".#rrr#.",
        "#rrrrr#",
        "###w###",
        "#wwwww#",
        ".#www#.",
        "..###.."]

CAN = ["..###...",
       ".#ccc#.#",
       "#ccccc##",
       "#cdddc#.",
       ".#####.."]
DROPS = [(9, 3), (10, 5), (8, 6)]   # relative to the can's top-left, for the pouring frames

def stamp(f, art, x0, y0, colors):
    out = f.copy()
    for y, row in enumerate(art):
        for x, ch in enumerate(row):
            if ch == '.': continue
            ty, tx = y0+y, x0+x
            if 0 <= ty < out.shape[0] and 0 <= tx < out.shape[1]:
                out[ty, tx] = colors[ch] + (255,)
    return out

def mirror(art):
    return [r[::-1] for r in art]

def field_move_frames(stand_down, pal, sleeve, skin, outline, red, white):
    """Emerald's 5 field-move frames: 3 standing, then the Poke Ball held up beside the head."""
    cols = {'#': pal[outline], 'r': pal[red], 'w': pal[white]}
    ys, xs = np.where(stand_down[:, :, 3] > 0)
    top, bot = ys.min(), ys.max()
    sh = bot - 8                                   # shoulder row
    body_left = np.where(stand_down[sh, :, 3] > 0)[0].min()
    frames = [stand_down, stand_down, stand_down]
    for lift in (0, 2):
        f = stand_down.copy()
        ax = body_left                             # upper arm runs up the side of the body
        hand_y = top + 11 - lift
        for y in range(hand_y, sh + 2):
            f[y, ax - 1] = pal[outline] + (255,)
            f[y, ax] = pal[sleeve] + (255,)
            f[y, ax + 1] = pal[outline] + (255,)
        f[hand_y - 1, ax] = pal[skin] + (255,)
        f = stamp(f, BALL, ax - 3, hand_y - 7, cols)
        frames.append(f)
    return frames

def watering_frames(stands, pal, body, light, dark, outline, water):
    """stands: [down, up, left] stand frames. Can held in front (down/left) or at the side (up)."""
    cols = {'#': pal[outline], 'c': pal[body], 'd': pal[dark]}
    out = []
    for d, f in enumerate(stands):
        ys, xs = np.where(f[:, :, 3] > 0)
        bottom, left, right = ys.max(), xs.min(), xs.max()
        if d == 0:   # facing down: can in front, spout to the right
            art, x0, y0 = CAN, (left+right)//2 - 1, bottom - 9
        elif d == 1: # facing up: can held at the right side
            art, x0, y0 = CAN, right - 3, bottom - 9
        else:        # facing left: spout pointing left
            art, x0, y0 = mirror(CAN), left - 4, bottom - 8
        a = stamp(f, art, x0, y0, cols)
        b = a.copy()
        for (dx, dy) in DROPS:
            tx = x0 + (dx if d != 2 else len(CAN[0]) - 1 - dx)
            ty = y0 + dy
            if 0 <= ty < 32 and 0 <= tx < 32 and not a[ty, tx, 3]:
                b[ty, tx] = pal[water] + (255,)
        out += [a, b]
    return out

UW_PAL = [(115, 197, 164), (255, 222, 205), (222, 164, 148), (205, 131, 115), (123, 90, 82),
          (98, 123, 156), (74, 90, 131), (49, 65, 106), (24, 41, 82), (131, 164, 197),
          (255, 197, 90), (189, 156, 90), (255, 98, 90), (197, 65, 65), (255, 255, 255), (0, 0, 0)]

def underwater(f):
    """Dark-blue swimmer silhouette over a round shadow, in the shared underwater palette."""
    out = np.zeros((32, 32), np.uint8)
    ys, xs = np.where(f[:, :, 3] > 0)
    bottom = ys.max()
    cx = (xs.min() + xs.max()) / 2
    # shadow on the sea floor
    for y in range(32):
        for x in range(32):
            if ((x - cx) / 10.5) ** 2 + ((y - (bottom + 1)) / 3.2) ** 2 <= 1:
                out[y, x] = 15
    for y, x in zip(ys, xs):
        r, g, b = [int(v) for v in f[y, x, :3]]
        lum = 0.3*r + 0.59*g + 0.11*b
        if lum < 20: i = 8
        elif lum < 90: i = 7
        elif lum < 150: i = 6
        elif lum < 200: i = 5
        else: i = 9
        out[y, x] = i
    return out
