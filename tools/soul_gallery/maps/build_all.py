"""Rebuild every Soul Gallery map, then link the overworld and check the edges.

    python3 tools/soul_gallery/maps/build_all.py
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

import regiondata as R
from areas import twinleaf, route201, sandgem, route202, jubilife, route203, oreburgh, \
    route204, floaroma, route205, eterna, route207, route208, hearthome, \
    route209, solaceon, route210, veilstone, valor, pastoria, celestic, route206, canalave, snowpoint, sunyshore, league, battlezone

AREAS = [twinleaf, route201, sandgem, route202, jubilife, route203, oreburgh,
         route204, floaroma, route205, eterna, route207, route208, hearthome,
         route209, solaceon, route210, veilstone, valor, pastoria, celestic, route206, canalave, snowpoint, sunyshore, league, battlezone]


def main():
    for a in AREAS:
        a.build()
    conns = R.link_world()
    for name, lst in sorted(conns.items()):
        print('%-18s %s' % (name, ', '.join('%s->%s(%d)' % (d, o, off) for d, o, off in lst)))
    bad = R.check_edges()
    for b in bad:
        print('EDGE MISMATCH', *b)
    print('edges ok' if not bad else '%d edge mismatches' % len(bad))


if __name__ == '__main__':
    main()
