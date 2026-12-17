"""Work out what each frame of each strip is, from the pixels.

For every frame we compare the head area (rows 0-15) against the three
standing frames (0 = down, 1 = up, 2 = left) and against frame 2 mirrored
(= facing right). Writes raw/order.json and prints a summary.
"""
import json
from collections import Counter
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).parent
idx = json.load(open(HERE / "raw/index.json"))


def frames(cid, n):
    s = np.array(Image.open(HERE / f"raw/{cid}.png")).astype(int)
    return [s[32 * i:32 * i + 32] for i in range(n)]


def dist(a, b):
    m = (a[..., 3] > 0) | (b[..., 3] > 0)
    d = np.abs(a[..., :3] * (a[..., 3:] > 0) - b[..., :3] * (b[..., 3:] > 0)).sum(-1)
    return float(d[:16][m[:16]].mean()) if m[:16].any() else 0.0


out = {}
patterns = Counter()
for e in idx:
    fr = frames(e["id"], e["frames"])
    refs = {"S": fr[0], "N": fr[1], "W": fr[2], "E": fr[2][:, ::-1]}
    labels = []
    for i, f in enumerate(fr):
        best = min(refs, key=lambda k: dist(f, refs[k]))
        labels.append(best)
    out[e["id"]] = labels
    patterns["".join(labels)] += 1
json.dump(out, open(HERE / "raw/order.json", "w"), indent=1)
for p, n in patterns.most_common():
    print(p, n, [k for k, v in out.items() if "".join(v) == p][:12])
