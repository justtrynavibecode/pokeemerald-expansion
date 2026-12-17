"""Numbers for the style guide: bboxes, bounce, mirroring, repeats, palettes."""
import json, os
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'frames.json')))

def fr(who, i):
    return np.array(Image.open(os.path.join(HERE, 'frames', who, '%03d.png' % i)))

GROUPS = {  # verified by eye from the zoomed sheets; purpose labels marked (est.) where guessed
    'walk':      {'down': [0, 1, 2, 3], 'up': [27, 28, 29, 30], 'left': [53, 54, 55, 56], 'right': [76, 77, 78, 79]},
    'run':       {'down': [4, 5, 6, 7], 'up': [31, 32, 33, 34], 'left': [57, 58, 59, 60], 'right': [80, 81, 82, 83]},
    'bike':      {'down': [8, 9, 10, 11], 'up': [35, 36, 37, 38], 'left': [61, 62, 63, 64], 'right': [84, 85, 86, 87]},
    'fish':      {'down': [12, 13, 14, 15], 'up': [39, 40, 41, 42], 'left': [65, 66, 67, 68], 'right': [88, 89, 90, 91]},
    'surf(est.)': {'down': [16, 17, 18], 'up': [43, 44, 45], 'left': [69, 70, 71], 'right': [92, 93, 94]},
    'alt_outfit_walk': {'down': [19, 20, 21, 22], 'up': [46, 47, 48, 49], 'left': [72, 73, 74, 75], 'right': [95, 96, 97, 98]},
}

def same(a, b):
    return a.shape == b.shape and (a == b).all()

def main():
    out = {}
    for who in ('lucas', 'dawn'):
        o = out[who] = {}
        for g, dirs in GROUPS.items():
            for d, ids in dirs.items():
                rows = []
                for i in ids:
                    a = fr(who, i); al = a[..., 3] > 0
                    ys, xs = np.where(al)
                    rows.append((i, int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())))
                o['%s.%s' % (g, d)] = rows
        # repeats / mirroring
        notes = []
        for g in ('walk', 'run', 'bike', 'alt_outfit_walk'):
            L = GROUPS[g]['left']; R = GROUPS[g]['right']
            mir = all(same(fr(who, l)[:, ::-1], fr(who, r)) for l, r in zip(L, R))
            notes.append('%s: right == mirrored left? %s' % (g, mir))
            for d, ids in GROUPS[g].items():
                notes.append('%s.%s: frame0==frame2? %s' % (g, d, same(fr(who, ids[0]), fr(who, ids[2]))))
        o['notes'] = notes
        # palettes
        im = np.array(Image.open(os.path.join(HERE, 'sheets/platinum_%s.png' % who)).convert('RGB'))
        def pal(ids):
            s = set()
            for i in ids:
                a = fr(who, i); s |= {tuple(int(v) for v in c[:3]) for c in a[a[..., 3] > 0]}
            return sorted(s)
        ow = [i for i in range(134) if i not in sum(GROUPS['alt_outfit_walk'].values(), [])]
        o['palette_overworld'] = pal(ow)
        o['palette_front'] = pal([134])
        o['palette_back'] = pal([135, 136, 137, 138, 139])
        o['palette_intro_run'] = pal([140, 141, 142, 143])
        o['palette_silhouettes'] = pal([144, 145, 146, 147])
        o['big_bboxes'] = {i: D[who][i]['bbox'] for i in range(134, 148)}
    json.dump(out, open(os.path.join(HERE, 'measure.json'), 'w'), indent=1)
    return out

if __name__ == '__main__':
    o = main()
    for who, v in o.items():
        print('=====', who)
        for k in ('walk.down', 'walk.up', 'walk.left', 'run.down', 'run.left', 'bike.down', 'bike.left', 'fish.down', 'surf(est.).down', 'alt_outfit_walk.down'):
            print(k, v[k])
        print('\n'.join(v['notes']))
        for k in ('palette_overworld', 'palette_front', 'palette_back', 'palette_intro_run', 'palette_silhouettes'):
            print(k, len(v[k]), v[k])
        print(v['big_bboxes'])
