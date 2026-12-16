#!/usr/bin/env python3
"""Soul Gallery: Gen 4 (DPPt) style overworld restyle, all original art.

Rebuilds the restyled tiles from the untouched Emerald originals (read from
git at BASE), so running it again always gives the same result.

  python3 tools/soul_gallery/gen4_tiles.py

What it does
  1. Palettes: swaps Emerald's teal grass and tree greens for Gen 4 style
     yellow-greens in every Emerald tileset palette (FRLG sets untouched).
  2. General tileset: redraws the ground grass, tall grass, the forest tree
     (all its edge/shadow variants) and the flower animation.
"""
import io, math, subprocess, glob, os
import numpy as np
from PIL import Image

BASE = 'b54616f9'
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GEN = 'data/tilesets/primary/general'

def git_bytes(path):
    return subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (BASE, path)], check=True, capture_output=True).stdout

def read_png(path):
    im = Image.open(io.BytesIO(git_bytes(path)))
    return np.array(im), im.getpalette()

def write_png(path, arr, pal):
    im = Image.fromarray(arr.astype(np.uint8), 'P')
    im.putpalette(pal[:48])
    im.save(os.path.join(ROOT, path), bits=4)

# ---------------------------------------------------------------- palettes
COLOR_SWAP = {
    # grass ground
    (164, 213, 197): (176, 232, 136),
    (115, 197, 164): (128, 208, 104),
    (65, 180, 131): (88, 176, 80),
    (24, 164, 106): (56, 144, 64),
    # tree / bush greens
    (180, 255, 131): (128, 208, 96),
    (131, 197, 98): (72, 156, 72),
    (57, 139, 49): (40, 108, 64),
    (57, 82, 0): (24, 64, 48),
}
# General palette 2 (nature): trunk browns tuned warmer
GENERAL_PAL2_EXTRA = {5: (200, 144, 96), 7: (144, 96, 64), 8: (72, 48, 40)}

FIELD_EFFECT_EXTRA = {(74, 90, 8): (40, 108, 64), (49, 65, 0): (24, 64, 48)}

def restyle_palettes():
    pals = sorted(glob.glob(os.path.join(ROOT, 'data/tilesets/*/*/palettes/*.pal')))
    pals += sorted(glob.glob(os.path.join(ROOT, 'graphics/field_effects/palettes/*.pal')))
    for p in pals:
        rel = os.path.relpath(p, ROOT)
        if '_frlg' in rel:
            continue
        text = git_bytes(rel).decode()
        nl = '\r\n' if '\r\n' in text else '\n'
        lines = text.split(nl)
        for i in range(16):
            c = tuple(map(int, lines[3 + i].split()))
            if c in COLOR_SWAP:
                lines[3 + i] = '%d %d %d' % COLOR_SWAP[c]
            elif 'field_effects' in rel and c in FIELD_EFFECT_EXTRA:
                lines[3 + i] = '%d %d %d' % FIELD_EFFECT_EXTRA[c]
        if rel == GEN + '/palettes/02.pal':
            for i, c in GENERAL_PAL2_EXTRA.items():
                lines[3 + i] = '%d %d %d' % c
        out = nl.join(lines)
        if out != text:
            open(p, 'w', newline='').write(out)

# ---------------------------------------------------------------- tiles
# palette 2 indices
LIGHT, MID, DARK, OUTLINE = 1, 2, 3, 4
BR_LIGHT, BR_GRAY, BR_MID, BR_DARK = 5, 6, 7, 8
FL_LIGHT, FL_RED, FL_DARK = 9, 10, 11
G_LIGHT, G_BASE, G_DARK, G_DARKER = 12, 13, 14, 15

