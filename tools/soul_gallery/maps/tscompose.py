"""Build Soul Gallery secondary tilesets.

A composed tileset starts as an exact copy of a base Emerald secondary
tileset (so every metatile id of the base keeps working), then
  * imports metatiles from other secondary tilesets (tiles are re-packed,
    palettes merged into free palette slots), and
  * adds brand new hand-drawn metatiles (16x16 RGBA art per layer).

The result is written as an ordinary tileset folder plus declarations in
src/data/tilesets/{graphics,metatiles,headers}.h so Porymap can open it.
"""
import os
import re
import struct

from PIL import Image

import sgmap
from sgmap import ROOT, NUM_PRIMARY_TILES, NUM_PRIMARY_METATILES

SEC_PALS = range(6, 13)


def c5(rgb):
    return tuple(v >> 3 for v in rgb[:3])


def flip_tile(t, hf, vf):
    out = bytearray(64)
    for y in range(8):
        for x in range(8):
            sx = 7 - x if hf else x
            sy = 7 - y if vf else y
            out[y * 8 + x] = t[sy * 8 + sx]
    return bytes(out)


def _insert_emerald(text, decl):
    """Insert declarations at the end of the Emerald (!IS_FRLG) branch."""
    i = text.index('#if !IS_FRLG')
    e = text.find('\n#else', i)
    if e < 0:
        e = text.index('\n#endif // IS_FRLG', i)
    return text[:e + 1] + decl + text[e + 1:]


