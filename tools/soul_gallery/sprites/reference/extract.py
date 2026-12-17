"""Cut the Platinum reference sheets into frames and measure them.

usage: python3 extract.py   (writes frames/<who>/<id>.png, frames.json, contact sheets)
Cells are the light boxes (136,184,176) on the dark teal sheet (0,128,128).
"""
import json, os
import numpy as np
from PIL import Image
from scipy import ndimage

SHEET_BG = (0, 128, 128)
CELL_BG = (136, 184, 176)
HERE = os.path.dirname(os.path.abspath(__file__))


def cells(im):
    m = (np.abs(im - np.array(SHEET_BG)).sum(2) != 0)
    lab, n = ndimage.label(m)
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        y, x = sl
        h, w = y.stop - y.start, x.stop - x.start
        if w < 12 or h < 12:
            continue
        box = im[y, x]
        cellfrac = (np.abs(box - np.array(CELL_BG)).sum(2) == 0).mean()
        if cellfrac < 0.2:   # credits text / logo, not a frame cell
            continue
        out.append((x.start, y.start, w, h))
    out.sort(key=lambda b: (b[1], b[0]))
    return out


def main():
    data = {}
    for who in ('dawn', 'lucas'):
        im = np.array(Image.open(os.path.join(HERE, 'sheets/platinum_%s.png' % who)).convert('RGB')).astype(int)
        os.makedirs(os.path.join(HERE, 'frames', who), exist_ok=True)
        rec = []
        for k, (x, y, w, h) in enumerate(cells(im)):
            box = im[y:y + h, x:x + w]
            fg = np.abs(box - np.array(CELL_BG)).sum(2) != 0
            ys, xs = np.where(fg)
            cols = sorted({tuple(c) for c in box[fg]})
            rgba = np.zeros((h, w, 4), np.uint8)
            rgba[..., :3] = box
            rgba[..., 3] = fg * 255
            Image.fromarray(rgba).save(os.path.join(HERE, 'frames', who, '%03d.png' % k))
            rec.append({'id': k, 'x': x, 'y': y, 'w': w, 'h': h,
                        'bbox': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None,
                        'colors': len(cols)})
        data[who] = rec
    with open(os.path.join(HERE, 'frames.json'), 'w') as f:
        json.dump(data, f, indent=1)
    return data


if __name__ == '__main__':
    d = main()
    for who, rec in d.items():
        sizes = {}
        for r in rec:
            sizes.setdefault((r['w'], r['h']), []).append(r['id'])
        print(who, len(rec), 'frames')
        for s, ids in sorted(sizes.items()):
            print('  %dx%d: %d frames  e.g. %s' % (s[0], s[1], len(ids), ids[:6]))
