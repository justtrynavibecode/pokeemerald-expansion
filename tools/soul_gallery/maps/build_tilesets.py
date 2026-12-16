"""Compose the Soul Gallery secondary tilesets.

    python3 tools/soul_gallery/maps/build_tilesets.py

gTileset_SgTown  - Petalburg (houses, lab, gardens) + Rustboro boardwalks and
                   lamps + Mauville picket fences + original props.
"""
import sgmap
import props
from tscompose import Composer


def grass_entries():
    p = sgmap.TilesetPair('gTileset_General', 'gTileset_Petalburg')
    return list(p.metatile_entries(0x001)[:4])


def sand_entries():
    p = sgmap.TilesetPair('gTileset_General', 'gTileset_Petalburg')
    return list(p.metatile_entries(0x121)[:4])


def build_sg_town():
    c = Composer('SgTown', 'gTileset_Petalburg', 'sg_town')
    g = grass_entries()
    # wooden boardwalk / pier pieces from Route 104
    c.import_stamp('boardwalk_v', 'LAYOUT_ROUTE104', 24, 10, 2, 3)
    c.import_stamp('boardwalk_top', 'LAYOUT_ROUTE104', 24, 9, 2, 1)
    c.import_stamp('boardwalk_turn', 'LAYOUT_ROUTE104', 24, 15, 8, 3)
    c.import_stamp('dock', 'LAYOUT_ROUTE104', 9, 50, 6, 4)
    # Rustboro street lamp
    c.import_stamp('rb_lamp', 'LAYOUT_RUSTBORO_CITY', 8, 17, 1, 2)
    # Mauville picket fence corner + runs
    c.import_stamp('picket', 'LAYOUT_MAUVILLE_CITY', 0, 2, 5, 4)
    # original props
    c.add_prop('bench', props.BENCH, g)
    c.add_prop('slide', props.SLIDE, g)
    c.add_prop('swings', props.SWINGS, g, walkable_rows=())
    c.add_prop('welcome', props.WELCOME, g)
    c.add_prop('lamp', props.LAMP, g, walkable_rows=(0,))
    c.add_prop('planter', props.PLANTER, g)
    c.add_prop('mailbox', props.MAILBOX, g)
    c.add_prop('fence_h', props.FENCE_H, g)
    c.add_prop('fence_v', props.FENCE_V, g)
    c.add_prop('picnic', props.PICNIC, g)
    c.add_prop('bench_sand', props.BENCH, sand_entries())
    c.write()
    print('SgTown: %d tiles, %d metatiles' % (len(c.tiles), len(c.metatiles)))
    return c


if __name__ == '__main__':
    build_sg_town()
