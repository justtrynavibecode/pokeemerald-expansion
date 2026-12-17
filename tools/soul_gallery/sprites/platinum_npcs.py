#!/usr/bin/env python3
"""Soul Gallery NPC overhaul: Platinum NPC overworlds -> Emerald engine.

Source: tools/soul_gallery/sprites/npc_reference/platinum_npcs_sheet.png
("PKMN Platinum spritesheet - NPC's", ripped by spaceemotion; credit kept in
tools/soul_gallery/CREDITS.md). Run npc_reference/extract_npcs.py first: it
cuts the sheet into raw/npcNNN.png strips with the background removed.

This script
  1. cleans every one of the 96 characters (the upload was lossy-compressed:
     colours are re-quantised to at most 15, snapped to the GBA's 5-bit
     colour grid, nothing is scaled or redrawn),
  2. reorders the frames into the engine's 9-frame walking layout,
  3. writes the permanent library to
        graphics/object_events/pics/people/platinum/<category>/<name>.png
        graphics/object_events/palettes/platinum/<name>.pal
  4. points every Emerald/FRLG graphics info listed in REPLACE at its
     Platinum character (32x32 frames, own palette tag), and regenerates
        include/constants/event_objects_gen4.h
        src/data/object_events/object_event_graphics_gen4.h
        src/data/object_events/object_event_palettes_gen4.h
     Only characters used in REPLACE are compiled into the ROM.
  5. writes npc_reference/replacements.json for the docs and the catalog.

Frame layout of the sheet (checked by eye and by npc_reference/frame_order.py):
  9-frame columns : S, N, W, N-step1, N-step2, S-step1, S-step2, W-step1, W-step2
  12-frame columns: S, N, W, E, N1, N2, S1, S2, W1, W2, E1, E2
Engine layout     : S, N, W, S1, S2, N1, N2, W1, W2   (east = west flipped)
"""
import json
import os
import re
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
RAW = os.path.join(HERE, 'npc_reference', 'raw')
LIB = os.path.join(REPO, 'graphics/object_events/pics/people/platinum')
PALDIR = os.path.join(REPO, 'graphics/object_events/palettes/platinum')
TAG_BASE = 0x1180
KEYCOLOR = (115, 197, 164)
FEET_Y = 30  # same ground line as the player and the old Gen 4 NPCs

