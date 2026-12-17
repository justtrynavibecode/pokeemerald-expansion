#!/usr/bin/env python3
"""SUPERSEDED by platinum_npcs.py (Platinum NPC sheet). Kept for history.

Swap Emerald's townsfolk and trainer overworlds for Gen 4 ones.

Usage: gen4_npcs.py PACK_DIR
PACK_DIR holds VanillaSunshine's "Gen 4 OWs v1.5" RPG Maker sheets (256x256,
4 rows down/left/right/up x 4 frames, drawn at 2x). Each sheet is cut into
the game's 9 walking frames at 32x32, given its own 16 color palette and a
palette tag, and the matching ObjectEventGraphicsInfo is pointed at it.
Credits: see tools/soul_gallery/CREDITS.md.
"""
import os, re, sys
import numpy as np
from PIL import Image

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
PACK = sys.argv[1]
TAG_BASE = 0x1180

# Emerald graphics info -> sheet in the pack
MAP = [
    ('Twin', 'trchar174'), ('Boy1', 'NPC 05'), ('Girl1', 'NPC 03'), ('Boy2', 'NPC 30'),
    ('Girl2', 'NPC 22'), ('LittleBoy', 'NPC 02'), ('LittleGirl', 'NPC 31'), ('Boy3', 'NPC 90'),
    ('Girl3', 'NPC 28'), ('RichBoy', 'trchar81'), ('Woman1', 'NPC 04'), ('FatMan', 'NPC 06'),
    ('PokefanF', 'trchar136'), ('Man1', 'NPC 07'), ('Woman2', 'NPC 14'), ('ExpertM', 'trchar146'),
    ('ExpertF', 'trchar144'), ('Man2', 'NPC 17'), ('Woman3', 'NPC 08'), ('PokefanM', 'trchar134'),
    ('Woman4', 'NPC 25'), ('Cook', 'trchar140'), ('OldMan', 'NPC 10'), ('OldWoman', 'NPC 11'),
    ('Camper', 'trchar018'), ('Picnicker', 'trchar019'), ('Man3', 'NPC 13'), ('Woman5', 'NPC 32'),
    ('Youngster', 'trchar005'), ('BugCatcher', 'trchar016'), ('PsychicM', 'trchar069'),
    ('SchoolKidM', 'trchar011'), ('Maniac', 'trchar116'), ('HexManiac', 'trchar054'),
    ('BlackBelt', 'trchar034'), ('Beauty', 'trchar062'), ('Scientist1', 'trchar049'),
    ('Lass', 'trchar014'), ('Gentleman', 'trchar142'), ('Sailor', 'NPC 12'),
    ('Fisherman', 'trchar092'), ('TuberF', 'trchar025'), ('TuberM', 'trchar024'),
    ('Hiker', 'trchar044'), ('Man4', 'NPC 15'), ('Man5', 'NPC 01'), ('MartEmployee', 'NPC 20'),
    ('Cameraman', 'trchar065'), ('Scientist2', 'trchar048'), ('Mom', 'NPC 19'),
    ('GameboyKid', 'NPC 27'), ('HotSpringsOldWoman', 'NPC 21'), ('Nurse', 'NPC 16'),
]
NURSE = {'Nurse'}
KEYCOLOR = (115, 197, 164)

