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


# Map section ids are stored as a u8 "met location", so there are only 0xFC of them,
# and Emerald's Hoenn list fills almost all of it. Once it is full, new Sinnoh
# sections take over Hoenn sea routes that Soul Gallery never uses: the old
# constant is renamed everywhere (C tables, Hoenn map.json files) to the new one.
MAPSEC_REUSE = ['MAPSEC_ROUTE_134', 'MAPSEC_ROUTE_133', 'MAPSEC_ROUTE_132', 'MAPSEC_ROUTE_131',
                'MAPSEC_ROUTE_130', 'MAPSEC_ROUTE_129', 'MAPSEC_ROUTE_128', 'MAPSEC_ROUTE_127',
                'MAPSEC_ROUTE_126', 'MAPSEC_ROUTE_125', 'MAPSEC_ROUTE_124', 'MAPSEC_ROUTE_122',
                'MAPSEC_UNDERWATER_124', 'MAPSEC_UNDERWATER_126', 'MAPSEC_UNDERWATER_127',
                'MAPSEC_UNDERWATER_128', 'MAPSEC_UNDERWATER_105', 'MAPSEC_UNDERWATER_125',
                'MAPSEC_UNDERWATER_129',
                # post-game (only src/region_map.c names these; renaming is safe)
                'MAPSEC_ROUTE_123', 'MAPSEC_ROUTE_121', 'MAPSEC_ROUTE_120', 'MAPSEC_ROUTE_119',
                'MAPSEC_ROUTE_118', 'MAPSEC_ROUTE_108', 'MAPSEC_ROUTE_107', 'MAPSEC_ROUTE_106',
                'MAPSEC_ROUTE_105', 'MAPSEC_UNDERWATER_SOOTOPOLIS', 'MAPSEC_UNDERWATER_SEAFLOOR_CAVERN',
                'MAPSEC_UNDERWATER_SEALED_CHAMBER']
MAPSEC_MAX = 0xFC - 1


def _rename_mapsec(old, new):
    import re
    import subprocess
    files = subprocess.run(['grep', '-rlw', old, 'src', 'include', 'data', 'asm'], cwd=ROOT,
                           capture_output=True, text=True).stdout.split()
    # generated from region_map_sections.json: drop them so make rebuilds them,
    # since renaming in place would leave them newer than the json and stale
    generated = ['src/data/region_map/region_map_entries.h', 'include/constants/region_map_sections.h']
    for rel in generated:
        if os.path.exists(os.path.join(ROOT, rel)):
            os.remove(os.path.join(ROOT, rel))
    for rel in files:
        if rel in generated:
            continue
        path = os.path.join(ROOT, rel)
        with open(path) as f:
            txt = f.read()
        txt = re.sub(r'\b%s\b' % old, new, txt)
        # the reused slot gets a plain land name-popup, not Hoenn's underwater one
        txt = re.sub(r'(\[%s\]\s*=\s*)MAPPOPUP_THEME_UNDERWATER' % new, r'\1MAPPOPUP_THEME_WOOD', txt)
        with open(path, 'w') as f:
            f.write(txt)


