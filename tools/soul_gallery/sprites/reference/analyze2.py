"""Second-pass measurements: intro run, silhouettes, throw, head ratio, outline."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).parent
BG = (136, 184, 176)

def load(who, i):
    a = np.array(Image.open(HERE / f"frames/{who}/{i:03d}.png").convert("RGBA"))
    return a

def mask(a):
    return a[..., 3] > 0

def bbox(m):
    ys, xs = np.nonzero(m)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())

def same(a, b):
    return bool((a == b).all())

out = {}
for who in ("lucas", "dawn"):
    r = {}
    run = [load(who, i) for i in range(140, 144)]
    r["intro_run_bbox"] = [bbox(mask(f)) for f in run]
    r["intro_run_0eq2"] = same(run[0], run[2])
    r["intro_run_1eq3"] = same(run[1], run[3])
    r["intro_run_0_mirror_2"] = same(run[0][:, ::-1], run[2])
    r["intro_run_px_diff_0_2"] = int((run[0] != run[2]).any(-1).sum())
    r["intro_run_px_diff_1_3"] = int((run[1] != run[3]).any(-1).sum())
    sil = [load(who, i) for i in range(144, 148)]
    sb = [bbox(mask(f)) for f in sil]
    r["sil_bbox"] = sb
    hs = [b[3] - b[1] + 1 for b in sb]
    r["sil_heights"] = hs
    r["sil_height_ratios"] = [round(hs[i + 1] / hs[i], 3) for i in range(3)]
    r["sil_bottom_y"] = [b[3] for b in sb]
    r["sil_center_x"] = [round((b[0] + b[2]) / 2, 1) for b in sb]
    thr = [load(who, i) for i in range(135, 140)]
    r["throw_bbox"] = [bbox(mask(f)) for f in thr]
    r["throw_px_diff_vs_prev"] = [int((thr[i] != thr[i - 1]).any(-1).sum()) for i in range(1, 5)]
    # outline: fraction of edge pixels (opaque with a transparent 4-neighbour) that are black / darkest
    def edge_colors(a):
        m = mask(a)
        pad = np.pad(m, 1)
        nb = ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
        e = m & nb
        cols = {}
        for c in map(tuple, a[e][:, :3]):
            cols[c] = cols.get(c, 0) + 1
        tot = sum(cols.values())
        return sorted(((round(v / tot, 3), [int(x) for x in k]) for k, v in cols.items()), reverse=True)[:4]
    r["edge_colors_walk"] = edge_colors(load(who, 0))
    r["edge_colors_front"] = edge_colors(load(who, 134))
    r["edge_colors_back"] = edge_colors(load(who, 135))
    out[who] = r
json.dump(out, open(HERE / "analyze2.json", "w"), indent=1)
print(json.dumps(out, indent=1))