# id -> (name, category). Names describe the look; roles are best guesses.
CHARS = {
    0: ('goggles_teen', 'civilians'), 1: ('straw_hat_boy', 'trainers'),
    2: ('green_hair_woman', 'civilians'), 3: ('bald_heavy_man', 'civilians'),
    4: ('brown_hat_man', 'civilians'), 5: ('headband_fighter', 'trainers'),
    6: ('green_cap_girl', 'trainers'), 7: ('purple_hair_woman', 'trainers'),
    8: ('navy_hair_woman', 'civilians'), 9: ('olive_hair_boy', 'trainers'),
    10: ('blonde_bun_girl', 'children'), 11: ('blonde_woman', 'civilians'),
    12: ('green_hair_girl', 'civilians'), 13: ('headband_girl', 'trainers'),
    14: ('safari_hat_man', 'trainers'), 15: ('cowboy_hat_girl', 'trainers'),
    16: ('white_bonnet_lady', 'civilians'), 17: ('blue_cap_boy', 'trainers'),
    18: ('brown_hair_kid', 'children'), 19: ('green_cap_schoolboy', 'children'),
    20: ('green_cap_schoolgirl', 'children'), 21: ('bow_little_girl', 'children'),
    22: ('bald_old_man', 'elderly'), 23: ('brown_hair_woman_red', 'civilians'),
    24: ('brown_hair_man', 'civilians'), 25: ('waitress', 'workers'),
    26: ('tan_hair_girl', 'civilians'), 27: ('dark_hair_woman', 'civilians'),
    28: ('cameraman', 'workers'), 29: ('green_spiky_boy', 'civilians'),
    30: ('rancher', 'workers'), 31: ('cyclist_m', 'trainers'),
    32: ('cyclist_f', 'trainers'), 33: ('bearded_elder', 'elderly'),
    34: ('black_hair_woman', 'civilians'), 35: ('black_hair_woman_2', 'civilians'),
    36: ('toddler_boy', 'children'), 37: ('teal_cap_courier', 'workers'),
    38: ('red_cap_trainer', 'trainers'), 39: ('sailor', 'workers'),
    40: ('hiker', 'trainers'), 41: ('blonde_boy', 'civilians'),
    42: ('shop_clerk', 'shopkeepers'), 43: ('glasses_scientist', 'scientists'),
    44: ('old_fisherman', 'trainers'), 45: ('hardhat_worker', 'workers'),
    46: ('antenna_girl', 'trainers'), 47: ('policeman', 'workers'),
    48: ('green_cap_old_man', 'elderly'), 49: ('dark_hair_woman_white', 'civilians'),
    50: ('old_woman_sitting', 'elderly'), 51: ('kid_boy_blue', 'children'),
    52: ('kid_girl_pink', 'children'), 53: ('green_hair_boy', 'civilians'),
    54: ('hooded_man', 'trainers'), 55: ('helmet_girl', 'workers'),
    56: ('green_bandana_girl', 'trainers'), 57: ('blue_hair_girl', 'trainers'),
    58: ('brown_hair_woman_purple', 'civilians'), 59: ('purple_bun_woman', 'trainers'),
    60: ('antler_hair_woman', 'trainers'), 61: ('bald_glasses_old_man', 'elderly'),
    62: ('granny_red', 'elderly'), 63: ('gray_hair_woman', 'elderly'),
    64: ('nurse', 'nurses'), 65: ('visor_girl', 'civilians'),
    66: ('navy_hair_girl', 'children'), 67: ('brown_hair_girl_red', 'civilians'),
    68: ('brown_hair_woman_2', 'civilians'), 69: ('blue_cap_guide', 'gym_staff'),
    70: ('pink_beanie_girl', 'trainers'), 71: ('goggles_man', 'workers'),
    72: ('swimmer_m', 'trainers'), 73: ('swimmer_f', 'trainers'),
    74: ('hat_lady', 'civilians'), 75: ('green_beret_boy', 'children'),
    76: ('pink_beret_girl', 'children'), 77: ('gold_dress_girl', 'civilians'),
    78: ('bandana_boy', 'children'), 79: ('bandana_girl', 'children'),
    # 80-95 are Platinum's named characters (villain team, leaders, league).
    # Kept in the library only: they are not used for generic NPCs, and
    # Team Galactic is not part of Soul Gallery.
    80: ('special_80', 'special'), 81: ('special_81', 'special'),
    82: ('special_82', 'special'), 83: ('special_83', 'special'),
    84: ('special_84', 'special'), 85: ('special_85', 'special'),
    86: ('special_86', 'special'), 87: ('special_87', 'special'),
    88: ('special_88', 'special'), 89: ('special_89', 'special'),
    90: ('special_90', 'special'), 91: ('special_91', 'special'),
    92: ('special_92', 'special'), 93: ('special_93', 'special'),
    94: ('special_94', 'special'), 95: ('special_95', 'special'),
}

