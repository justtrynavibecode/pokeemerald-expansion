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
            elif 'field_effects' in rel and c in FIELD_EFFECT_EXTRA:
                lines[3 + i] = '%d %d %d' % FIELD_EFFECT_EXTRA[c]
        if rel == GEN + '/palettes/02.pal':
            for i, c in GENERAL_PAL2_EXTRA.items():
                lines[3 + i] = '%d %d %d' % c
        for i, c in PAL_SET.get(rel, {}).items():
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

# Ground grass (Platinum style): flat base with small "w" tufts, each with a
# light tip, on a diagonal lattice so the pattern doesn't line up in rows
def grass_metatile():
    g = np.full((16, 16), G_BASE, np.uint8)
    def put(x, y, c):
        g[y % 16, x % 16] = c
    for x, y in ((1, 2), (9, 6), (5, 10), (13, 14)):
        for dx, dy in ((0, 1), (1, 2), (2, 1), (3, 2), (4, 1)):
            put(x + dx, y + dy, G_DARK)
        put(x + 2, y, G_LIGHT)
    return g

def draw_grass(tiles):
    g = grass_metatile()
    # metatile 1 is tiles 2,3 / 3,2: tile 2 = top-left quarter, tile 3 = top-right
    set_tile(tiles, 2, g[0:8, 0:8])
    set_tile(tiles, 3, g[0:8, 8:16])
    return g

# Tall grass (Platinum style): a dense carpet of pointed tufts in two offset
# rows per tile. Each tuft has light blade tips, a mid green body and a dark
# base that the row in front overlaps; the gaps between tips are deep shadow.
TUFT = [
    "..L...L.",
    ".LML.LML",
    "LMMMLMMM",
    "MMMMMMMD",
    "MMMMMMDD",
    "DMMMMDDD",
    "DDMMDDDO",
    "ODDDDDOO",
]
TUFT_COLORS = {'L': LIGHT, 'M': MID, 'D': DARK, 'O': OUTLINE}

def tall_grass_rows():
    """Returns the tile and a mask of the front (lower) row of tufts."""
    t = np.full((16, 16), DARK, np.uint8)
    front = np.zeros((16, 16), bool)
    for oy, off in ((0, 0), (8, 4)):
        for ox in (off, off + 8):
            for r, row in enumerate(TUFT):
                for k, ch in enumerate(row):
                    if ch != '.':
                        t[oy + r, (ox + k) % 16] = TUFT_COLORS[ch]
                        front[oy + r, (ox + k) % 16] = oy == 8
    return t, front

def tall_grass_metatile(grass):
    return tall_grass_rows()[0]

def draw_tall_grass(tiles, grass):
    t = tall_grass_metatile(grass)
    for tid, (x, y) in {16: (0, 0), 17: (8, 0), 32: (0, 8), 33: (8, 8)}.items():
        set_tile(tiles, tid, t[y:y + 8, x:x + 8])

# The grass that covers the player's legs in tall grass (field effect) is the
# front row of tufts, so it lines up with the tiles. The rustle frames keep
# Emerald's flying leaves above it.
FX_TALL_GRASS = 'graphics/field_effects/pics/tall_grass.png'
FX_INDEX = {LIGHT: 1, MID: 2, DARK: 3, OUTLINE: 5}

def draw_tall_grass_effect():
    orig, pal = read_png(FX_TALL_GRASS)
    t, front = tall_grass_rows()
    cover = np.zeros((16, 16), np.uint8)
    for y in range(10, 16):
        for x in range(16):
            if front[y, x]:
                cover[y, x] = FX_INDEX[t[y, x]]
    out = np.zeros_like(orig)
    for f in range(orig.shape[1] // 16):
        fr = out[:, f * 16:(f + 1) * 16]
        if f:
            src = orig[:, f * 16:(f + 1) * 16]
            leaves = (np.arange(16)[:, None] < 10) & np.isin(src, (1, 2))
            fr[leaves] = src[leaves]
        fr[cover > 0] = cover[cover > 0]
    write_png(FX_TALL_GRASS, out, pal)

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
    draw_tall_grass_effect()
    draw_trees(tiles, grass)
    restyle_buildings(tiles)
    restyle_ground(tiles)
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
