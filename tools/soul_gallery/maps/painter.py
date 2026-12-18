"""Paint new outdoor/indoor layouts out of Emerald metatiles.

Usage sketch:
    p = Painter('TwinleafTown', 28, 24, 'gTileset_General', 'gTileset_Petalburg')
    p.forest(0, 0, 28, 4)            # tree border
    p.sand_rect(12, 0, 3, 10)        # dirt path
    p.stamp('house_red', 4, 8)       # building copied from an existing map
    p.resolve()                      # auto-tiles trees / paths / ponds
    p.save()                         # data/layouts/TwinleafTown/{map,border}.bin

Auto-tiling rules were read off Emerald's own maps (see sgmap dumps), so
joins look exactly like hand-made Emerald maps and stay editable in Porymap.
"""
import json
import os
import struct

import sgmap
from sgmap import ROOT, Layout

# ---------------------------------------------------------------------------
# Primary "general" metatiles

GRASS = 0x001
GRASS_BANK = 0x002      # grass with a pond bank along its top edge
SIGN = 0x003
FLOWER = 0x004
TALL_GRASS = 0x00D
SAND = {'tl': 0x118, 't': 0x119, 'tr': 0x11A, 'l': 0x120, 'c': 0x121, 'r': 0x122,
        'bl': 0x128, 'b': 0x129, 'br': 0x12A}
POND = {'tl': 0x0B0, 't': 0x0B1, 'tr': 0x0B2, 'l': 0x0B8, 'c': 0x0A1, 'r': 0x0BA,
        'in_tr': 0x0C2}
SEA = 0x170
# beach shoreline pieces (General). Water-side pieces are surfable water cells.
SHORE_WATER = {'sand_e': 0x123, 'sand_w': 0x125, 'sand_n': 0x12C, 'sand_ne': 0x145, 'sand_nw': 0x146,
               'diag_ne': 0x12B, 'diag_nw': 0x12D, 'diag_se': 0x11B, 'diag_sw': 0x11D}
SHORE_SAND = {'water_n': 0x11C, 'diag_nw': 0x13D, 'diag_ne': 0x13E, 'c': 0x124}
LEDGE = {'l': 0x0D5, 'm': 0x087, 'r': 0x0D6}   # jump south
TREE = {'crownL': 0x1D4, 'crownR': 0x1D5, 'crownL_open': 0x1D6, 'crownR_open': 0x1D7,
        'trunkL': 0x1DC, 'trunkR': 0x1DD, 'trunkL_end': 0x1E4, 'trunkR_end': 0x1E5,
        'trunkL_end_open': 0x1E6, 'trunkR_end_open': 0x1E7,
        'tipL': 0x1CE, 'tipR': 0x1CF, 'tipL_tall': 0x1C6, 'tipR_tall': 0x1C7}

# Fallarbor (dirt town) variants: dirt path and leafy trees drawn on dirt
DIRT = 0x279
DIRT_TUFT = 0x29F
SAND_FALLARBOR = {'tl': 0x2E8, 't': 0x2E9, 'tr': 0x2EA, 'l': 0x2F0, 'c': 0x2F1, 'r': 0x2F2,
                  'bl': 0x2F8, 'b': 0x2F9, 'br': 0x2FA}
TREE_FALLARBOR = {'crownL': 0x206, 'crownR': 0x207, 'crownL_open': 0x206, 'crownR_open': 0x207,
                  'trunkL': 0x26B, 'trunkR': 0x26C, 'trunkL_end': 0x273, 'trunkR_end': 0x274,
                  'trunkL_end_open': 0x273, 'trunkR_end_open': 0x274}

# Rocky mountain wall from the General primary (Route 116), usable with any
# secondary tileset. A wall is mountain top rows, then a 3-row cliff face.
MOUNTAIN_TOP = 0x071
MOUNTAIN_FACE = (0x07C, 0x0A9, 0x091)
CAVE_MOUTH = 0x0A7