# Emerald / FRLG graphics info -> Platinum character id
REPLACE = [
    # Hoenn townsfolk
    ('Twin', 10), ('Boy1', 29), ('Girl1', 26), ('Boy2', 53), ('Girl2', 67),
    ('LittleBoy', 36), ('LittleGirl', 21), ('Boy3', 75), ('Girl3', 77),
    ('RichBoy', 41), ('Woman1', 23), ('FatMan', 3), ('PokefanF', 58),
    ('Man1', 24), ('Woman2', 8), ('ExpertM', 48), ('ExpertF', 63), ('Man2', 4),
    ('Woman3', 27), ('PokefanM', 30), ('Woman4', 68), ('Cook', 25),
    ('OldMan', 22), ('OldWoman', 62), ('Man3', 0), ('Woman5', 11),
    ('Man4', 38), ('Man5', 71), ('Mom', 49), ('GameboyKid', 51),
    ('HotSpringsOldWoman', 50), ('Teala', 34), ('RooftopSaleWoman', 35),
    ('DevonEmployee', 43), ('Artist', 74), ('ReporterM', 28), ('ReporterF', 65),
    ('MysteryEventDeliveryman', 37), ('UnionRoomAttendant', 25),
    ('LinkReceptionist', 16), ('ContestJudge', 61),
    ('Bard', 33), ('Hipster', 41), ('Trader', 4), ('Storyteller', 33), ('Giddy', 0),
    ('UnusedMauvilleOldMan1', 22), ('UnusedMauvilleOldMan2', 61),
    ('RubySapphireLittleBoy', 18),
    # Hoenn trainer classes
    ('Camper', 9), ('Picnicker', 6), ('Youngster', 17), ('BugCatcher', 1),
    ('PsychicM', 54), ('SchoolKidM', 19), ('Maniac', 14), ('HexManiac', 59),
    ('BlackBelt', 5), ('Beauty', 60), ('Scientist1', 43), ('Lass', 13),
    ('Gentleman', 61), ('Sailor', 39), ('Fisherman', 44), ('TuberF', 79),
    ('TuberM', 78), ('Hiker', 40), ('Nurse', 64), ('MartEmployee', 42),
    ('Cameraman', 28), ('Scientist2', 61), ('SwimmerM', 72), ('SwimmerF', 73),
    ('RunningTriathleteM', 53), ('RunningTriathleteF', 57), ('NinjaBoy', 18),
    # Kanto (FRLG) generic people, given different characters for variety
    ('LittleBoyFrlg', 18), ('LittleGirlFrlg', 52), ('LassFrlg', 66),
    ('YoungsterFrlg', 17), ('Woman1Frlg', 2), ('Woman3Frlg', 12), ('Boy', 75),
    ('CrushGirl', 55), ('BugCatcherFrlg', 1), ('FatManFrlg', 3),
    ('BaldingMan', 61), ('Woman2Frlg', 7), ('OldMan1', 33), ('WorkerM', 45),
    ('WorkerF', 55), ('BeautyFrlg', 16), ('Chef', 25), ('OldMan2', 48),
    ('OldWomanFrlg', 63), ('CamperFrlg', 9), ('PicnickerFrlg', 56),
    ('CooltrainerM', 38), ('CooltrainerF', 57), ('PokeManiacFrlg', 14),
    ('Channeler', 59), ('SwimmerMWater', 72), ('SwimmerFWater', 73),
    ('BlackBeltFrlg', 5), ('Scientist', 43), ('GentlemanFrlg', 74),
    ('SailorFrlg', 39), ('Captain', 39), ('Fisher', 44), ('TuberFFrlg', 79),
    ('HikerFrlg', 40), ('GymGuy', 69), ('NurseFrlg', 64), ('Man', 24),
    ('Rocker', 69), ('Clerk', 42), ('MGDeliveryman', 37),
    ('TrainerTowerDude', 38), ('CableClubReceptionist', 16),
    ('UnionRoomReceptionist', 65), ('Policeman', 47), ('GBAKid', 51),
    ('MomFrlg', 58), ('TeachyTVHost', 24), ('SittingBoy', 36),
]
BOW = {'Nurse', 'NurseFrlg'}
# built by custom_npcs/*.py, used by their own OBJ_EVENT_GFX_ ids
CUSTOM_COMPILED = ['heeraboo']  # sAnimTable_Nurse uses a 10th "bow" frame


def to_engine_order(fr):
    if len(fr) == 12:
        return [fr[0], fr[1], fr[2], fr[6], fr[7], fr[4], fr[5], fr[8], fr[9]]
    return [fr[0], fr[1], fr[2], fr[5], fr[6], fr[3], fr[4], fr[7], fr[8]]


