#!/usr/bin/env python3
"""Soul Gallery: Gen 4 (DPPt) style overworld restyle, all original art.

Rebuilds the restyled tiles from the untouched Emerald originals (read from
git at BASE), so running it again always gives the same result.

  python3 tools/soul_gallery/gen4_tiles.py

What it does
  1. Palettes: keeps Emerald's mint grass and lime tree greens (they match
     carti's reference picture) and adds a dark teal for the tall grass and
     flower leaf outlines.
  2. General tileset: redraws the ground grass, tall grass, the forest tree
     (all its edge/shadow variants), the flower animation and the tall grass
     overlay, pixelled from carti's reference picture (a 6x zoomed mockup of
     a route: speckled ground, star bushes, lime trees, red flowers).
  3. Buildings: Emerald's navy outlines become soft dark grays, roofs lose
     their ribbed / lattice textures for Gen 4 style horizontal shingles and
     bands, and the house, Poke Center and Mart colours are retuned.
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
COLOR_SWAP = {}
# Dark teal outline for the tall grass bushes and flower leaves. General
# palette 2 index 5 only coloured a few planter pixels, which move to index 9.
TEAL = (23, 119, 83)
GENERAL_PAL2_EXTRA = {5: TEAL}

# Emerald's blue-navy outline ramp -> neutral dark grays (Gen 4 style)
OUTLINE_SWAP = {
    (41, 49, 90): (48, 44, 56),
    (65, 74, 106): (80, 72, 88),
    (98, 106, 123): (112, 108, 120),
    (98, 98, 123): (112, 108, 120),
    (131, 131, 139): (148, 144, 148),
}
COLOR_SWAP.update(OUTLINE_SWAP)

# Building colours, set by palette index after the swaps above
WINDOW = {9: (168, 216, 248), 10: (104, 168, 232)}
PAL_SET = {
    # Littleroot / Oldale house roofs: brick red
    'data/tilesets/secondary/petalburg/palettes/10.pal':
        {11: (248, 168, 128), 12: (224, 120, 88), 13: (184, 80, 72), 14: (136, 56, 64)},
    # house walls: warm cream, wood trim, light blue glass
    'data/tilesets/secondary/petalburg/palettes/06.pal':
        {1: (255, 255, 248), 2: (248, 240, 224), 3: (232, 224, 200), 4: (208, 200, 176),
         11: (232, 200, 144), 12: (208, 164, 112), 13: (176, 128, 88), 14: (136, 96, 72), **WINDOW},
    'data/tilesets/secondary/petalburg/palettes/09.pal': WINDOW,
    # Poke Center (and the red-roof house) reds
    GEN + '/palettes/01.pal':
        {11: (255, 184, 152), 12: (240, 120, 104), 13: (216, 72, 72), 14: (168, 48, 64)},
    # Mart blues
    GEN + '/palettes/00.pal':
        {11: (136, 200, 248), 12: (96, 160, 240), 13: (72, 120, 208), 14: (56, 88, 168)},
    # sea: brighter, cleaner blue with pale ripples
    GEN + '/palettes/04.pal':
        {6: (176, 208, 232), 7: (80, 152, 232), 8: (64, 128, 216), 9: (48, 104, 192), 10: (40, 80, 168),
         11: (200, 236, 255), 12: (144, 208, 248), 13: (96, 168, 240), 14: (72, 144, 232)},
    # rocks, cliffs and ledges: earthy tan-brown instead of Emerald's pink
    GEN + '/palettes/03.pal':
        {8: (64, 48, 48), 9: (240, 216, 184), 10: (216, 184, 144), 11: (184, 144, 112),
         12: (152, 112, 88), 13: (120, 88, 72), 14: (88, 64, 56)},
    # tall grass overlay sprite: its olive outline becomes the bush teal
    'graphics/field_effects/palettes/general_1.pal': {4: TEAL},
    # dirt paths: soft warm tan
    GEN + '/palettes/05.pal':
        {11: (248, 232, 184), 12: (232, 208, 152), 13: (208, 176, 120), 14: (176, 136, 96)},
}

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
        if rel == GEN + '/palettes/02.pal':
            for i, c in GENERAL_PAL2_EXTRA.items():
                lines[3 + i] = '%d %d %d' % c
        for i, c in PAL_SET.get(rel, {}).items():
            lines[3 + i] = '%d %d %d' % c
        out = nl.join(lines)
        if out != text:
            open(p, 'w', newline='').write(out)

# ---------------------------------------------------------------- tiles
# All the nature art below is pixelled from carti's reference picture.
# General palette 2 indices
LIME, LEAF, LEAF_DARK, OLIVE = 1, 2, 3, 4          # tree crown greens, outline
TEAL_I = 5                                         # bush / leaf outline (TEAL)
TRUNK, TRUNK_DARK = 6, 8
FL_CENTER, FL_PETAL, FL_EDGE = 9, 10, 11
G_LIGHT, G_BASE, G_DARK, G_DARKER = 12, 13, 14, 15  # mint ground ramp

def get_tile(tiles, tid):
    w = tiles.shape[1] // 8
    return tiles[(tid // w) * 8:(tid // w) * 8 + 8, (tid % w) * 8:(tid % w) * 8 + 8]

def set_tile(tiles, tid, t):
    w = tiles.shape[1] // 8
    tiles[(tid // w) * 8:(tid // w) * 8 + 8, (tid % w) * 8:(tid % w) * 8 + 8] = t

def art(rows, key):
    return np.array([[key[c] for c in row] for row in rows], np.uint8)

# Ground: mint with scattered pale and teal specks, as in the picture.
# Emerald's grass metatile is tiles 2,3 / 3,2, so it is built from two 8x8
# tiles: A (top left, bottom right) and B (top right, bottom left).
GROUND_A = [
    "........",
    ".--.....",
    "........",
    "........",
    "........",
    "........",
    ".....,..",
    "........",
]
GROUND_B = [
    "........",
    "........",
    "....,,..",
    "........",
    "........",
    ".--.....",
    "...-....",
    "........",
]
GROUND_KEY = {'.': G_BASE, ',': G_LIGHT, '-': G_DARK}

def grass_metatile():
    a, b = art(GROUND_A, GROUND_KEY), art(GROUND_B, GROUND_KEY)
    return np.vstack([np.hstack([a, b]), np.hstack([b, a])])

def draw_grass(tiles):
    g = grass_metatile()
    set_tile(tiles, 2, g[0:8, 0:8])
    set_tile(tiles, 3, g[0:8, 8:16])
    return g

# Tall grass: the round leafy bush with a dark star in the middle. Left half,
# mirrored for the right. l = light top leaves, b = lower leaves, o = outline.
TALL_GRASS_LEFT = [
    "....o...",
    "...oloo.",
    "...olllo",
    "...ollll",
    ".oooolll",
    "olllllll",
    ".olllllo",
    ".oollooo",
    ".bobbboo",
    ".obbbboo",
    ".obbbbob",
    ".obbbbbb",
    "..oooobb",
    "..bbbbob",
    "....bbbo",
    "......ll",
]
TALL_GRASS_KEY = {'.': None, 'l': G_DARK, 'b': G_DARKER, 'o': TEAL_I}

def tall_grass_art():
    return [row + row[::-1] for row in TALL_GRASS_LEFT]

def tall_grass_metatile(grass):
    t = grass.copy()
    for y, row in enumerate(tall_grass_art()):
        for x, c in enumerate(row):
            if TALL_GRASS_KEY[c] is not None:
                t[y, x] = TALL_GRASS_KEY[c]
    return t

def draw_tall_grass(tiles, grass):
    t = tall_grass_metatile(grass)
    for tid, (x, y) in {16: (0, 0), 17: (8, 0), 32: (0, 8), 33: (8, 8)}.items():
        set_tile(tiles, tid, t[y:y + 8, x:x + 8])

# The tall grass overlay sprite (drawn over the player's feet): frame 0 is the
# bottom half of the bush; frames 1-4 are the rustle when you step in.
def tall_grass_overlay():
    key = {'.': 0, 'l': 14, 'b': 15, 'o': 4}      # general_1 palette indices
    bush = tall_grass_art()
    def frame(top_row, leaves=(), spread=0):
        f = np.zeros((16, 16), np.uint8)
        for y in range(top_row, 16):
            for x, c in enumerate(bush[y]):
                xx = x - spread if x < 8 else x + spread
                if c != '.' and 0 <= xx < 16:
                    f[y, xx] = key[c]
        for (x, y) in leaves:                          # flying leaf bits
            f[y, x], f[y, x + 1] = 14, 15
            f[y + 1, x] = 4
        return f
    return [
        frame(8),
        frame(5, spread=1),
        frame(8, leaves=[(2, 4), (12, 3)]),
        frame(8, leaves=[(1, 1), (13, 0)]),
        frame(8, leaves=[(3, 5)]),
    ]

# The tree: 32 wide, from y=-8 (crown tip, drawn on the cell above as top
# layer) to y=32. 1-4 crown greens and outline, t/T trunk, s ground shadow.
TREE = [
    "................................",  # -8
    "................................",  # -7
    "...............44...............",  # -6
    "..............4114..............",  # -5
    "............43111134............",  # -4
    "..........441111111144..........",  # -3
    "........4421111111111243........",  # -2
    "........4111111111222114........",  # -1
    ".......441111111111221143.......",  # 0
    "......44211111111111111244......",  # 1
    ".....4312111221111111122144.....",  # 2
    "....34112212211111121122114.....",  # 3
    ".....4111222211111122221114.....",  # 4
    ".....4111122211111122111114.....",  # 5
    "....421111112221122211111134....",  # 6
    "...3422211111122221111111224....",  # 7
    "...42222111111111111111112233...",  # 8
    "...4222211111111111111112224....",  # 9
    "...3422221122111111211122224....",  # 10
    "...44222222222111122222222243...",  # 11
    "..4432222222222112222222222344..",  # 12
    ".433332222222222222212222333344.",  # 13
    "4433333322222222222211223333334.",  # 14
    ".443332332222222222222233333343.",  # 15
    "..4432233222222222222223333343..",  # 16
    "...34333333333222233333333343...",  # 17
    "....24333333333333323323334.....",  # 18
    ".....4333333333333322322334.....",  # 19
    ".....4333333333333322333344.....",  # 20
    "......44433333333333233443......",  # 21
    "........343333333333334s........",  # 22
    ".......ss44444444444444ss.......",  # 23
    "......ssss3TTttttttT33ssss......",  # 24
    ".....ssssssTttttttttTssssss.....",  # 25
    ".....ssssssTttttttttTssssss.....",  # 26
    ".....ssssssTttttttttTssssss.....",  # 27
    "......ssssssTTTTTTTTssssss......",  # 28
    ".......ssssssssssssssssss.......",  # 29
    "..........ssssssssssss..........",  # 30
    "................................",  # 31
]
TREE_TOP = -8
TREE_KEY = {'.': 0, '1': LIME, '2': LEAF, '3': LEAF_DARK, '4': OLIVE,
            't': TRUNK, 'T': TRUNK_DARK, 's': G_DARKER}

# tree tile id -> (x, y) of its top-left pixel in tree-cell coordinates.
# Emerald drew the right half of the middle columns with flipped left-half
# tiles; the picture's tree is lit from the left, so those get their own
# tiles (365, 394, 490, 491 were blank and unused).
TREE_TILES = {
    384: (0, 0), 8: (0, 0), 9: (8, 0), 10: (16, 0), 385: (24, 0), 11: (24, 0),
    400: (0, 8), 24: (0, 8), 25: (8, 8), 365: (16, 8), 401: (24, 8), 27: (24, 8),
    416: (0, 16), 40: (0, 16), 41: (8, 16), 394: (16, 16), 417: (24, 16), 43: (24, 16),
    418: (0, 24), 56: (0, 24), 419: (8, 24), 420: (16, 24), 421: (24, 24), 59: (24, 24),
    57: (8, 24), 490: (16, 24),
    204: (8, -8), 205: (16, -8), 236: (0, 0), 491: (24, 0),
}
TOP_LAYER = {204, 205, 236, 491}
FLIPPED_TO_NEW = {25: 365, 41: 394, 57: 490, 236: 491}
# outer quarters used where another tree stands beside this one
FOREST_TILES = {8, 24, 40, 56, 11, 27, 43, 59}

def draw_trees(tiles, grass):
    tree = art(TREE, TREE_KEY)
    for tid, (px, py) in TREE_TILES.items():
        src = {365: 25, 394: 41, 490: 57, 491: 236}.get(tid, tid)
        old = get_tile(tiles, src).copy()
        if src != tid:
            old = old[:, ::-1]
        new = np.zeros((8, 8), np.uint8)
        for y in range(8):
            for x in range(8):
                tv = tree[py + y - TREE_TOP, px + x]
                if tv:
                    new[y, x] = tv
                elif tid in TOP_LAYER:
                    new[y, x] = 0
                elif old[y, x] in (G_DARK, G_DARKER) and src in FOREST_TILES:
                    new[y, x] = old[y, x]                  # forest floor shade
                else:
                    new[y, x] = grass[(py + y) % 16, (px + x) % 16]
        set_tile(tiles, tid, new)

def patch_tree_metatiles():
    """Point the right-hand tree quarters at the new unflipped tiles."""
    paths = [GEN + '/metatiles.bin'] + sorted(
        os.path.relpath(p, ROOT) for p in glob.glob(os.path.join(ROOT, 'data/tilesets/secondary/*/metatiles.bin'))
        if '_frlg' not in p)
    for rel in paths:
        data = np.frombuffer(git_bytes(rel), '<u2').copy()
        changed = False
        for i, e in enumerate(data):
            tid, hflip = e & 0x3ff, (e >> 10) & 1
            if hflip and tid in FLIPPED_TO_NEW and (e >> 12) == 2:
                data[i] = (int(e) & 0xF800) | FLIPPED_TO_NEW[tid]   # clear id + hflip
                changed = True
        if changed:
            data.tofile(os.path.join(ROOT, rel))

# Tiles drawn with general palette 2 that used index 5 (a tan, now the teal
# outline): their few tan pixels move to the nearest remaining peach (9).
OLD_TAN_TILES = {
    GEN: [36, 37],                                          # planter boxes
    'data/tilesets/secondary/fortree': [621, 622],
    'data/tilesets/secondary/mauville': [523, 539, 555, 556, 572, 588],
}

def fix_old_tan(tiles):
    for ts, ids in OLD_TAN_TILES.items():
        if ts == GEN:
            arr = tiles
        else:
            arr, apal = read_png(ts + '/tiles.png')
            arr = arr.copy()
        for tid in ids:
            local = tid if ts == GEN else tid - 512
            t = get_tile(arr, local).copy()
            t[t == TEAL_I] = FL_CENTER
            set_tile(arr, local, t)
        if ts != GEN:
            write_png(ts + '/tiles.png', arr, apal)

# Flowers: two red four-petal flowers with yellow centres over a clump of
# leaves. In the animation the heads sway left, then bob up.
FLOWER_HEAD = [
    ".RR..RR.",
    "RrrRRrrR",
    "RrrrrrrR",
    ".RryyrR.",
    ".RryyrR.",
    "RrrrrrrR",
    "RrrRRrrR",
    ".RR..RR.",
]
FLOWER_LEAVES = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "...ooo..........",
    "..ossso....o....",
    ".ossssso.oosoo..",
    ".ossssooosssso..",
    ".osssosssosssso.",
    ".ooooosssosssso.",
    ".-----ossooooo-.",
    "......-oo-----..",
]
FLOWER_KEY = {'.': None, '-': G_DARK, 's': G_DARKER, 'o': TEAL_I,
              'R': FL_EDGE, 'r': FL_PETAL, 'y': FL_CENTER}

def flower_frames(grass):
    frames = []
    for dx, dy in ((0, 0), (-1, 0), (0, -1)):
        img = grass.copy()
        for y, row in enumerate(FLOWER_LEAVES):
            for x, c in enumerate(row):
                if FLOWER_KEY[c] is not None:
                    img[y, x] = FLOWER_KEY[c]
        for ox, oy in ((1, 1), (8, 5)):
            for y, row in enumerate(FLOWER_HEAD):
                for x, c in enumerate(row):
                    xx, yy = ox + x + dx, oy + y + dy
                    if FLOWER_KEY[c] is not None and 0 <= xx < 16 and 0 <= yy < 16:
                        img[yy, xx] = FLOWER_KEY[c]
        frames.append(img)
    return frames

# ---------------------------------------------------------------- buildings
# Roof ramps sit at palette indices 11 (light) .. 14 (dark) in every building
# palette used here.
ROOF = (11, 12, 13, 14)
PET = 'data/tilesets/secondary/petalburg'

def shingle(x, y, b):
    """Gen 4 style shingle courses, 4 px tall: a lit top row, the body with a
    staggered seam, and a dark gap line."""
    r = y % 4
    seam = x == (3 if (y // 4) % 2 == 0 else 7)
    v = b - 1 if r == 0 else b + 2 if r == 3 else b + 1 if seam else b
    return ROOF[min(3, max(0, v))]

def retexture(tile, style):
    """Replace a roof tile's ribbed / tiled texture. Roof pixels that touch an
    outline keep their colour so rims and eaves survive; the rest take the
    local average shade, laid out as shingles or as soft horizontal bands."""
    t = tile.copy()
    isroof = np.isin(tile, ROOF)
    level = np.where(isroof, tile.astype(int) - ROOF[0], 0)
    for y in range(8):
        for x in range(8):
            if not isroof[y, x]:
                continue
            if any(0 <= x + dx < 8 and 0 <= y + dy < 8 and not isroof[y + dy, x + dx]
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                continue
            if style == 'smooth':
                ys, xs = slice(y, y + 1), slice(0, 8)
            else:
                ys, xs = slice(max(0, y - 1), y + 2), slice(max(0, x - 2), x + 3)
            mean = level[ys, xs][isroof[ys, xs]].mean()
            if style == 'smooth':
                t[y, x] = ROOF[min(3, int(round(mean + (0.8 if y % 4 == 3 else 0))))]
            else:
                t[y, x] = shingle(x, y, int(round(mean)))
    return t

def paint_shingles(tile, x0, x1, y0, y1, b):
    """Repaint a rectangle (inclusive) with plain shingles, whatever was there."""
    t = tile.copy()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            t[y, x] = shingle(x, y, b)
    return t

# Littleroot and Oldale house roofs (Petalburg tileset, palette 10)
PET_ROOF = [514, 515, 516, 530, 531, 532, 546, 547, 548, 562, 563, 564, 610, 612, 626, 627, 628]
# Oldale's smaller house: soft bands on the ridge, the brick-pattern body
# repainted as plain shingles (rectangles x0, x1, y0, y1 keep the outline edges)
PET_ROOF_SMOOTH = [520, 521, 522, 536, 537, 538]
PET_ROOF_BODY = {552: (1, 7, 0, 7), 553: (0, 7, 0, 7), 554: (0, 6, 0, 7),
                 568: (1, 7, 0, 1), 569: (0, 7, 0, 1), 570: (0, 6, 0, 1),
                 536: (1, 7, 6, 7), 537: (0, 7, 6, 7), 538: (0, 6, 6, 7)}
# Red-roof house (Petalburg City): upper slope, and the lattice front slope
GEN_HOUSE_ROOF = [162, 163, 164, 178, 179, 180]
GEN_HOUSE_LATTICE = {194: (3, 7, 0, 7), 195: (0, 7, 0, 7), 196: (0, 4, 0, 7),
                     210: (3, 7, 0, 2), 211: (0, 7, 0, 2), 212: (0, 4, 0, 2)}
# Poke Center / Mart roof crown (shared tiles, coloured by palette 1 / 0)
GEN_DOME = [259, 260, 272, 273, 274, 275, 276, 288, 289, 304]

# ---------------------------------------------------------------- ground
# Dirt paths (palette 5) and the light grass patches (palette 2) share a
# layout: index 12 is the fill, 13+ the speckles and the fringe at the edge.
SAND_TILES = [247, 248, 263, 264, 279, 280, 295, 296]
LIGHT_GRASS_TILES = [249, 250, 265, 266, 281, 282, 297, 298]

def despeckle(tile):
    """Clear Emerald's speckle texture from a fill area, keeping the fringe
    where it meets the next ground type, for a flat Gen 4 style surface."""
    t = tile.copy()
    for y in range(8):
        for x in range(8):
            v = tile[y, x]
            if v == 12:
                continue
            near = [tile[y + dy, x + dx] for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                    if (dx or dy) and 0 <= x + dx < 8 and 0 <= y + dy < 8]
            fill = sum(1 for n in near if n == 12)
            if v in (1, 2):
                t[y, x] = 12
            elif fill >= len(near) - 1:
                t[y, x] = 12
    return t

def restyle_ground(tiles):
    for tid in SAND_TILES + LIGHT_GRASS_TILES:
        set_tile(tiles, tid, despeckle(get_tile(tiles, tid)))

def restyle_buildings(tiles):
    for tid in GEN_HOUSE_ROOF:
        set_tile(tiles, tid, retexture(get_tile(tiles, tid), 'shingle'))
    for tid, (x0, x1, y0, y1) in GEN_HOUSE_LATTICE.items():
        set_tile(tiles, tid, paint_shingles(get_tile(tiles, tid), x0, x1, y0, y1, 2))
    for tid in GEN_DOME:
        set_tile(tiles, tid, retexture(get_tile(tiles, tid), 'smooth'))
    pet, ppal = read_png(PET + '/tiles.png')
    pet = pet.copy()
    for tid in PET_ROOF:
        set_tile(pet, tid - 512, retexture(get_tile(pet, tid - 512), 'shingle'))
    for tid in PET_ROOF_SMOOTH:
        set_tile(pet, tid - 512, retexture(get_tile(pet, tid - 512), 'smooth'))
    for tid, (x0, x1, y0, y1) in PET_ROOF_BODY.items():
        set_tile(pet, tid - 512, paint_shingles(get_tile(pet, tid - 512), x0, x1, y0, y1, 2))
    write_png(PET + '/tiles.png', pet, ppal)

def main():
    restyle_palettes()
    tiles, pal = read_png(GEN + '/tiles.png')
    tiles = tiles.copy()
    grass = draw_grass(tiles)
    draw_tall_grass(tiles, grass)
    draw_trees(tiles, grass)
    patch_tree_metatiles()
    fix_old_tan(tiles)
    restyle_buildings(tiles)
    restyle_ground(tiles)
    frames = flower_frames(grass)
    # the flower tiles in tiles.png hold frame 0 (the animation overwrites them)
    for tid, (x, y) in {508: (0, 0), 509: (8, 0), 510: (0, 8), 511: (8, 8)}.items():
        set_tile(tiles, tid, frames[0][y:y + 8, x:x + 8])
    write_png(GEN + '/tiles.png', tiles, pal)
    for i, fr in enumerate(frames):
        _, fpal = read_png(GEN + '/anim/flower/%d.png' % i)
        write_png(GEN + '/anim/flower/%d.png' % i, fr, fpal)
    _, tpal = read_png('graphics/field_effects/pics/tall_grass.png')
    write_png('graphics/field_effects/pics/tall_grass.png', np.hstack(tall_grass_overlay()), tpal)

if __name__ == '__main__':
    main()