def add_mapsec(sec_id, name, x=None, y=None, w=1, h=1):
    data = _load(MAPSEC_JSON)
    entry = {'id': sec_id, 'name': name}
    if x is not None:
        entry.update({'x': x, 'y': y, 'width': w, 'height': h})
    secs = data['map_sections']
    for i, e in enumerate(secs):
        if e['id'] == sec_id:
            secs[i] = entry
            break
    else:
        if len(secs) < MAPSEC_MAX:
            secs.append(entry)
        else:
            ids = [e['id'] for e in secs]
            old = next((r for r in MAPSEC_REUSE if r in ids), None)
            assert old, 'out of map section ids: add more unused Hoenn sections to MAPSEC_REUSE'
            secs[ids.index(old)] = entry
            _dump(MAPSEC_JSON, data)
            _rename_mapsec(old, sec_id)
            return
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
    'SandgemTown': (84, 40, 40, 40),
    'Route202': (90, -4, 28, 44),
    'JubilifeCity': (74, -58, 60, 54),
    # Phase 3
    'Route203': (134, -42, 60, 18),
    'Route204': (90, -108, 28, 50),
    'FloaromaTown': (82, -140, 40, 32),
    'Route205': (122, -140, 40, 36),
    'EternaCity': (130, -200, 44, 40),
    # Phase 4 (Oreburgh is reached through Oreburgh Gate; placed here so Route 207 links to it)
    'OreburghCity': (230, -60, 44, 38),
    'Route207': (274, -50, 40, 22),
    'Route208': (400, -50, 50, 22),
    'HearthomeCity': (450, -64, 50, 44),
    # Phase 5: Hearthome to Veilstone
    'Route209': (500, -80, 36, 46),
    'SolaceonTown': (496, -120, 44, 40),
    'Route210': (504, -176, 28, 56),
    'Route215': (532, -178, 56, 24),
    'VeilstoneCity': (588, -196, 56, 48),
    # Phase 6: Veilstone south to Pastoria, and Route 212 back up to Hearthome
    'Route214': (604, -148, 36, 60),
    'ValorLakefront': (612, -88, 48, 40),
    'LakeValor': (660, -88, 32, 30),
    'Route213': (580, -48, 80, 28),
    'PastoriaCity': (536, -44, 44, 44),
    'Route212': (464, -20, 72, 40),
    # Phase 7: Route 210 north, Celestic, Route 211 (Mt. Coronet links east and west by warps)
    'Route210North': (504, -226, 28, 50),
    'CelesticTown': (464, -232, 40, 32),
    'Route211East': (424, -226, 40, 20),
    'Route211West': (174, -190, 40, 20),
    # Phase 8: Route 206 (Eterna south to Route 203), Route 218, Canalave
    'Route206': (164, -160, 32, 118),
    'Route218': (14, -50, 60, 24),
    'CanalaveCity': (-36, -64, 50, 50),
    # Phase 9: the snowy north (Route 216 is reached by a tunnel from Route 211 east)
    'Route216': (380, -300, 60, 24),
    'Route217': (380, -370, 30, 70),
    'AcuityLakefront': (372, -410, 46, 40),
    'LakeAcuity': (340, -404, 32, 28),
    'SnowpointCity': (372, -460, 46, 50),
    # Phase 10/11: Route 213's beach runs east as Route 222 to Sunyshore; Route 223 north to Victory Road
    'Route222': (660, -48, 70, 28),
    'SunyshoreCity': (730, -60, 50, 50),
    'Route223': (740, -130, 30, 70),
    # Post-game: the Battle Zone island (reached by ship from Snowpoint)
    'FightArea': (900, -300, 40, 36),
    'Route225': (906, -360, 30, 60),
    'SurvivalArea': (900, -396, 40, 36),
    'Route226': (940, -396, 60, 24),
    'Route227': (1000, -396, 30, 50),
    'Route228': (1000, -346, 30, 60),
    'ResortArea': (990, -286, 40, 36),
    'Route229': (975, -290, 15, 24),
    'Route230': (940, -290, 35, 20),
}


# ---------------------------------------------------------------------------
# Flags: Soul Gallery takes over Emerald's unused flag slots by name.
FLAGS_H = os.path.join(ROOT, 'include/constants/flags.h')
FLAG_POOLS = {
    # hidden items and item balls (must be >= FLAG_HIDDEN_ITEMS_START for hidden items)
    # then the free system-flag slots (0x91F and up are daily flags: never touch)
    # then the top of the old Giggleswick range (post-game)
    'items': list(range(0x264, 0x2BC)) + list(range(0x8E5, 0x91F)) + list(range(0x4C0, 0x4F0)),
    # Team Giggleswick mini bases, HQ and all-bases reward
    'giggleswick': list(range(0x493, 0x4C0)),
    # everything else (gates, one-off map states)
    'misc': list(range(0x020, 0x050)),
}


def alloc_flag(name, pool='items', comment='Soul Gallery'):
    """Rename the first free FLAG_UNUSED_0xNNN in the pool to `name`.
    Idempotent: returns the existing value if `name` is already defined."""
    import re
    s = open(FLAGS_H).read()
    m = re.search(r'#define %s\s+(?:(0x[0-9A-Fa-f]+)|\(SYSTEM_FLAGS \+ (0x[0-9A-Fa-f]+)\))' % re.escape(name), s)
    if m:
        return int(m.group(1), 16) if m.group(1) else 0x860 + int(m.group(2), 16)
    for v in FLAG_POOLS[pool]:
        pat = re.compile(r'#define FLAG_UNUSED_0x%03X\s+(0x0*%X\b|\(SYSTEM_FLAGS \+ 0x%X\))[^\n]*' % (v, v, v - 0x860))
        mm = pat.search(s)
        if mm:
            if mm.group(1).startswith('('):
                # a system-flag slot: keep it relative, SYSTEM_FLAGS moves with MAX_TRAINERS_COUNT
                val = '(SYSTEM_FLAGS + 0x%X)' % (v - 0x860)
            else:
                val = '0x%03X' % v
            s = s[:mm.start()] + '#define %-44s %s // %s' % (name, val, comment) + s[mm.end():]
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