# Named stamps: (source layout, x, y, w, h, door offset or None)
STAMPS = {
    # two-storey house with an upstairs (Littleroot style), door on the right
    'house2f_r': ('LAYOUT_LITTLEROOT_TOWN', 2, 4, 5, 5, (3, 4)),
    # same house, door on the left
    'house2f_l': ('LAYOUT_LITTLEROOT_TOWN', 13, 4, 5, 5, (1, 4)),
    # red roof houses from the primary tileset
    'house_red4': ('LAYOUT_PETALBURG_CITY', 9, 16, 4, 4, (1, 3)),
    'house_red5': ('LAYOUT_PETALBURG_CITY', 5, 2, 5, 4, (2, 3)),
    'house_red4b': ('LAYOUT_PETALBURG_CITY', 19, 21, 4, 4, (1, 3)),
    'pokecenter': ('LAYOUT_PETALBURG_CITY', 19, 13, 4, 4, (1, 3)),
    'mart': ('LAYOUT_MAUVILLE_CITY', 22, 11, 4, 4, (1, 3)),
    'lab': ('LAYOUT_LITTLEROOT_TOWN', 3, 12, 7, 5, (4, 4)),
}


class Painter:
    def __init__(self, name, w, h, primary='gTileset_General', secondary='gTileset_Petalburg',
                 fill=GRASS, border=None):
        self.name = name
        self.w, self.h = w, h
        self.primary, self.secondary = primary, secondary
        self.meta = load_meta(secondary)
        base = self.meta.get('base', secondary)
        self.defaults = dict(sgmap.learned_defaults(primary, base))
        for k, v in self.meta.get('coll', {}).items():
            self.defaults[int(k)] = tuple(v)
        self.blocks = [[0] * w for _ in range(h)]
        self.locked = [[False] * w for _ in range(h)]
        self.trees = set()
        self.sand = set()
        self.pond = set()
        self.tall = set()
        self.beach = set()
        self.sea = set()
        self.doors = {}
        self.edge_trees_continue = False   # set when the map below starts with trees
        self.sand_tiles = SAND
        self.tree_tiles = TREE
        self.border = border or [[TREE['crownL'], TREE['crownR']], [TREE['trunkL'], TREE['trunkR']]]
        self.fill(0, 0, w, h, fill)

    # -- low level -----------------------------------------------------------
    def inb(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h

    def pack(self, mid, coll=None, elev=None):
        dc, de = self.defaults.get(mid, (0, 3))
        if coll is None:
            coll = dc
        if elev is None:
            elev = de
        return (mid & 0x3FF) | ((coll & 3) << 10) | ((elev & 0xF) << 12)

    def put(self, x, y, mid, coll=None, elev=None, lock=False):
        if not self.inb(x, y):
            return
        if self.locked[y][x] and not lock:
            return
        self.blocks[y][x] = self.pack(mid, coll, elev)
        if lock:
            self.locked[y][x] = True

    def put_raw(self, x, y, val, lock=True):
        if self.inb(x, y):
            self.blocks[y][x] = val
            if lock:
                self.locked[y][x] = True

    def fill(self, x, y, w, h, mid, coll=None, elev=None):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.put(xx, yy, mid, coll, elev)

    def mid(self, x, y):
        return self.blocks[y][x] & 0x3FF

    def block(self, x, y, coll=None, elev=None):
        """Mark cells impassable (or change elevation) without changing art."""
        if self.inb(x, y):
            v = self.blocks[y][x]
            if coll is not None:
                v = (v & ~0x0C00) | ((coll & 3) << 10)
            if elev is not None:
                v = (v & ~0xF000) | ((elev & 0xF) << 12)
            self.blocks[y][x] = v

    # -- stamps ---------------------------------------------------------------
    def stamp_rect(self, layout_id, sx, sy, w, h, dx, dy, skip_mids=(), walk_elev=None):
        src = Layout.load(layout_id)
        base = self.meta.get('base', self.secondary)
        assert (src.primary, src.secondary) in ((self.primary, self.secondary), (self.primary, base)) or \
            all(src.mid(sx + i, sy + j) < 512 for i in range(w) for j in range(h)), \
            'stamp from %s uses another secondary tileset' % layout_id
        for j in range(h):
            for i in range(w):
                v = src.blocks[sy + j][sx + i]
                if (v & 0x3FF) in skip_mids:
                    continue
                if walk_elev is not None and not (v & 0x0C00) and (v >> 12) not in (0, 15):
                    v = (v & 0x0FFF) | (walk_elev << 12)
                self.put_raw(dx + i, dy + j, v)

    def named(self, name):
        return self.meta['names'][name]

    def stamp(self, name, dx, dy, door_to=None):
        if name in self.meta.get('stamps', {}):
            st = self.meta['stamps'][name]
            for j, row in enumerate(st['blocks']):
                for i, v in enumerate(row):
                    if v is not None:
                        self.put_raw(dx + i, dy + j, v)
            door = st.get('door')
            if door:
                return (dx + door[0], dy + door[1])
            return None
        lid, sx, sy, w, h, door = STAMPS[name]
        self.stamp_rect(lid, sx, sy, w, h, dx, dy)
        if door:
            d = (dx + door[0], dy + door[1])
            self.doors[name + '@%d,%d' % (dx, dy)] = d
            return d
        return None

    # -- masks ----------------------------------------------------------------
    def mountain_wall(self, x0, x1, y_top, y_face, caves=()):
        """Mountain from y_top down to a cliff face on rows y_face..y_face+2.
        caves: x positions of cave mouths in the bottom face row."""
        for x in range(x0, x1 + 1):
            for y in range(y_top, y_face):
                self.put(x, y, MOUNTAIN_TOP, 1, 0, lock=True)
            for k, m in enumerate(MOUNTAIN_FACE):
                self.put(x, y_face + k, m, 1, 0, lock=True)
        for cx in caves:
            self.put(cx, y_face + 2, CAVE_MOUTH, 0, 0, lock=True)

    def mountain_left_end(self, x, y_face):
        """Round off the west end of a mountain_wall starting at column x
        (copies the end of the Route 116 cliff, 5 columns wide)."""
        top = y_face - 6
        self.stamp_rect('LAYOUT_ROUTE116', 41, max(0, -top), 5, 9 - max(0, -top), x, max(0, top), walk_elev=3)
        for j in range(9 - max(0, -top)):
            for i in range(5):
                if self.inb(x + i, max(0, top) + j):
                    self.locked[max(0, top) + j][x + i] = True

    def canopy(self, x, y, w, h, bottom_edge=True):
        """Dense forest canopy (Route 104 / Petalburg Woods style), blocked.
        The last row gets the leafy bottom edge."""
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                m = 0x0C7
                if bottom_edge and yy == y + h - 1:
                    m = 0x017 if (xx % 2 == 0) else 0x016
                self.put(xx, yy, m, 1, 0, lock=True)

    def forest_entrance_south(self, x, y):
        """2-wide woods entrance entered by walking NORTH; warp tiles are (x,y),(x+1,y)."""
        self.stamp_rect('LAYOUT_ROUTE104', 10, 37, 2, 3, x, y - 1, walk_elev=3)

    def forest_entrance_north(self, x, y):
        """2-wide woods entrance entered by walking SOUTH; warp tiles are (x,y),(x+1,y)."""
        self.stamp_rect('LAYOUT_ROUTE104', 10, 29, 2, 3, x, y - 1, walk_elev=3)

    def tree(self, x, y):
        self.trees.add((x, y))

    def forest(self, x, y, w, h):
        """Fill a rectangle with packed trees (anchors every 2 cells)."""
        for yy in range(y, y + h, 2):
            for xx in range(x, x + w, 2):
                self.trees.add((xx, yy))

    def clear_trees(self, x, y, w, h):
        for (tx, ty) in list(self.trees):
            if x - 1 <= tx < x + w and y - 1 <= ty < y + h:
                self.trees.discard((tx, ty))

    def sand_rect(self, x, y, w, h):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.sand.add((xx, yy))

    def pond_rect(self, x, y, w, h):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.pond.add((xx, yy))

    def ledge(self, x0, x1, y):
        """A one-way ledge you can jump down (south) from y-1 to y+1."""
        for x in range(x0, x1 + 1):
            m = LEDGE['l'] if x == x0 else LEDGE['r'] if x == x1 else LEDGE['m']
            self.put(x, y, m)

    def beach_rect(self, x, y, w, h):
        """Beach sand: grass edges like a path, shoreline where it meets sea."""
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.beach.add((xx, yy))
                self.sand.add((xx, yy))

    def sea_rect(self, x, y, w, h):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.sea.add((xx, yy))

    def tall_rect(self, x, y, w, h):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.tall.add((xx, yy))

    # -- auto tiling ------------------------------------------------------------
    def _resolve_sand(self):
        S = self.sand | self.sea
        def has(x, y):
            return (x, y) in S or not self.inb(x, y)
        for (x, y) in self.sand:
            if not self.inb(x, y):
                continue
            n, s, w_, e = has(x, y - 1), has(x, y + 1), has(x - 1, y), has(x + 1, y)
            if not n:
                k = 'tl' if not w_ else 'tr' if not e else 't'
            elif not s:
                k = 'bl' if not w_ else 'br' if not e else 'b'
            else:
                k = 'l' if not w_ else 'r' if not e else 'c'
            self.put(x, y, self.sand_tiles[k])

    def _resolve_pond(self):
        P = self.pond
        def has(x, y):
            return (x, y) in P or not self.inb(x, y)
        for (x, y) in P:
            if not self.inb(x, y):
                continue
            n, w_, e = has(x, y - 1), has(x - 1, y), has(x + 1, y)
            if not n:
                k = 'tl' if not w_ else 'tr' if not e else 't'
            elif not w_:
                k = 'l'
            elif not e:
                k = 'r'
            elif not has(x + 1, y - 1):
                k = 'in_tr'
            else:
                k = 'c'
            self.put(x, y, POND[k], 0, 1)
            if not has(x, y + 1) and self.mid(x, y + 1) in (GRASS, FLOWER, TALL_GRASS):
                self.put(x, y + 1, GRASS_BANK)

    def _resolve_beach(self):
        B, W = self.beach, self.sea
        sea_or_out = lambda x, y: (x, y) in W
        for (x, y) in B:
            if not self.inb(x, y):
                continue
            if self.mid(x, y) != self.sand_tiles['c']:
                continue          # keeps its grass edge
            if sea_or_out(x, y - 1):
                m = SHORE_SAND['water_n']
            elif sea_or_out(x - 1, y - 1):
                m = SHORE_SAND['diag_nw']
            elif sea_or_out(x + 1, y - 1):
                m = SHORE_SAND['diag_ne']
            else:
                m = SHORE_SAND['c']
            self.put(x, y, m)
        land = lambda x, y: (x, y) in B
        for (x, y) in W:
            if not self.inb(x, y):
                continue
            n, w_, e = land(x, y - 1), land(x - 1, y), land(x + 1, y)
            if n and e:
                k = 'sand_ne'
            elif n and w_:
                k = 'sand_nw'
            elif n:
                k = 'sand_n'
            elif e:
                k = 'sand_e'
            elif w_:
                k = 'sand_w'
            elif land(x + 1, y - 1):
                k = 'diag_ne'
            elif land(x - 1, y - 1):
                k = 'diag_nw'
            elif land(x + 1, y + 1):
                k = 'diag_se'
            elif land(x - 1, y + 1):
                k = 'diag_sw'
            else:
                self.put(x, y, SEA)
                continue
            self.put(x, y, SHORE_WATER[k])

    def _resolve_tall(self):
        for (x, y) in self.tall:
            self.put(x, y, TALL_GRASS)

    def _resolve_trees(self):
        crownL, crownR, trunkL, trunkR = set(), set(), set(), set()
        for (x, y) in self.trees:
            crownL.add((x, y)); crownR.add((x + 1, y))
            trunkL.add((x, y + 1)); trunkR.add((x + 1, y + 1))
        crown = crownL | crownR
        trunk = trunkL | trunkR
        T = self.tree_tiles
        for (x, y) in crownL:
            self.put(x, y, T['crownL'] if (x - 1, y) in crownR else T['crownL_open'], 1, 0)
        for (x, y) in crownR:
            self.put(x, y, T['crownR'] if (x + 1, y) in crownL else T['crownR_open'], 1, 0)
        edge = self.edge_trees_continue
        for (x, y) in trunkL:
            if (x, y + 1) in crown or (edge and y + 1 == self.h):
                m = T['trunkL']
            elif (x - 1, y) in trunk:
                m = T['trunkL_end']
            else:
                m = T['trunkL_end_open']
            self.put(x, y, m, 1, 0)
        for (x, y) in trunkR:
            if (x, y + 1) in crown or (edge and y + 1 == self.h):
                m = T['trunkR']
            elif (x + 1, y) in trunk:
                m = T['trunkR_end']
            else:
                m = T['trunkR_end_open']
            self.put(x, y, m, 1, 0)
        # crown tips poking into the cell above
        for (x, y) in (crownL | crownR) if 'tipL' in T else ():
            above = (x, y - 1)
            if above in crown or above in trunk or not self.inb(*above):
                continue
            left = (x, y) in crownL
            m = self.mid(*above)
            if m in (GRASS, FLOWER):
                self.put(above[0], above[1], T['tipL'] if left else T['tipR'])
            elif m == TALL_GRASS:
                self.put(above[0], above[1], T['tipL_tall'] if left else T['tipR_tall'])

    def resolve(self):
        self._resolve_sand()
        self._resolve_beach()
        self._resolve_tall()
        self._resolve_pond()
        self._resolve_trees()

    # -- output -------------------------------------------------------------------
    def layout(self):
        return Layout(self.w, self.h, self.primary, self.secondary,
                      [row[:] for row in self.blocks], self.border, self.name)

    def render(self, path, scale=1, grid=False, marks=None, coll=False):
        img = sgmap.render_layout(self.layout(), scale=scale, grid=grid, marks=marks,
                                  coll_overlay=coll)
        img.save(path)
        return path

    def save(self):
        save_layout(self.name, self.w, self.h, self.primary, self.secondary,
                    self.blocks, [[self.pack(m) for m in row] for row in self.border])


def load_meta(secondary):
    name = secondary.replace('gTileset_', '')
    path = os.path.join(os.path.dirname(__file__), 'tilesets', name + '.json')
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {}


def copy_layout(src_layout_id, new_name, edits=None):
    """Copy an existing layout under a new name (optionally editing blocks).
    edits: list of (x, y, block_value_or_mid), or (x, y, block_value, True) to write the
    value as it is (needed for a passable elevation-0 tile, whose value is under 0x400)."""
    L = Layout.load(src_layout_id)
    blocks = [row[:] for row in L.blocks]
    for e in edits or []:
        (x, y, v), raw = e[:3], len(e) > 3 and e[3]
        if v < 0x400 and not raw:
            v = (blocks[y][x] & ~0x3FF) | v
        blocks[y][x] = v
    save_layout(new_name, L.w, L.h, L.primary, L.secondary, blocks, L.border)
    return layout_id(new_name)


def save_layout(name, w, h, primary, secondary, blocks, border):
    d = os.path.join(ROOT, 'data/layouts', name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'map.bin'), 'wb') as f:
        for row in blocks:
            f.write(struct.pack('<%dH' % w, *row))
    with open(os.path.join(d, 'border.bin'), 'wb') as f:
        for row in border:
            f.write(struct.pack('<%dH' % len(row), *row))
    register_layout(name, w, h, primary, secondary)


def layout_id(name):
    import re
    s = re.sub(r'(?<=[a-z])(?=[A-Z])', '_', name)
    s = re.sub(r'(?<=[A-Za-z])(?=[0-9])', '', s)
    return 'LAYOUT_' + s.upper()


def register_layout(name, w, h, primary, secondary, lid=None):
    path = os.path.join(ROOT, 'data/layouts/layouts.json')
    with open(path) as f:
        data = json.load(f)
    lid = lid or layout_id(name)
    entry = {
        'id': lid,
        'name': name + '_Layout',
        'width': w,
        'height': h,
        'primary_tileset': primary,
        'secondary_tileset': secondary,
        'border_filepath': 'data/layouts/%s/border.bin' % name,
        'blockdata_filepath': 'data/layouts/%s/map.bin' % name,
        'layout_version': 'emerald',
    }
    for i, l in enumerate(data['layouts']):
        if l.get('name') == entry['name']:
            data['layouts'][i] = entry
            break
    else:
        data['layouts'].append(entry)
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)
        f.write('\n')
    return lid