class Composer:
    def __init__(self, name, base, dir_name, anim_callback='NULL'):
        self.name = name                       # e.g. 'SgTown' -> gTileset_SgTown
        self.dir = 'data/tilesets/secondary/' + dir_name
        self.anim_callback = anim_callback
        b = sgmap.get_tileset(base)
        assert b.secondary
        self.base = b
        self.tiles = list(b.tiles)
        self.pals = [list(p) for p in b.pals]
        while len(self.pals) < 16:
            self.pals.append([(0, 0, 0)] * 16)
        self.metatiles = [list(m) for m in b.metatiles]
        self.attrs = list(b.attrs)
        self.import_map = {}   # (src name, src mid) -> dst mid
        self.base_name = base
        self.meta_coll = {}    # dst mid -> (collision, elevation) defaults
        self.names = {}
        self.stamps = {}
        self._recompute_usage()

    # -- palette bookkeeping ----------------------------------------------------
    def _recompute_usage(self):
        """Which colour indices of each secondary palette are used by tiles."""
        self.used = {p: {0} for p in range(16)}
        for m in self.metatiles:
            for e in m:
                t = e & 0x3FF
                p = (e >> 12) & 0xF
                if t >= NUM_PRIMARY_TILES and t - NUM_PRIMARY_TILES < len(self.tiles):
                    for c in set(self.tiles[t - NUM_PRIMARY_TILES]):
                        self.used[p].add(c)
        # palettes that no metatile references at all are completely free
        self.pal_in_use = {p for m in self.metatiles for e in m for p in [(e >> 12) & 0xF]}

    def _fit_colors(self, colors5, prefer=None):
        """Find a secondary palette slot that holds all colours (5-bit rgb set),
        adding missing ones into unused entries. Returns (pal, {color5: index})."""
        order = list(SEC_PALS)
        if prefer is not None:
            order.remove(prefer)
            order.insert(0, prefer)
        best = None
        for p in order:
            if p in self.pal_in_use:
                have = {}
                for i in sorted(self.used[p]):
                    if i:
                        have.setdefault(c5(self.pals[p][i]), i)
                free = [i for i in range(1, 16) if i not in self.used[p]]
            else:
                have, free = {}, list(range(1, 16))
            missing = [c for c in colors5 if c not in have]
            if len(missing) <= len(free):
                cost = len(missing) + (0 if p in self.pal_in_use else 8)
                if best is None or cost < best[0]:
                    best = (cost, p, have, missing, free)
        if best is None:
            raise RuntimeError('no palette slot can hold %d colours' % len(colors5))
        _, p, have, missing, free = best
        if p not in self.pal_in_use:
            self.pals[p] = [(0, 0, 0)] * 16
        mapping = {c: have[c] for c in colors5 if c in have}
        for c, i in zip(missing, free):
            self.pals[p][i] = tuple(v << 3 for v in c)
            mapping[c] = i
        self.used[p].update(mapping.values())
        self.pal_in_use.add(p)
        return p, mapping

    def _add_tile(self, data):
        for k, t in enumerate(self.tiles):
            for hf in (0, 1):
                for vf in (0, 1):
                    if flip_tile(t, hf, vf) == data:
                        return k + NUM_PRIMARY_TILES, hf, vf
        self.tiles.append(data)
        assert len(self.tiles) <= 512, 'secondary tileset is out of tiles'
        return len(self.tiles) - 1 + NUM_PRIMARY_TILES, 0, 0

    # -- importing ------------------------------------------------------------------
    def import_metatiles(self, src_name, mids):
        src = sgmap.get_tileset(src_name)
        # group source palettes used by the imported secondary tiles
        need = {}
        for mid in mids:
            for e in src.metatiles[mid - NUM_PRIMARY_METATILES]:
                t = e & 0x3FF
                p = (e >> 12) & 0xF
                if p >= 6:
                    if t >= NUM_PRIMARY_TILES:
                        cols = {c5(src.pals[p][c]) for c in src.tiles[t - NUM_PRIMARY_TILES] if c}
                    else:
                        cols = {c5(src.pals[p][c]) for c in sgmap.get_tileset('gTileset_General').tiles[t] if c}
                    need.setdefault(p, set()).update(cols)
        palmap = {}
        for p, cols in sorted(need.items()):
            dp, cmap = self._fit_colors(sorted(cols))
            palmap[p] = (dp, cmap)
        out = {}
        for mid in mids:
            key = (src_name, mid)
            if key in self.import_map:
                out[mid] = self.import_map[key]
                continue
            ents = []
            for e in src.metatiles[mid - NUM_PRIMARY_METATILES]:
                t = e & 0x3FF
                p = (e >> 12) & 0xF
                hf = (e >> 10) & 1
                vf = (e >> 11) & 1
                if t < NUM_PRIMARY_TILES and p < 6:
                    ents.append(e)
                    continue
                if t >= NUM_PRIMARY_TILES:
                    data = src.tiles[t - NUM_PRIMARY_TILES]
                else:
                    data = sgmap.get_tileset('gTileset_General').tiles[t]
                if p >= 6:
                    dp, cmap = palmap[p]
                    data = bytes(cmap[c5(src.pals[p][c])] if c else 0 for c in data)
                else:
                    dp = p
                if t < NUM_PRIMARY_TILES and p >= 6:
                    nt, fh, fv = self._add_tile(data)
                else:
                    nt, fh, fv = self._add_tile(data)
                ents.append(nt | ((hf ^ fh) << 10) | ((vf ^ fv) << 11) | (dp << 12))
            self.metatiles.append(ents)
            self.attrs.append(src.attrs[mid - NUM_PRIMARY_METATILES])
            dmid = len(self.metatiles) - 1 + NUM_PRIMARY_METATILES
            assert dmid < 1024
            self.import_map[key] = dmid
            dflt = sgmap.learned_defaults('gTileset_General', src_name).get(mid)
            if dflt:
                self.meta_coll[dmid] = dflt
            out[mid] = dmid
        return out

    # -- custom art -------------------------------------------------------------------
    def _layer_entries(self, layer, palette_hint=None):
        if layer is None:
            return [0, 0, 0, 0]
        if isinstance(layer, (list, tuple)):
            return list(layer)
        ents = []
        px = layer.convert('RGBA').load()
        for k in range(4):
            ox, oy = (k & 1) * 8, (k >> 1) * 8
            cells = [px[ox + x, oy + y] for y in range(8) for x in range(8)]
            cols = sorted({c5(c) for c in cells if c[3] >= 128})
            if not cols:
                ents.append(0)
                continue
            dp, cmap = self._fit_colors(cols, prefer=palette_hint)
            data = bytes(cmap[c5(c)] if c[3] >= 128 else 0 for c in cells)
            nt, fh, fv = self._add_tile(data)
            ents.append(nt | (fh << 10) | (fv << 11) | (dp << 12))
        return ents

    def add_art(self, bottom, top=None, behavior=0, layer_type=0, palette_hint=None,
                coll=1, elev=0, name=None):
        """bottom/top: 16x16 RGBA images, or a list of 4 raw tile entries (to
        reuse e.g. the grass tiles). Transparent pixels are colour 0.
        Returns the new metatile id."""
        ents = self._layer_entries(bottom, palette_hint) + self._layer_entries(top, palette_hint)
        self.metatiles.append(ents)
        self.attrs.append((behavior & 0xFF) | ((layer_type & 0xF) << 12))
        mid = len(self.metatiles) - 1 + NUM_PRIMARY_METATILES
        assert mid < 1024
        self.meta_coll[mid] = (coll, elev)
        if name:
            self.names[name] = mid
        return mid

    def add_prop(self, name, img, ground, coll=1, elev=0, walkable_rows=(), layer_type=0, behavior=0):
        """Split a prop image into metatiles drawn over `ground` (4 raw entries).
        Returns a stamp (2D list of block values)."""
        w, h = img.size[0] // 16, img.size[1] // 16
        blocks = []
        for cy in range(h):
            row = []
            for cx in range(w):
                cell = img.crop((cx * 16, cy * 16, cx * 16 + 16, cy * 16 + 16))
                if cell.getbbox() is None:
                    row.append(None)
                    continue
                c = 0 if cy in walkable_rows else coll
                e = 3 if cy in walkable_rows else elev
                # solid cells sit below sprites (so people in front overlap them);
                # walkable overhangs (lamp globes, roofs) are drawn above sprites
                lt = 0 if cy in walkable_rows else (1 if layer_type == 0 else layer_type)
                mid = self.add_art(ground, cell, behavior=behavior, layer_type=lt,
                                   coll=c, elev=e, name='%s_%d_%d' % (name, cx, cy))
                row.append(mid | (c << 10) | (e << 12))
            blocks.append(row)
        self.stamps[name] = {'blocks': blocks}
        return blocks

    def import_stamp(self, name, layout_id, sx, sy, w, h, door=None):
        """Copy a rectangle of an existing map, importing its secondary
        metatiles. Saved as a named stamp."""
        L = sgmap.Layout.load(layout_id)
        assert L.primary == 'gTileset_General'
        sec = sorted({L.mid(x, y) for y in range(sy, sy + h) for x in range(sx, sx + w)
                      if L.mid(x, y) >= NUM_PRIMARY_METATILES})
        if L.secondary == self.base_name:
            mp = {m: m for m in sec}
        else:
            mp = self.import_metatiles(L.secondary, sec)
        blocks = []
        for y in range(sy, sy + h):
            row = []
            for x in range(sx, sx + w):
                v = L.blocks[y][x]
                m = v & 0x3FF
                if m in mp:
                    v = (v & ~0x3FF) | mp[m]
                row.append(v)
            blocks.append(row)
        self.stamps[name] = {'blocks': blocks, 'door': door}
        return blocks

    # -- output ------------------------------------------------------------------------
    def write(self):
        d = os.path.join(ROOT, self.dir)
        os.makedirs(os.path.join(d, 'palettes'), exist_ok=True)
        n = len(self.tiles)
        rows = (n + 15) // 16
        img = Image.new('P', (128, rows * 8), 0)
        flat = []
        for c in self.pals[6]:
            flat.extend(c)
        img.putpalette(flat + [0] * (768 - len(flat)))
        px = img.load()
        for k, t in enumerate(self.tiles):
            tx, ty = (k % 16) * 8, (k // 16) * 8
            for y in range(8):
                for x in range(8):
                    px[tx + x, ty + y] = t[y * 8 + x]
        img.save(os.path.join(d, 'tiles.png'))
        for i, p in enumerate(self.pals):
            with open(os.path.join(d, 'palettes', '%02d.pal' % i), 'w', newline='\r\n') as f:
                f.write('JASC-PAL\n0100\n16\n')
                for c in p:
                    f.write('%d %d %d\n' % c)
        with open(os.path.join(d, 'metatiles.bin'), 'wb') as f:
            for m in self.metatiles:
                f.write(struct.pack('<8H', *m))
        with open(os.path.join(d, 'metatile_attributes.bin'), 'wb') as f:
            f.write(struct.pack('<%dH' % len(self.attrs), *self.attrs))
        self._declare(n)
        meta = {'base': self.base_name,
                'names': {k: v for k, v in sorted(self.names.items())},
                'coll': {str(k): v for k, v in sorted(self.meta_coll.items())},
                'stamps': self.stamps}
        mdir = os.path.join(os.path.dirname(__file__), 'tilesets')
        os.makedirs(mdir, exist_ok=True)
        import json
        with open(os.path.join(mdir, self.name + '.json'), 'w') as f:
            json.dump(meta, f, indent=1)
        sgmap._tileset_cache.pop('gTileset_' + self.name, None)
        sgmap._TS_PATHS = None

    def _declare(self, ntiles):
        nm = self.name
        gfx_path = os.path.join(ROOT, 'src/data/tilesets/graphics.h')
        gfx = open(gfx_path).read()
        decl = 'const u32 gTilesetTiles_%s[] = INCGFX_U32("%s/tiles.png", ".4bpp.fastSmol", "-num_tiles %d -Wnum_tiles");\n' % (nm, self.dir, ntiles)
        decl += '\nconst u16 gTilesetPalettes_%s[][16] =\n{\n' % nm
        for i in range(16):
            decl += '    INCGFX_U16("%s/palettes/%02d.pal", ".gbapal"),\n' % (self.dir, i)
        decl += '};\n\n'
        pat = re.compile(r'const u32 gTilesetTiles_%s\[\].*?\n\};\n\n' % nm, re.S)
        if pat.search(gfx):
            gfx = pat.sub(lambda m: decl, gfx)
        else:
            gfx = _insert_emerald(gfx, decl)
        open(gfx_path, 'w').write(gfx)

        mt_path = os.path.join(ROOT, 'src/data/tilesets/metatiles.h')
        mt = open(mt_path).read()
        if 'gMetatiles_%s[]' % nm not in mt:
            decl = ('const u16 gMetatiles_%s[] = INCBIN_U16("%s/metatiles.bin");\n'
                    'const u16 gMetatileAttributes_%s[] = INCBIN_U16("%s/metatile_attributes.bin");\n\n') % (nm, self.dir, nm, self.dir)
            mt = _insert_emerald(mt, decl)
            open(mt_path, 'w').write(mt)

        hd_path = os.path.join(ROOT, 'src/data/tilesets/headers.h')
        hd = open(hd_path).read()
        if 'gTileset_%s =' % nm not in hd:
            decl = ('const struct Tileset gTileset_%s =\n{\n    .isCompressed = TRUE,\n    .isSecondary = TRUE,\n'
                    '    .tiles = gTilesetTiles_%s,\n    .palettes = gTilesetPalettes_%s,\n'
                    '    .metatiles = gMetatiles_%s,\n    .metatileAttributes = gMetatileAttributes_%s,\n'
                    '    .callback = %s,\n};\n\n') % (nm, nm, nm, nm, nm, self.anim_callback)
            hd = _insert_emerald(hd, decl)
            open(hd_path, 'w').write(hd)
