"""Girl player overworld walk/run from Mell's sheet (src/girl_ow_sheet_mell.png).

The sheet holds two 4x4 grids (walk left, run right) of 32x32 cells.
Rows: down, up, left, right. Columns: stand, step, stand, step.
The engine flips the left frames for east, so the drawn right row is unused.

Her colours are folded into the 16 slots of may.pal, keeping the slot
meanings (skin 1-4, outfit 5-7, outline 8, hair 9-11, white 12, red 13,
greys 14-15) so her bike/surf/fish sheets and the colour picker keep working.

Run:  python3 girl_ow_v2.py   (from the repo root or anywhere)
"""
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import save_indexed, write_jasc
from build import reflection, fly_map_icon

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
SHEET = os.path.join(HERE, 'src', 'girl_ow_sheet_mell.png')

PAL = [(115, 197, 164),
       (248, 208, 184), (216, 160, 120), (56, 80, 112), (120, 64, 64),   # 1-2 skin, 3 eyes/dark blue, 4 skin dark
       (95, 80, 77), (71, 52, 54), (42, 27, 27),                         # 5-7 outfit
       (0, 0, 0),                                                         # 8 outline
       (160, 104, 80), (120, 88, 80), (72, 48, 56),                      # 9-11 hair
       (232, 232, 248), (214, 72, 72),                                   # 12 white, 13 red
       (200, 200, 216), (168, 160, 200)]                                 # 14-15 greys

# Mell's colours -> slot
MAP = {
    (0, 0, 0): 8,
    (248, 208, 184): 1, (216, 160, 120): 2, (120, 64, 64): 4, (123, 67, 44): 4,
    (56, 96, 136): 3, (56, 64, 80): 3, (40, 56, 64): 3,
    (95, 80, 77): 5, (99, 85, 90): 5,
    (71, 52, 54): 6, (58, 47, 51): 6,
    (42, 27, 27): 7, (37, 28, 31): 7,
    (160, 104, 80): 9, (120, 88, 80): 10, (72, 48, 56): 11,
    (232, 232, 248): 12, (248, 248, 248): 12, (255, 255, 255): 12,
    (200, 200, 216): 14, (168, 160, 200): 15,
}
GRID_X = {'walk': (2, 36, 70, 104), 'run': (172, 206, 240, 274)}
GRID_Y = (2, 36, 70, 104)
BG = (136, 184, 176)
D, U, L = 0, 1, 2


def frames(img):
    out = {}
    for g, xs in GRID_X.items():
        for r, y0 in enumerate(GRID_Y):
            for c, x0 in enumerate(xs):
                cellrgb = img[y0:y0 + 32, x0:x0 + 32]
                idx = np.zeros((32, 32), np.uint8)
                for y in range(32):
                    for x in range(32):
                        px = tuple(int(v) for v in cellrgb[y, x])
                        if px == BG:
                            continue
                        if px not in MAP:
                            raise ValueError('unmapped colour %s in %s r%d c%d' % (px, g, r, c))
                        idx[y, x] = MAP[px]
                out[(g, r, c)] = idx
    return out


def drop(a, dy):
    b = np.zeros_like(a)
    if dy > 0:
        b[dy:] = a[:-dy]
    elif dy < 0:
        b[:dy] = a[-dy:]
    else:
        b[:] = a
    return b


def emerald9(F, g):
    stand = F[(g, D, 0)]
    dy = 30 - int(np.where(stand.any(1))[0].max())      # feet on row 30
    get = lambda r, c: drop(F[(g, r, c)], dy)
    return [get(D, 0), get(U, 0), get(L, 0), get(D, 1), get(D, 3), get(U, 1), get(U, 3), get(L, 1), get(L, 3)]


def main():
    img = np.array(Image.open(SHEET).convert('RGB'))
    F = frames(img)
    people = os.path.join(ROOT, 'graphics', 'object_events', 'pics', 'people', 'may')
    pals = os.path.join(ROOT, 'graphics', 'object_events', 'palettes')
    walk = emerald9(F, 'walk')
    for name, fr in (('walking', walk), ('running', emerald9(F, 'run'))):
        save_indexed(np.concatenate(fr, 1), PAL, os.path.join(people, name + '.png'))
    save_indexed(walk[0], PAL, os.path.join(people, 'decorating.png'))
    # every other girl sheet shares the palette: re-save them with the new colours (indices unchanged)
    for name in ('mach_bike', 'acro_bike', 'surfing', 'fishing', 'field_move', 'watering'):
        p = os.path.join(people, name + '.png')
        a = np.array(Image.open(p))
        save_indexed(a, PAL, p)
    write_jasc(PAL, os.path.join(pals, 'may.pal'))
    write_jasc(reflection(PAL), os.path.join(pals, 'may_reflection.pal'))
    write_jasc(PAL, os.path.join(ROOT, 'graphics', 'decorations', 'may.pal'))
    fly_map_icon(walk[0], PAL, os.path.join(ROOT, 'graphics', 'pokenav', 'region_map', 'may_icon.png'))
    print('girl overworld v2 written')


if __name__ == '__main__':
    main()
