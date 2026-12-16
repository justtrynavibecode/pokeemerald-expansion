"""Region-level data for Soul Gallery: map sections, heal locations,
world placement of outdoor maps (used to compute connections)."""
import json
import os

from sgmap import ROOT

MAPSEC_JSON = os.path.join(ROOT, 'src/data/region_map/region_map_sections.json')
HEAL_JSON = os.path.join(ROOT, 'src/data/heal_locations.json')


def _load(path):
    with open(path) as f:
        return json.load(f)


def _dump(path, data):
    with open(path, 'w') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')


def add_mapsec(sec_id, name, x=None, y=None, w=1, h=1):
    data = _load(MAPSEC_JSON)
    entry = {'id': sec_id, 'name': name}
    if x is not None:
        entry.update({'x': x, 'y': y, 'width': w, 'height': h})
    for i, e in enumerate(data['map_sections']):
        if e['id'] == sec_id:
            data['map_sections'][i] = entry
            break
    else:
        data['map_sections'].append(entry)
    assert len(data['map_sections']) < 0xFD - 1, 'out of map section ids'
    _dump(MAPSEC_JSON, data)


def add_heal_location(heal_id, map_id, x, y, respawn_map, respawn_npc, respawn_x=None, respawn_y=None):
    data = _load(HEAL_JSON)
    entry = {'id': heal_id, 'map': map_id, 'x': x, 'y': y,
             'respawn_map': respawn_map, 'respawn_npc': respawn_npc}
    if respawn_x is not None:
        entry['respawn_x'] = respawn_x
        entry['respawn_y'] = respawn_y
    for i, e in enumerate(data['heal_locations']):
        if e['id'] == heal_id:
            data['heal_locations'][i] = entry
            break
    else:
        data['heal_locations'].append(entry)
    _dump(HEAL_JSON, data)


# ---------------------------------------------------------------------------
# World placement (metatiles). Every outdoor map of the region is placed on one
# big grid; touching edges become map connections automatically.
# x grows east, y grows south. Keep this in sync with the region map.
WORLD = {
    # Phase 2: starting region
    'VerityLakefront': (-26, 34, 26, 28),
    'LakeVerity': (-26, 10, 26, 24),
    'Route201': (0, 36, 84, 22),
    'TwinleafTown': (2, 58, 36, 32),
    'SandgemTown': (84, 40, 40, 36),
    'Route202': (90, -4, 28, 44),
    'JubilifeCity': (74, -58, 60, 54),
}


# ---------------------------------------------------------------------------
# Flags: Soul Gallery takes over Emerald's unused flag slots by name.
FLAGS_H = os.path.join(ROOT, 'include/constants/flags.h')
FLAG_POOLS = {
    # hidden items and item balls (must be >= FLAG_HIDDEN_ITEMS_START for hidden items)
    'items': list(range(0x264, 0x2BC)),
    # Team Giggleswick mini bases, HQ and all-bases reward
    'giggleswick': list(range(0x493, 0x4F0)),
    # everything else (gates, one-off map states)
    'misc': list(range(0x020, 0x050)),
}


def alloc_flag(name, pool='items', comment='Soul Gallery'):
    """Rename the first free FLAG_UNUSED_0xNNN in the pool to `name`.
    Idempotent: returns the existing value if `name` is already defined."""
    import re
    s = open(FLAGS_H).read()
    m = re.search(r'#define %s\s+(0x[0-9A-Fa-f]+)' % re.escape(name), s)
    if m:
        return int(m.group(1), 16)
    for v in FLAG_POOLS[pool]:
        pat = re.compile(r'#define FLAG_UNUSED_0x%03X\s+0x%03X[^\n]*' % (v, v))
        mm = pat.search(s)
        if mm:
            s = s[:mm.start()] + '#define %-44s 0x%03X // %s' % (name, v, comment) + s[mm.end():]
            open(FLAGS_H, 'w').write(s)
            return v
    raise RuntimeError('flag pool %s is full' % pool)


# ---------------------------------------------------------------------------
# Wild encounters
WILD_JSON = os.path.join(ROOT, 'src/data/wild_encounters.json')


def _mons(lst):
    return [{'min_level': a, 'max_level': b, 'species': 'SPECIES_' + s} for (s, a, b) in lst]


def set_encounters(map_id, base_label, land=None, water=None, fishing=None, rock=None,
                   land_rate=20, water_rate=4, fishing_rate=30, rock_rate=20):
    """land: 12 (species, min, max); water/rock: 5; fishing: 10 (old 2, good 3, super 5).
    Placeholder tables; tune freely later."""
    data = _load(WILD_JSON)
    grp = data['wild_encounter_groups'][0]
    entry = {'map': map_id, 'base_label': base_label}
    if land:
        assert len(land) == 12
        entry['land_mons'] = {'encounter_rate': land_rate, 'mons': _mons(land)}
    if water:
        assert len(water) == 5
        entry['water_mons'] = {'encounter_rate': water_rate, 'mons': _mons(water)}
    if rock:
        assert len(rock) == 5
        entry['rock_smash_mons'] = {'encounter_rate': rock_rate, 'mons': _mons(rock)}
    if fishing:
        assert len(fishing) == 10
        entry['fishing_mons'] = {'encounter_rate': fishing_rate, 'mons': _mons(fishing)}
    encs = grp['encounters']
    for i, e in enumerate(encs):
        if e.get('map') == map_id:
            encs[i] = entry
            break
    else:
        encs.append(entry)
    _dump(WILD_JSON, data)


def land12(*pairs):
    """Expand weighted shorthand: land12(('STARLY',2,3,4), ...) where the 4th
    number is how many of the 12 slots (slots are 20,20,10,10,10,10,5,5,4,4,1,1%)."""
    out = []
    for p in pairs:
        out += [p[:3]] * p[3]
    assert len(out) == 12, len(out)
    return out


EARLY_FISHING = [('MAGIKARP', 5, 10), ('MAGIKARP', 5, 10),
                 ('MAGIKARP', 10, 20), ('GOLDEEN', 10, 20), ('FINNEON', 10, 20),
                 ('GOLDEEN', 20, 30), ('FINNEON', 20, 30), ('GYARADOS', 20, 30),
                 ('REMORAID', 20, 30), ('GYARADOS', 25, 35)]