# ---------------------------------------------------------------------------
# Connections from WORLD

def _map_json(name):
    return os.path.join(ROOT, 'data/maps', name, 'map.json')


def link_world():
    """Write map connections for every WORLD map that exists. Run after building maps."""
    from mapdef import world_connections, map_const
    present = {n: r for n, r in WORLD.items() if os.path.exists(_map_json(n))}
    conns = world_connections(present)
    for name, lst in conns.items():
        path = _map_json(name)
        with open(path) as f:
            data = json.load(f)
        data['connections'] = [{'map': map_const(o), 'offset': off, 'direction': d}
                               for (d, o, off) in sorted(lst)] or None
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)
            f.write('\n')
    return conns


def check_edges():
    """Report edge cells where one map is walkable and the connected map is not."""
    import sgmap
    from painter import layout_id
    from mapdef import world_connections
    present = {n: r for n, r in WORLD.items() if os.path.exists(_map_json(n))}
    lays = {n: sgmap.Layout.load(layout_id(n)) for n in present}

    def walk(L, x, y):
        return ((L.blocks[y][x] >> 10) & 3) == 0
    problems = []
    for a, lst in world_connections(present).items():
        ax, ay, aw, ah = present[a]
        A = lays[a]
        for (d, b, off) in lst:
            bx, by, bw, bh = present[b]
            B = lays[b]
            if d in ('up', 'down'):
                ya, yb = (0, bh - 1) if d == 'up' else (ah - 1, 0)
                for wx in range(max(ax, bx), min(ax + aw, bx + bw)):
                    if walk(A, wx - ax, ya) != walk(B, wx - bx, yb):
                        problems.append((a, d, b, 'x=%d' % (wx - ax)))
            else:
                xa, xb = (0, bw - 1) if d == 'left' else (aw - 1, 0)
                for wy in range(max(ay, by), min(ay + ah, by + bh)):
                    if walk(A, xa, wy - ay) != walk(B, xb, wy - by):
                        problems.append((a, d, b, 'y=%d' % (wy - ay)))
    return problems


# ---------------------------------------------------------------------------
# Trainers (PLACEHOLDER teams: replace freely in src/data/trainers.party)
OPP_H = os.path.join(ROOT, 'include/constants/opponents.h')
PARTY = os.path.join(ROOT, 'src/data/trainers.party')


def add_trainer(const, name, cls, pic, gender, mons, music=None, extra='', ivs=0):
    """mons: [(Species, level)]. Returns the constant. Idempotent."""
    import re
    s = open(OPP_H).read()
    if not re.search(r'#define %s\s' % const, s):
        n = int(re.search(r'#define TRAINERS_COUNT_EMERALD\s+(\d+)', s).group(1))
        mx = int(re.search(r'#define MAX_TRAINERS_COUNT_EMERALD\s+(\d+)', s).group(1))
        assert n < mx, 'out of trainer slots: raise MAX_TRAINERS_COUNT_EMERALD'
        anchor = '\n// NOTE: Because each Trainer'
        s = s.replace(anchor, '\n#define %-35s %d // Soul Gallery%s' % (const, n, anchor), 1)
        s = re.sub(r'(#define TRAINERS_COUNT_EMERALD\s+)\d+', r'\g<1>%d' % (n + 1), s)
        open(OPP_H, 'w').write(s)
    p = open(PARTY).read()
    block = '=== %s ===\nName: %s\nClass: %s\nPic: %s\nGender: %s\nMusic: %s\n%sDouble Battle: No\nAI: %s\n' % (
        const, name, cls, pic, gender, music or gender, extra, 'Basic Trainer' if ivs else 'Check Bad Move')
    for sp, lv in mons:
        block += '\n%s\nLevel: %d\nIVs: %d HP / %d Atk / %d Def / %d SpA / %d SpD / %d Spe\n' % ((sp, lv) + (ivs,) * 6)
    start = p.find('=== %s ===' % const)
    if start >= 0:
        end = p.find('\n=== ', start + 1)
        p = p[:start] + block + (p[end:] if end >= 0 else '')
    else:
        p = p.rstrip('\n') + '\n\n' + block
    open(PARTY, 'w').write(p)
    return const