def kmeans(cols, w, k, iters=30):
    """Weighted k-means on unique colours, k-means++ seeding (deterministic)."""
    rng = np.random.default_rng(0)
    cen = [cols[np.argmax(w)]]
    for _ in range(1, k):
        d = np.min([((cols - c) ** 2).sum(1) for c in cen], axis=0) * w
        if d.sum() == 0:
            break
        cen.append(cols[rng.choice(len(cols), p=d / d.sum())])
    cen = np.array(cen, float)
    for _ in range(iters):
        lab = np.argmin(((cols[:, None] - cen[None]) ** 2).sum(-1), 1)
        for j in range(len(cen)):
            m = lab == j
            if m.any():
                cen[j] = (cols[m] * w[m, None]).sum(0) / w[m].sum()
    lab = np.argmin(((cols[:, None] - cen[None]) ** 2).sum(-1), 1)
    return cen, lab


def quantise(frames):
    """Clean compression noise: <=15 colours on the GBA 5-bit grid."""
    px = np.concatenate([f.reshape(-1, 4) for f in frames])
    px = px[px[:, 3] > 0][:, :3].astype(float)
    cols, inv, w = np.unique(px, axis=0, return_inverse=True, return_counts=True)
    # pick the smallest k whose worst common error is small; cap at 15
    best = None
    for k in range(8, 16):
        cen, lab = kmeans(cols, w.astype(float), k)
        err = np.sqrt(((cols - cen[lab]) ** 2).sum(1))
        best = (cen, lab)
        if np.percentile(np.repeat(err, w), 98) < 28:
            break
    cen, lab = best
    snapped = np.clip(np.round(cen / 8) * 8, 0, 248).astype(int)
    # the darkest cluster is the outline: make it a clean near-black
    snapped[np.argmin(snapped.sum(1))] = np.minimum(snapped[np.argmin(snapped.sum(1))], 40)
    # merge clusters that snapped to the same colour
    uniq = []
    for c in map(tuple, snapped):
        if c not in uniq:
            uniq.append(c)
    pal = sorted(uniq, key=lambda c: -(c[0] * 3 + c[1] * 6 + c[2]))
    lut = {tuple(map(int, cols[i])): pal.index(tuple(snapped[lab[i]])) + 1 for i in range(len(cols))}
    return pal, lut


def shift(f, dy):
    out = np.zeros_like(f)
    if dy > 0:
        out[dy:] = f[:32 - dy]
    elif dy < 0:
        out[:dy] = f[-dy:]
    else:
        out = f.copy()
    return out


def bow(f):
    """Nurse bow: lower the head and shoulders by 2 px (as the old Gen 4 nurse)."""
    ys = np.where(f[:, :, 3].any(1))[0]
    top, bottom = ys.min(), ys.max()
    split = top + (bottom - top) * 2 // 3
    out = f.copy()
    out[top:split + 2] = 0
    out[top + 2:split + 2] = f[top:split]
    return out


