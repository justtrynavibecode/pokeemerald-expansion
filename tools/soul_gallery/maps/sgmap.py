"""Soul Gallery map toolkit.

Loads Emerald-format tilesets, renders metatiles and map layouts to PNG,
and paints new map layouts (map.bin / border.bin) that stay fully editable
in Porymap afterwards.

Nothing here is required by the build: it only writes the normal
data/layouts and data/maps files the build already understands.
"""
import json
import os
import re
import struct
from collections import Counter, defaultdict

from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

NUM_PRIMARY_TILES = 512
NUM_PRIMARY_METATILES = 512
NUM_PRIMARY_PALS = 6

_tileset_cache = {}


def _read_text(path):
    with open(os.path.join(ROOT, path)) as f:
        return f.read()


def _tileset_paths():
    """Map tileset symbol name (e.g. 'General') -> dict of file paths."""
    gfx = _read_text('src/data/tilesets/graphics.h') + _read_text('src/graphics.c')
    mt = _read_text('src/data/tilesets/metatiles.h')
    paths = defaultdict(dict)
    for m in re.finditer(r'gTilesetTiles_(\w+)\[\]\s*=\s*\w+\("([^"]+)"', gfx):
        paths[m.group(1)]['tiles'] = m.group(2)
    for m in re.finditer(r'gTilesetPalettes_(\w+)\[\]\[16\]\s*=\s*\{(.*?)\};', gfx, re.S):
        paths[m.group(1)]['pals'] = re.findall(r'"([^"]+\.pal)"', m.group(2))
    for m in re.finditer(r'gMetatiles_(\w+)\[\]\s*=\s*INCBIN_U16\("([^"]+)"\)', mt):
        paths[m.group(1)]['metatiles'] = m.group(2)
    for m in re.finditer(r'gMetatileAttributes_(\w+)\[\]\s*=\s*INCBIN_U16\("([^"]+)"\)', mt):
        paths[m.group(1)]['attrs'] = m.group(2)
    hdr = _read_text('src/data/tilesets/headers.h')
    out = {}
    for m in re.finditer(r'const struct Tileset (gTileset_\w+)\s*=\s*\{(.*?)\};', hdr, re.S):
        body = m.group(2)
        def sym(field):
            mm = re.search(r'\.%s\s*=\s*\w+?_(\w+),' % field, body)
            return mm.group(1) if mm else None
        out[m.group(1)] = {
            'tiles': paths[sym('tiles')].get('tiles'),
            'pals': paths[sym('palettes')].get('pals'),
            'metatiles': paths[sym('metatiles')].get('metatiles'),
            'attrs': paths[sym('metatileAttributes')].get('attrs'),
            'secondary': 'isSecondary = TRUE' in body,
        }
    return out


_TS_PATHS = None


def tileset_paths(name):
    global _TS_PATHS
    if _TS_PATHS is None:
        _TS_PATHS = _tileset_paths()
    return _TS_PATHS[name]


def read_pal(path):
    with open(os.path.join(ROOT, path)) as f:
        lines = f.read().split('\n')
    cols = []
    for ln in lines[3:19]:
        r, g, b = (int(v) for v in ln.split()[:3])
        cols.append((r, g, b))
    return cols