def native(path):
    a = np.array(Image.open(path).convert('RGBA'))
    a[a[:, :, 3] < 128] = 0
    for oy in (0, 1):
        for ox in (0, 1):
            b = a[oy:, ox:]
            h, w = (b.shape[0] // 2) * 2, (b.shape[1] // 2) * 2
            b = b[:h, :w]
            if (b[0::2, 0::2] == b[1::2, 1::2]).all() and (b[0::2, 0::2] == b[0::2, 1::2]).all():
                out = np.zeros((128, 128, 4), np.uint8)
                n = b[0::2, 0::2]
                out[:n.shape[0], :n.shape[1]] = n[:128, :128]
                return out
    return a[0::2, 0::2]

def cut(n, row, col):
    return n[row * 32:(row + 1) * 32, col * 32:(col + 1) * 32].copy()

def shift(f, dy):
    out = np.zeros_like(f)
    if dy >= 0:
        out[dy:] = f[:32 - dy]
    else:
        out[:dy] = f[-dy:]
    return out

def bow(f):
    """Nurse bow: lower the head and shoulders by 2 px."""
    ys = np.where(f[:, :, 3].any(1))[0]
    top, bottom = ys.min(), ys.max()
    split = top + (bottom - top) * 2 // 3
    out = f.copy()
    out[top:split + 2] = 0
    out[top + 2:split + 2] = f[top:split]
    return out

def reduce_colors(frames, limit=15):
    px = np.concatenate([f.reshape(-1, 4) for f in frames])
    px = px[px[:, 3] > 0][:, :3]
    cols, counts = np.unique(px, axis=0, return_counts=True)
    cols = [tuple(int(v) for v in c) for c in cols]
    counts = dict(zip(cols, counts.tolist()))
    remap = {c: c for c in cols}
    while len(counts) > limit:
        keys = list(counts)
        best = None
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                d = sum((keys[i][k] - keys[j][k]) ** 2 for k in range(3))
                if best is None or d < best[0]:
                    best = (d, keys[i], keys[j])
        _, a, b = best
        keep, drop = (a, b) if counts[a] >= counts[b] else (b, a)
        counts[keep] += counts.pop(drop)
        for c, t in remap.items():
            if t == drop:
                remap[c] = keep
    pal = sorted(counts, key=lambda c: -(c[0] * 3 + c[1] * 6 + c[2]))
    return pal, remap

def convert(name, sheet):
    n = native(os.path.join(PACK, sheet + '.png'))
    D, L, U = 0, 1, 3
    frames = [cut(n, D, 0), cut(n, U, 0), cut(n, L, 0),
              cut(n, D, 1), cut(n, D, 3), cut(n, U, 1), cut(n, U, 3), cut(n, L, 1), cut(n, L, 3)]
    if name in NURSE:
        frames.append(bow(frames[0]))
    bottom = np.where(frames[0][:, :, 3].any(1))[0].max()
    frames = [shift(f, 30 - bottom) for f in frames]
    pal, remap = reduce_colors(frames)
    lut = {c: i + 1 for i, c in enumerate(pal)}
    idx = np.zeros((32, 32 * len(frames)), np.uint8)
    for k, f in enumerate(frames):
        for y in range(32):
            for x in range(32):
                if f[y, x, 3]:
                    idx[y, k * 32 + x] = lut[remap[tuple(int(v) for v in f[y, x, :3])]]
    full = [KEYCOLOR] + pal + [(0, 0, 0)] * (15 - len(pal))
    im = Image.fromarray(idx, 'P')
    im.putpalette([v for c in full for v in c])
    snake = re.sub(r'(?<!^)(?=[A-Z])', '_', name).lower()
    im.save(f'{REPO}/graphics/object_events/pics/people/gen4/{snake}.png')
    with open(f'{REPO}/graphics/object_events/palettes/gen4/{snake}.pal', 'w', newline='\r\n') as fh:
        fh.write('JASC-PAL\n0100\n16\n')
        for c in full:
            fh.write('%d %d %d\n' % c)
    return snake, len(frames)

def main():
    os.makedirs(f'{REPO}/graphics/object_events/pics/people/gen4', exist_ok=True)
    os.makedirs(f'{REPO}/graphics/object_events/palettes/gen4', exist_ok=True)
    gfx, pals, consts = [], [], []
    for i, (name, sheet) in enumerate(MAP):
        snake, nframes = convert(name, sheet)
        tag = 'OBJ_EVENT_PAL_TAG_G4_' + snake.upper()
        consts.append(f'#define {tag:<41} 0x{TAG_BASE + i:04X}')
        gfx.append(f'const u32 gObjectEventPic_G4_{name}[] = INCGFX_U32("graphics/object_events/pics/people/gen4/{snake}.png", ".4bpp", "-mwidth 4 -mheight 4");')
        gfx.append(f'const u16 gObjectEventPal_G4_{name}[] = INCGFX_U16("graphics/object_events/palettes/gen4/{snake}.pal", ".gbapal");')
        gfx.append(f'static const struct SpriteFrameImage sPicTable_G4_{name}[] = {{ overworld_ascending_frames(gObjectEventPic_G4_{name}, 4, 4), }};')
        pals.append(f'    {{gObjectEventPal_G4_{name}, {tag}}},')
        print(f'{name:<20} <- {sheet:<10} {nframes} frames')
    hdr = '// Generated by tools/soul_gallery/sprites/gen4_npcs.py\n'
    open(f'{REPO}/include/constants/event_objects_gen4.h', 'w').write(
        hdr + '#ifndef GUARD_CONSTANTS_EVENT_OBJECTS_GEN4_H\n#define GUARD_CONSTANTS_EVENT_OBJECTS_GEN4_H\n\n'
        + '\n'.join(consts) + '\n\n#endif // GUARD_CONSTANTS_EVENT_OBJECTS_GEN4_H\n')
    open(f'{REPO}/src/data/object_events/object_event_graphics_gen4.h', 'w').write(hdr + '\n'.join(gfx) + '\n')
    open(f'{REPO}/src/data/object_events/object_event_palettes_gen4.h', 'w').write(hdr + '\n'.join(pals) + '\n')

    # point each graphics info at its Gen 4 sheet
    p = f'{REPO}/src/data/object_events/object_event_graphics_info.h'
    s = open(p).read()
    for name, _ in MAP:
        snake = re.sub(r'(?<!^)(?=[A-Z])', '_', name).lower()
        m = re.search(r'const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_%s = \{.*?\};' % name, s, re.S)
        assert m, name
        b = m.group(0)
        b = re.sub(r'\.paletteTag = \w+,', f'.paletteTag = OBJ_EVENT_PAL_TAG_G4_{snake.upper()},', b)
        b = re.sub(r'\.size = \d+,', '.size = 512,', b)
        b = re.sub(r'\.width = \d+,', '.width = 32,', b)
        b = re.sub(r'\.height = \d+,', '.height = 32,', b)
        b = re.sub(r'\.oam = &gObjectEventBaseOam_\w+,', '.oam = &gObjectEventBaseOam_32x32,', b)
        b = re.sub(r'\.subspriteTables = sOamTables_\w+,', '.subspriteTables = sOamTables_32x32,', b)
        b = re.sub(r'\.images = sPicTable_\w+,', f'.images = sPicTable_G4_{name},', b)
        b = re.sub(r'\.compressionMode = \w+,', '.compressionMode = OBJECT_EVENT_COMPRESSION_NONE,', b)
        s = s[:m.start()] + b + s[m.end():]
    open(p, 'w').write(s)

if __name__ == '__main__':
    main()