def get_tile(tiles, tid):
    w = tiles.shape[1] // 8
    return tiles[(tid // w) * 8:(tid // w) * 8 + 8, (tid % w) * 8:(tid % w) * 8 + 8]

def set_tile(tiles, tid, t):
    w = tiles.shape[1] // 8
    tiles[(tid // w) * 8:(tid // w) * 8 + 8, (tid % w) * 8:(tid % w) * 8 + 8] = t

# Ground grass: flat base with small zig-zag tufts in a staggered pattern
def grass_metatile():
    g = np.full((16, 16), G_BASE, np.uint8)
    def tuft(x, y):
        for dx, dy in ((0, 1), (1, 0), (2, 1), (3, 0), (4, 1)):
            g[(y + dy) % 16, (x + dx) % 16] = G_DARK
        g[(y + 2) % 16, (x + 2) % 16] = G_LIGHT
    tuft(1, 3)
    tuft(9, 11)
    return g

def draw_grass(tiles):
    g = grass_metatile()
    # metatile 1 is tiles 2,3 / 3,2: tile 2 = top-left quarter, tile 3 = top-right
    set_tile(tiles, 2, g[0:8, 0:8])
    set_tile(tiles, 3, g[0:8, 8:16])
    return g

# Tall grass: clumps of three pointed blades (light on the left side of each
# blade, darker on the right) in an offset grid, with a soft shadow at the base
def tall_grass_metatile(grass):
    t = grass.copy()
    def clump(ox, oy):
        # base shadow
        for x in range(1, 8):
            t[(oy + 7) % 16, (ox + x) % 16] = G_DARKER
        for bx, h in ((1, 5), (3, 7), (5, 6)):
            for k in range(h):
                y = (oy + 7 - k) % 16
                xl, xr = (ox + bx) % 16, (ox + bx + 1) % 16
                tip = k == h - 1
                t[y, xl] = LIGHT if (tip or k > h - 3) else MID
                if not tip:
                    t[y, xr] = DARK if k < 2 else MID
            t[(oy + 7) % 16, (ox + bx) % 16] = DARK
            t[(oy + 7) % 16, (ox + bx + 1) % 16] = OUTLINE
    for ox, oy in ((0, 0), (8, 0), (4, 8), (12, 8)):
        clump(ox, oy)
    return t

def draw_tall_grass(tiles, grass):
    t = tall_grass_metatile(grass)
    for tid, (x, y) in {16: (0, 0), 17: (8, 0), 32: (0, 8), 33: (8, 8)}.items():
        set_tile(tiles, tid, t[y:y + 8, x:x + 8])

# The forest tree: 32 wide, from y=-8 (crown tip, drawn on the cell above) to y=32.
# A bumpy round crown built from overlapping leaf lobes, lit from above: each
# lobe has a light top and a shaded bottom, back lobes get a dark seam where a
# front lobe overlaps them, and the whole crown has a dark outline. It is kept
# mirror-symmetric because several tiles are reused flipped.
TREE_W, TREE_TOP, TREE_BOTTOM = 32, -8, 32
LOBES = [  # (cx, cy, r, darkness) back to front
    (16, -1, 6.5, 0.0),
    (9.5, 4, 7.0, 0.0), (22.5, 4, 7.0, 0.0),
    (16, 8, 7.5, 0.15),
    (5.5, 12, 5.8, 0.3), (26.5, 12, 5.8, 0.3),
    (10, 16.5, 6.8, 0.45), (22, 16.5, 6.8, 0.45),
    (16, 19, 6.5, 0.6),
]

def tree_layer():
    H = TREE_BOTTOM - TREE_TOP
    img = np.zeros((H, TREE_W), np.uint8)
    # ground shadow and trunk, behind the crown
    for y in range(27, 32):
        for x in range(3, 29):
            dx, dy = (x + 0.5 - 16) / 13.0, (y + 0.5 - 30.0) / 2.5
            if dx * dx + dy * dy <= 1.0:
                img[y - TREE_TOP, x] = G_DARKER
    for y in range(20, 31):
        for x in range(12, 20):
            if y == 30 and x in (12, 19):
                continue
            img[y - TREE_TOP, x] = (BR_DARK if x in (12, 19) or y == 30 else
                                    BR_LIGHT if x in (13, 14) else BR_MID)
    owner = np.full((H, TREE_W), -1, np.int16)
    for i, (cx, cy, r, _) in enumerate(LOBES):
        for y in range(TREE_TOP, TREE_BOTTOM):
            for x in range(TREE_W):
                if math.hypot(x + 0.5 - cx, y + 0.5 - cy) <= r:
                    owner[y - TREE_TOP, x] = i
    inside = owner >= 0
    tone = [LIGHT, MID, DARK, OUTLINE]
    for yy in range(H):
        y = yy + TREE_TOP
        for x in range(TREE_W):
            i = owner[yy, x]
            if i < 0:
                continue
            cx, cy, r, dark = LOBES[i]
            v = (y + 0.5 - cy) / r                     # -1 top .. 1 bottom
            shade = v + dark * 1.2
            if shade < -0.25:
                c = 0
            elif shade < 0.45:
                c = 1
            else:
                c = 2
            # seam: this lobe is overlapped by a later lobe right next to it
            for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, 2)):
                nx, ny = x + dx, yy + dy
                if 0 <= nx < TREE_W and 0 <= ny < H and owner[ny, nx] > i:
                    c = max(c, 2)
                    break
            img[yy, x] = tone[c]
    # leaf texture
    for yy in range(H):
        y = yy + TREE_TOP
        for x in range(16):
            if not inside[yy, x]:
                continue
            h = (x * 5 + y * 7) % 9
            if img[yy, x] == LIGHT and h == 0:
                img[yy, x] = MID
            elif img[yy, x] == MID and h == 4:
                img[yy, x] = LIGHT if y < 10 else DARK
    # outline
    out = img.copy()
    for yy in range(H):
        for x in range(TREE_W):
            if not inside[yy, x]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, yy + dy
                if not (0 <= nx < TREE_W and 0 <= ny < H) or not inside[ny, nx]:
                    out[yy, x] = OUTLINE
                    break
    out[:, 16:] = out[:, :16][:, ::-1]
    return out

# tree tile id -> (x, y) of its top-left pixel in tree-cell coordinates
TREE_TILES = {
    384: (0, 0), 8: (0, 0), 9: (8, 0), 10: (16, 0), 385: (24, 0), 11: (24, 0),
    400: (0, 8), 24: (0, 8), 25: (8, 8), 401: (24, 8), 27: (24, 8),
    416: (0, 16), 40: (0, 16), 41: (8, 16), 417: (24, 16), 43: (24, 16),
    418: (0, 24), 56: (0, 24), 419: (8, 24), 420: (16, 24), 421: (24, 24), 59: (24, 24), 57: (8, 24),
    204: (8, -8), 205: (16, -8), 236: (0, 0),
}
TOP_LAYER = {204, 205, 236}
BG = {G_LIGHT, G_BASE, G_DARK, G_DARKER}

def draw_trees(tiles, grass):
    tree = tree_layer()
    for tid, (px, py) in TREE_TILES.items():
        old = get_tile(tiles, tid).copy()
        bgs = [v for v in old.flatten() if v in BG]
        fill = max(set(bgs), key=bgs.count) if bgs else G_DARKER
        new = np.zeros((8, 8), np.uint8)
        for y in range(8):
            for x in range(8):
                tv = tree[py + y - TREE_TOP, px + x]
                if tv:
                    new[y, x] = tv
                elif tid in TOP_LAYER:
                    new[y, x] = 0
                else:
                    o = old[y, x]
                    if o in (G_DARK, G_DARKER):
                        new[y, x] = o                      # keep the forest shade
                    elif o in (G_BASE, G_LIGHT):
                        new[y, x] = grass[(py + y) % 16, (px + x) % 16]
                    else:
                        new[y, x] = fill if fill in (G_DARK, G_DARKER) else grass[(py + y) % 16, (px + x) % 16]
        set_tile(tiles, tid, new)

# Flowers: four round red flowers with light centres and leaves; the top two
# sway one pixel in the middle frame
FLOWERS = [(4, 3), (12, 5), (7, 11), (14, 13)]

def flower_frames():
    frames = []
    for f in range(3):
        img = np.zeros((16, 16), np.uint8)
        for n, (cx, cy) in enumerate(FLOWERS):
            sway = 1 if (f == 1 and n < 2) else 0
            # leaves
            for dx, dy, c in ((-2, 2, MID), (-1, 2, DARK), (1, 2, DARK), (2, 2, MID), (0, 2, DARK)):
                x, y = cx + dx, cy + dy
                if 0 <= x < 16 and 0 <= y < 16:
                    img[y, x] = c
            x0 = cx + sway
            for dx, dy, c in ((0, -1, FL_RED), (-1, 0, FL_RED), (1, 0, FL_RED), (0, 1, FL_DARK),
                              (-1, -1, FL_LIGHT), (1, -1, FL_RED), (-1, 1, FL_DARK), (1, 1, FL_DARK),
                              (0, 0, FL_LIGHT)):
                x, y = x0 + dx, cy + dy
                if 0 <= x < 16 and 0 <= y < 16:
                    img[y, x] = c
        frames.append(img)
    return frames

def main():
    restyle_palettes()
    tiles, pal = read_png(GEN + '/tiles.png')
    tiles = tiles.copy()
    grass = draw_grass(tiles)
    draw_tall_grass(tiles, grass)
    draw_trees(tiles, grass)
    frames = flower_frames()
    # the flower tiles in tiles.png hold frame 0 (the animation overwrites them)
    for tid, (x, y) in {508: (0, 0), 509: (8, 0), 510: (0, 8), 511: (8, 8)}.items():
        set_tile(tiles, tid, frames[0][y:y + 8, x:x + 8])
    write_png(GEN + '/tiles.png', tiles, pal)
    for i, fr in enumerate(frames):
        _, fpal = read_png(GEN + '/anim/flower/%d.png' % i)
        write_png(GEN + '/anim/flower/%d.png' % i, fr, fpal)

if __name__ == '__main__':
    main()