def load_frames(cid):
    s = np.array(Image.open(os.path.join(RAW, 'npc%03d.png' % cid)).convert('RGBA'))
    s[s[:, :, 3] < 128] = 0
    return [s[32 * i:32 * i + 32] for i in range(s.shape[0] // 32)]


def convert(cid, with_bow=False):
    fr = to_engine_order(load_frames(cid))
    if with_bow:
        fr.append(bow(fr[0]))
    bottom = np.where(fr[0][:, :, 3].any(1))[0].max()
    fr = [shift(f, FEET_Y - bottom) for f in fr]
    pal, lut = quantise(fr)
    idx = np.zeros((32, 32 * len(fr)), np.uint8)
    for k, f in enumerate(fr):
        ys, xs = np.nonzero(f[:, :, 3])
        for y, x in zip(ys, xs):
            idx[y, 32 * k + x] = lut[tuple(int(v) for v in f[y, x, :3])]
    full = [KEYCOLOR] + pal + [(0, 0, 0)] * (15 - len(pal))
    im = Image.fromarray(idx, 'P')
    im.putpalette([v for c in full for v in c])
    return im, full, len(pal)


def make_dank():
    """Professor Dank in the same Gen 4 style, built from the Platinum
    scientist (043): his white headband, black shades, lavender shirt under
    the lab coat and khaki pants come from his intro picture
    (graphics/birch_speech/dank.png)."""
    im, full, _ = convert(43)
    a = np.array(im)
    full = list(full)
    LAV, KHA, KHA_D = 13, 14, 15
    full[LAV], full[KHA], full[KHA_D] = (168, 144, 216), (200, 176, 120), (144, 120, 72)
    lum = [sum(c) for c in full]
    black = min(range(1, 13), key=lambda i: lum[i])
    white = max(range(1, 13), key=lambda i: lum[i])
    grey = 4                      # (184,184,192) coat shade
    hair = {8, 9, 11}             # dark greys of the hair
    lens = {1, 2, 4}              # light glasses lenses
    rim = 10                      # dark glasses rim / face edge
    for f in range(9):
        fr = a[:, 32 * f:32 * f + 32]
        ys = np.nonzero(fr.any(1))[0]
        top, bot = ys.min(), ys.max()
        # headband across the hair just above the forehead
        for y, col in ((top + 6, white), (top + 7, grey)):
            for x in range(32):
                if fr[y, x] in hair:
                    fr[y, x] = col
        if f not in (1, 5, 6):
            # shades: fill the lenses between the rims
            for y in (top + 10, top + 11):
                xs = [x for x in range(32) if fr[y, x] == rim]
                if len(xs) > 1:
                    for x in range(min(xs), max(xs) + 1):
                        if fr[y, x] in lens:
                            fr[y, x] = black
        if f in (0, 3, 4):
            # lavender shirt in the coat opening
            for y in range(top + 15, top + 18):
                for x in range(13, 19):
                    if fr[y, x] in (7, 8):
                        fr[y, x] = LAV
        # khaki pants
        for y in (bot - 1, bot):
            for x in range(32):
                if fr[y, x] == 8:
                    fr[y, x] = KHA
                elif fr[y, x] == 9:
                    fr[y, x] = KHA_D
    out = Image.fromarray(a, 'P')
    out.putpalette([v for c in full for v in c])
    return out, full


def write_pal(path, full):
    with open(path, 'w', newline='\r\n') as fh:
        fh.write('JASC-PAL\n0100\n16\n')
        for c in full:
            fh.write('%d %d %d\n' % tuple(c))


def main():
    os.makedirs(PALDIR, exist_ok=True)
    used = {}
    for name, cid in REPLACE:
        used.setdefault(cid, set()).add(name in BOW)
    report = {'characters': {}, 'replacements': []}
    # 1-3: library (all 96 characters)
    for cid, (name, cat) in CHARS.items():
        os.makedirs(os.path.join(LIB, cat), exist_ok=True)
        im, full, ncol = convert(cid)
        im.save(os.path.join(LIB, cat, name + '.png'))
        write_pal(os.path.join(PALDIR, name + '.pal'), full)
        if True in used.get(cid, ()):  # bow variant for the nurse
            imb, fullb, _ = convert(cid, with_bow=True)
            imb.save(os.path.join(LIB, cat, name + '_bow.png'))
        report['characters'][cid] = {'name': name, 'category': cat, 'colours': ncol,
                                     'source': 'npc%03d' % cid}
    os.makedirs(os.path.join(LIB, 'custom'), exist_ok=True)
    dank, dfull = make_dank()
    dank.save(os.path.join(LIB, 'custom', 'prof_dank.png'))
    write_pal(os.path.join(PALDIR, 'prof_dank.pal'), dfull)
    CHARS['dank'] = ('prof_dank', 'custom')
    used['dank'] = {False}
    report['characters']['dank'] = {'name': 'prof_dank', 'category': 'custom', 'colours': 15,
                                    'source': 'custom (npc043 adapted)'}
    REPLACE.append(('ProfBirch', 'dank'))
    # custom characters with their own OBJ_EVENT_GFX_ ids (graphics info written by hand)
    for cname in CUSTOM_COMPILED:
        CHARS[cname] = (cname, 'custom')
        used[cname] = {False}
        report['characters'][cname] = {'name': cname, 'category': 'custom', 'colours': 15,
                                       'source': 'custom'}
    # 4: engine data for the characters in use
    gfx, pals, consts = [], [], []
    ids = sorted(used, key=str)
    for i, cid in enumerate(ids):
        name, cat = CHARS[cid]
        camel = ''.join(p.capitalize() for p in name.split('_'))
        tag = 'OBJ_EVENT_PAL_TAG_PLAT_' + name.upper()
        consts.append(f'#define {tag:<50} 0x{TAG_BASE + i:04X}')
        variants = [('', name)]
        if True in used[cid]:
            variants.append(('Bow', name + '_bow'))
        for suf, fname in variants:
            gfx.append(f'const u32 gObjectEventPic_Plat_{camel}{suf}[] = INCGFX_U32("graphics/object_events/pics/people/platinum/{cat}/{fname}.png", ".4bpp", "-mwidth 4 -mheight 4");')
            gfx.append(f'static const struct SpriteFrameImage sPicTable_Plat_{camel}{suf}[] = {{ overworld_ascending_frames(gObjectEventPic_Plat_{camel}{suf}, 4, 4), }};')
        gfx.append(f'const u16 gObjectEventPal_Plat_{camel}[] = INCGFX_U16("graphics/object_events/palettes/platinum/{name}.pal", ".gbapal");')
        pals.append(f'    {{gObjectEventPal_Plat_{camel}, {tag}}},')
    hdr = '// Generated by tools/soul_gallery/sprites/platinum_npcs.py - do not edit\n'
    open(f'{REPO}/include/constants/event_objects_gen4.h', 'w').write(
        hdr + '#ifndef GUARD_CONSTANTS_EVENT_OBJECTS_GEN4_H\n#define GUARD_CONSTANTS_EVENT_OBJECTS_GEN4_H\n\n'
        + '\n'.join(consts) + '\n\n#endif // GUARD_CONSTANTS_EVENT_OBJECTS_GEN4_H\n')
    open(f'{REPO}/src/data/object_events/object_event_graphics_gen4.h', 'w').write(hdr + '\n'.join(gfx) + '\n')
    open(f'{REPO}/src/data/object_events/object_event_palettes_gen4.h', 'w').write(hdr + '\n'.join(pals) + '\n')

    p = f'{REPO}/src/data/object_events/object_event_graphics_info.h'
    s = open(p).read()
    for gname, cid in REPLACE:
        name, cat = CHARS[cid]
        camel = ''.join(q.capitalize() for q in name.split('_'))
        m = re.search(r'const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_%s = \{.*?\n\};' % gname, s, re.S)
        assert m, gname
        b = old = m.group(0)
        anims = re.search(r'\.anims = (\w+)', b).group(1)
        assert anims in ('sAnimTable_Standard', 'sAnimTable_Nurse'), (gname, anims)
        suf = 'Bow' if gname in BOW else ''
        b = re.sub(r'\.paletteTag = \w+,', f'.paletteTag = OBJ_EVENT_PAL_TAG_PLAT_{name.upper()},', b)
        b = re.sub(r'\.size = \d+,', '.size = 512,', b)
        b = re.sub(r'\.width = \d+,', '.width = 32,', b)
        b = re.sub(r'\.height = \d+,', '.height = 32,', b)
        b = re.sub(r'\.oam = &gObjectEventBaseOam_\w+,', '.oam = &gObjectEventBaseOam_32x32,', b)
        b = re.sub(r'\.subspriteTables = sOamTables_\w+,', '.subspriteTables = sOamTables_32x32,', b)
        b = re.sub(r'\.images = sPicTable_\w+,', f'.images = sPicTable_Plat_{camel}{suf},', b)
        b = re.sub(r'\.compressionMode = \w+,', '.compressionMode = OBJECT_EVENT_COMPRESSION_NONE,', b)
        s = s[:m.start()] + b + s[m.end():]
        report['replacements'].append({
            'graphics_info': gname, 'platinum_id': 'npc%03d' % cid if isinstance(cid, int) else cid, 'name': name,
            'file': f'graphics/object_events/pics/people/platinum/{cat}/{name}{"_bow" if suf else ""}.png',
            'changed': b != old})
    open(p, 'w').write(s)
    json.dump(report, open(os.path.join(HERE, 'npc_reference', 'replacements.json'), 'w'), indent=1)
    print(len(CHARS), 'characters in the library,', len(ids), 'compiled,', len(REPLACE), 'graphics infos replaced')


if __name__ == '__main__':
    main()
