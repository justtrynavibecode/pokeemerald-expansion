"""Measure the Gen 4 trainer sprite study set.

Input: a folder of 1:1 RGBA sprites named NNN.png (NNN = index into titles.json),
plus titles.json and meta.json (canvas size + APNG duration from the wiki API).
Output: trainer_measurements.json and a printed summary by category.

Every number here is measured from pixels. Nothing is estimated by eye.
"""
import sys, json, os, colorsys, statistics as st
import numpy as np
from PIL import Image

src = sys.argv[1]
titles = json.load(open(sys.argv[2]))
meta = json.load(open(sys.argv[3]))
out = sys.argv[4]

ROLE = {
 'leader': 'Roark Gardenia Maylene Crasher_Wake Fantina Byron Candice Volkner Falkner Bugsy Whitney Morty Chuck Jasmine Pryce Clair Brock Misty Lt_Surge Erika Janine Sabrina Blaine Blue',
 'elite4': 'Aaron Bertha Flint Lucian Will Koga Bruno Karen',
 'champion': 'Cynthia Lance',
 'frontier': 'Palmer Argenta Dahlia Darach_Caitlin Thorton',
 'villain': 'Cyrus Mars Jupiter Saturn Charon Galactic_Grunt_F Galactic_Grunt_M Giovanni Archer Ariana Proton Petrel Rocket_Grunt_F Rocket_Grunt_M',
 'protagonist': 'Lucas Dawn Ethan Lyra Ethan_2 Lyra_2',
 'rival': 'Barry Silver',
 'special': 'Rowan Oak Looker Buck Cheryl Marley Mira Riley Red Eusine Kimono_Girl Sage_KO Li',
}
ROLEMAP = {n: r for r, ns in ROLE.items() for n in ns.split()}

def classify(t):
    game = 'DP' if ' DP ' in f' {t} ' or t.startswith('DP ') else 'Pt' if ' Pt ' in f' {t} ' or t.startswith('Pt ') else 'HGSS'
    back = 'back' in t.lower()
    beta = 'beta' in t.lower()
    core = t.replace('Spr ', '').replace(game + ' ', '').replace('GoldHGSS', 'Ethan').replace(' Back', '').replace(' back', '').replace(' beta', '').replace(' Beta', '')
    key = core.strip().replace(' ', '_')
    role = 'back' if back else ROLEMAP.get(key, 'class')
    return game, role, beta, core.strip()

def luma(c):
    r, g, b = c
    return 0.299*r + 0.587*g + 0.114*b

rows = []
for i, t in enumerate(titles):
    im = np.array(Image.open(f'{src}/{i:03d}.png').convert('RGBA'))
    W, H = meta[t]['w'], meta[t]['h']
    im = im[:H, :W]
    a = im[:, :, 3] > 0
    ys, xs = np.where(a)
    px = im[a][:, :3]
    cols, counts = np.unique(px, axis=0, return_counts=True)
    # 5-bit check: DS/GBA colours are 15-bit; wiki rips are usually v<<3 (multiples of 8) or v<<3|v>>2
    low3 = set((cols & 7).flatten().tolist())
    # edge pixels: opaque with a transparent 4-neighbour
    pad = np.pad(a, 1)
    edge = a & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    el = np.array([luma(c) for c in im[edge][:, :3]])
    darkest = min(luma(c) for c in cols)
    # "outline" = edge pixel within 40 luma of the darkest colour
    outline_share = float((el <= darkest + 40).mean())
    # interior dark lines: non-edge pixels that are outline-dark
    inner = a & ~edge
    il = np.array([luma(c) for c in im[inner][:, :3]]) if inner.any() else np.array([0])
    inner_dark = float((il <= darkest + 40).mean())
    # hue families and value steps
    hsv = [colorsys.rgb_to_hsv(*(c / 255)) for c in cols]
    sat = [h for h in hsv if h[1] > 0.18 and h[2] > 0.15]
    fam = {}
    for h, s, v in sat:
        fam.setdefault(int(((h * 360) + 15) // 30) % 12, []).append(v)
    steps = [len(v) for v in fam.values()]
    game, role, beta, core = classify(t)
    rows.append(dict(
        idx=i, title=t, game=game, role=role, beta=beta, name=core,
        canvas=[W, H], animated=bool(meta[t]['apng_duration']),
        bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        fig_w=int(xs.max() - xs.min() + 1), fig_h=int(ys.max() - ys.min() + 1),
        top=int(ys.min()), feet=int(ys.max()), left=int(xs.min()), right=int(W - 1 - xs.max()),
        cx=round(float(xs.mean()), 1), occupancy=round(float(a.sum()) / (W * H), 3),
        opaque_px=int(a.sum()), colours=int(len(cols)), low3bits=sorted(low3),
        darkest_rgb=[int(v) for v in cols[np.argmin([luma(c) for c in cols])]],
        outline_share=round(outline_share, 3), inner_dark_share=round(inner_dark, 3),
        hue_families=len(fam), max_steps_per_family=max(steps) if steps else 0,
        top_colour_share=round(float(counts.max()) / a.sum(), 3),
    ))
json.dump(rows, open(out, 'w'), indent=1)

def summ(sel, label):
    if not sel: return
    f = lambda k: (min(r[k] for r in sel), round(st.median(r[k] for r in sel), 1), max(r[k] for r in sel))
    print(f"{label:28s} n={len(sel):3d} colours {f('colours')} fig_h {f('fig_h')} fig_w {f('fig_w')} "
          f"top {f('top')} feet {f('feet')} cx {f('cx')} occ {f('occupancy')} outline {f('outline_share')} inner_dark {f('inner_dark_share')}")

std = [r for r in rows if r['canvas'] == [80, 80]]
print('ALL 80x80', end=' '); summ(std, '')
for g in ['DP', 'Pt', 'HGSS']:
    summ([r for r in std if r['game'] == g and r['role'] != 'back'], f'{g} fronts')
    summ([r for r in std if r['game'] == g and r['role'] == 'back'], f'{g} backs')
for role in ['class', 'leader', 'elite4', 'champion', 'frontier', 'villain', 'protagonist', 'rival', 'special']:
    summ([r for r in std if r['role'] == role], f'role {role}')
summ([r for r in std if r['beta']], 'betas')
summ([r for r in std if r['animated']], 'animated (1 frame)')
summ([r for r in std if not r['animated'] and r['role'] != 'back'], 'static fronts')
print('non-80x80:', [(r['title'], r['canvas']) for r in rows if r['canvas'] != [80, 80]])
print('low 3 bits seen:', sorted({b for r in rows for b in r['low3bits']}))
print('colour count > 15:', [(r['title'], r['colours']) for r in rows if r['colours'] > 15])
print('feet histogram (80x80 fronts):', np.bincount([r['feet'] for r in std if r['role'] != 'back']).nonzero()[0].tolist())