class Tileset:
    def __init__(self, name):
        p = tileset_paths(name)
        self.name = name
        self.secondary = p['secondary']
        img = Image.open(os.path.join(ROOT, p['tiles']))
        assert img.mode == 'P'
        w, h = img.size
        px = img.load()
        self.tiles = []
        for ty in range(h // 8):
            for tx in range(w // 8):
                self.tiles.append(bytes(px[tx * 8 + x, ty * 8 + y] for y in range(8) for x in range(8)))
        self.pals = [read_pal(pp) for pp in p['pals']]
        raw = open(os.path.join(ROOT, p['metatiles']), 'rb').read()
        self.metatiles = [struct.unpack_from('<8H', raw, i) for i in range(0, len(raw), 16)]
        raw = open(os.path.join(ROOT, p['attrs']), 'rb').read()
        self.attrs = list(struct.unpack('<%dH' % (len(raw) // 2), raw))
        self.paths = p


def get_tileset(name):
    if name not in _tileset_cache:
        _tileset_cache[name] = Tileset(name)
    return _tileset_cache[name]


class TilesetPair:
    """A primary + secondary tileset as the game loads them."""

    def __init__(self, primary, secondary):
        self.p = get_tileset(primary)
        self.s = get_tileset(secondary)
        self.primary_name = primary
        self.secondary_name = secondary
        self.pals = self.p.pals[:NUM_PRIMARY_PALS] + self.s.pals[NUM_PRIMARY_PALS:]
        self.pals += [[(255, 0, 255)] * 16] * (16 - len(self.pals))
        self._cache = {}

    def tile(self, idx):
        if idx < NUM_PRIMARY_TILES:
            t = self.p.tiles
        else:
            t = self.s.tiles
            idx -= NUM_PRIMARY_TILES
        return t[idx] if idx < len(t) else bytes(64)

    def metatile_entries(self, mid):
        if mid < NUM_PRIMARY_METATILES:
            m = self.p.metatiles
        else:
            m = self.s.metatiles
            mid -= NUM_PRIMARY_METATILES
        return m[mid] if mid < len(m) else (0,) * 8

    def attr(self, mid):
        if mid < NUM_PRIMARY_METATILES:
            a = self.p.attrs
        else:
            a = self.s.attrs
            mid -= NUM_PRIMARY_METATILES
        return a[mid] if mid < len(a) else 0

    def behavior(self, mid):
        return self.attr(mid) & 0xFF

    def layer_type(self, mid):
        return (self.attr(mid) >> 12) & 0xF

    def num_metatiles(self):
        return NUM_PRIMARY_METATILES + len(self.s.metatiles)

    def render_metatile(self, mid):
        if mid in self._cache:
            return self._cache[mid]
        img = Image.new('RGB', (16, 16), self.pals[0][0])
        px = img.load()
        ents = self.metatile_entries(mid)
        for layer in range(2):
            for k in range(4):
                e = ents[layer * 4 + k]
                tidx = e & 0x3FF
                hf = (e >> 10) & 1
                vf = (e >> 11) & 1
                pal = self.pals[(e >> 12) & 0xF]
                data = self.tile(tidx)
                ox = (k & 1) * 8
                oy = (k >> 1) * 8
                for y in range(8):
                    sy = 7 - y if vf else y
                    for x in range(8):
                        sx = 7 - x if hf else x
                        c = data[sy * 8 + sx]
                        if c == 0 and layer == 1:
                            continue
                        if c == 0:
                            px[ox + x, oy + y] = self.pals[0][0]
                        else:
                            px[ox + x, oy + y] = pal[c]
        self._cache[mid] = img
        return img


# ----------------------------------------------------------------------------
# Layout json helpers

def load_layouts():
    with open(os.path.join(ROOT, 'data/layouts/layouts.json')) as f:
        return json.load(f)


def find_layout(layout_id_or_name):
    for l in load_layouts()['layouts']:
        if l.get('id') == layout_id_or_name or l.get('name') == layout_id_or_name \
                or l.get('name') == layout_id_or_name + '_Layout':
            return l
    raise KeyError(layout_id_or_name)


def read_blocks(path, w, h):
    raw = open(os.path.join(ROOT, path), 'rb').read()
    vals = struct.unpack('<%dH' % (len(raw) // 2), raw)
    assert len(vals) == w * h, (path, len(vals), w, h)
    return [list(vals[y * w:(y + 1) * w]) for y in range(h)]


class Layout:
    """An existing or new layout: a grid of u16 blocks."""

    def __init__(self, w, h, primary, secondary, blocks=None, border=None, name=None):
        self.w, self.h = w, h
        self.primary, self.secondary = primary, secondary
        self.blocks = blocks or [[0] * w for _ in range(h)]
        self.border = border or [[0, 0], [0, 0]]
        self.name = name

    @classmethod
    def load(cls, layout_id):
        l = find_layout(layout_id)
        w, h = l['width'], l['height']
        b = read_blocks(l['blockdata_filepath'], w, h)
        bw = l.get('border_width', 2)
        bh = l.get('border_height', 2)
        bd = read_blocks(l['border_filepath'], bw, bh)
        return cls(w, h, l['primary_tileset'], l['secondary_tileset'], b, bd, l['name'])

    @property
    def pair(self):
        return TilesetPair(self.primary, self.secondary)

    def mid(self, x, y):
        return self.blocks[y][x] & 0x3FF

    def coll(self, x, y):
        return (self.blocks[y][x] >> 10) & 3

    def elev(self, x, y):
        return (self.blocks[y][x] >> 12) & 0xF


def render_layout(layout, scale=1, grid=False, coll_overlay=False, marks=None, pair=None):
    pair = pair or TilesetPair(layout.primary, layout.secondary)
    W, H = layout.w * 16, layout.h * 16
    img = Image.new('RGB', (W, H))
    for y in range(layout.h):
        for x in range(layout.w):
            img.paste(pair.render_metatile(layout.blocks[y][x] & 0x3FF), (x * 16, y * 16))
    if coll_overlay:
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for y in range(layout.h):
            for x in range(layout.w):
                if layout.coll(x, y):
                    d.rectangle([x * 16, y * 16, x * 16 + 15, y * 16 + 15], fill=(255, 0, 0, 70))
        img = Image.alpha_composite(img.convert('RGBA'), ov).convert('RGB')
    if scale != 1:
        img = img.resize((W * scale, H * scale), Image.NEAREST)
    if grid:
        d = ImageDraw.Draw(img)
        s = 16 * scale
        for x in range(layout.w):
            for y in range(layout.h):
                if x % 5 == 0 and y % 5 == 0:
                    d.text((x * s + 1, y * s), '%d,%d' % (x, y), fill=(255, 255, 255))
        for x in range(0, layout.w + 1, 5):
            d.line([(x * s, 0), (x * s, H * scale)], fill=(255, 255, 0))
        for y in range(0, layout.h + 1, 5):
            d.line([(0, y * s), (W * scale, y * s)], fill=(255, 255, 0))
    if marks:
        d = ImageDraw.Draw(img)
        s = 16 * scale
        for (x, y, color, label) in marks:
            d.rectangle([x * s, y * s, x * s + s - 1, y * s + s - 1], outline=color, width=2)
            if label:
                d.text((x * s + 2, y * s + 2), label, fill=color)
    return img


def catalog(primary, secondary, out, start=0, count=None, scale=2, cols=16):
    """Write a labelled sheet of metatiles so ids can be picked by eye."""
    pair = TilesetPair(primary, secondary)
    total = pair.num_metatiles()
    ids = list(range(start, min(total, start + (count or total))))
    cell = 16 * scale + 4
    rows = (len(ids) + cols - 1) // cols
    img = Image.new('RGB', (cols * cell, rows * (cell + 10)), (30, 30, 30))
    d = ImageDraw.Draw(img)
    for i, mid in enumerate(ids):
        cx = (i % cols) * cell
        cy = (i // cols) * (cell + 10)
        t = pair.render_metatile(mid).resize((16 * scale, 16 * scale), Image.NEAREST)
        img.paste(t, (cx + 2, cy + 10))
        d.text((cx + 2, cy), '%03X' % mid, fill=(255, 255, 0))
    img.save(out)
    return out


# ----------------------------------------------------------------------------
# Collision / elevation defaults learned from every existing map

_stats_cache = {}


def learned_defaults(primary, secondary):
    """For each metatile id, the most common (collision, elevation) used by
    existing maps with the same primary tileset (and secondary, for ids >= 512)."""
    key = (primary, secondary)
    if key in _stats_cache:
        return _stats_cache[key]
    prim = defaultdict(Counter)
    sec = defaultdict(Counter)
    for l in load_layouts()['layouts']:
        if l.get('primary_tileset') != primary:
            continue
        try:
            b = read_blocks(l['blockdata_filepath'], l['width'], l['height'])
        except Exception:
            continue
        same_sec = l.get('secondary_tileset') == secondary
        for row in b:
            for v in row:
                mid = v & 0x3FF
                ce = (v >> 10) & 3, (v >> 12) & 0xF
                if mid < NUM_PRIMARY_METATILES:
                    prim[mid][ce] += 1
                elif same_sec:
                    sec[mid][ce] += 1
    out = {}
    for mid, c in list(prim.items()) + list(sec.items()):
        out[mid] = c.most_common(1)[0][0]
    _stats_cache[key] = out
    return out
