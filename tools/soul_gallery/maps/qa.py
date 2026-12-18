"""Quick checks for Soul Gallery maps.

    python3 tools/soul_gallery/maps/qa.py

- every warp lands on a warp that exists in the destination map
- NPCs, items and coord events stand on walkable tiles
- reports maps that no warp or connection reaches (disconnected maps)
"""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

import sgmap
from sgmap import ROOT
from mapdef import map_const

SG_GROUP_PREFIX = 'gMapGroup_SoulGallery_'
# Behind-counter NPCs that are meant to stand on blocked tiles.
ALLOWED_BLOCKED = {'OBJ_EVENT_GFX_ITEM_BALL'}


ARRIVAL_ONLY = set()
_ap = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'arrival_only.json')
if os.path.exists(_ap):
    ARRIVAL_ONLY = {tuple(a) for a in json.load(open(_ap))}


def sg_maps():
    groups = json.load(open(os.path.join(ROOT, 'data/maps/map_groups.json')))
    out = []
    for g in groups['group_order']:
        if g.startswith(SG_GROUP_PREFIX):
            out += groups[g]
    return out


def load(name):
    return json.load(open(os.path.join(ROOT, 'data/maps', name, 'map.json')))


def all_map_ids():
    groups = json.load(open(os.path.join(ROOT, 'data/maps/map_groups.json')))
    ids = {}
    for g in groups['group_order']:
        for n in groups[g]:
            p = os.path.join(ROOT, 'data/maps', n, 'map.json')
            if os.path.exists(p):
                ids[json.load(open(p))['id']] = n
    return ids


def main():
    ids = all_map_ids()
    names = sg_maps()
    problems = []
    reached = set()
    for n in names:
        m = load(n)
        L = sgmap.Layout.load(m['layout'])

        def walkable(x, y):
            return 0 <= x < L.w and 0 <= y < L.h and ((L.blocks[y][x] >> 10) & 3) == 0
        pair = L.pair
        for w in m['warp_events']:
            if pair.behavior(L.blocks[w['y']][w['x']] & 0x3FF) == 0 and (n, w['x'], w['y']) not in ARRIVAL_ONLY:
                problems.append('%s: warp (%d,%d) is on a plain tile (no door/mat/stairs)' % (n, w['x'], w['y']))
            dest = w['dest_map']
            if dest in ('MAP_UNION_ROOM', 'MAP_TRADE_CENTER', 'MAP_DYNAMIC'):
                continue
            if dest not in ids:
                problems.append('%s: warp to unknown map %s' % (n, dest))
                continue
            reached.add(dest)
            dm = load(ids[dest])
            if int(w['dest_warp_id']) >= len(dm['warp_events']):
                problems.append('%s: warp (%d,%d) -> %s warp %s does not exist' % (n, w['x'], w['y'], dest, w['dest_warp_id']))
        for c in m.get('connections') or []:
            reached.add(c['map'])
        for o in m['object_events']:
            if o['graphics_id'] in ALLOWED_BLOCKED:
                continue
            if not walkable(o['x'], o['y']):
                problems.append('%s: %s at (%d,%d) stands on a blocked tile' % (n, o['graphics_id'], o['x'], o['y']))
        for c in m['coord_events']:
            if not walkable(c['x'], c['y']):
                problems.append('%s: coord event at (%d,%d) is on a blocked tile' % (n, c['x'], c['y']))
        for b in m['bg_events']:
            if b['type'] == 'hidden_item' and not walkable(b['x'], b['y']):
                problems.append('%s: hidden item at (%d,%d) is on a blocked tile' % (n, b['x'], b['y']))
    start = map_const('TwinleafTown_PlayersHouse_2F')
    import re
    for n in names:                 # script warps (ferries, passages) lead places too
        sp = os.path.join(ROOT, 'data/maps', n, 'scripts.inc')
        if os.path.exists(sp):
            reached |= set(re.findall(r'\bwarp(?:silent|door)?\s+(MAP_\w+)', open(sp).read()))
    for n in names:
        mid = load(n)['id']
        if mid not in reached and mid != start:
            problems.append('%s: nothing leads here' % n)
    for p in problems:
        print(p)
    print('%d maps checked, %d problems' % (len(names), len(problems)))
    return problems


if __name__ == '__main__':
    main()
