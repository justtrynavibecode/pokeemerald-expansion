"""General decoder: magenta table of fixed-width cells, given row heights (css px).
usage: decode2.py shot.png cols cellw rowheights(comma) first_index out_dir [count]
Scale is taken from the table width; each css pixel is sampled at its centre,
and every block's interior is checked to be one flat colour (nearest-neighbour proof)."""
import sys, json, numpy as np
from PIL import Image
shot, cols, cw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
rh = [int(v) for v in sys.argv[4].split(',')]
first, out = sys.argv[5], sys.argv[6]
idx = json.load(open('/tmp/g4t/order.json'))[first[4:]] if first.startswith('key:') else None
if idx is None: first = int(first)
count = len(idx) if idx else (int(sys.argv[7]) if len(sys.argv) > 7 else cols*len(rh))
titles = json.load(open('/tmp/g4t/titles.json'))
im = np.array(Image.open(shot).convert('RGB'))
mag = (im[:,:,0]==255)&(im[:,:,1]==0)&(im[:,:,2]==255)
ys, xs = np.where(mag)
x0, x1, y0 = xs.min(), xs.max()+1, ys.min()
s = (x1-x0)/(cols*cw)
CH = sum(rh); CW = cols*cw
full = np.zeros((CH, CW, 3), np.uint8); bad = 0
for cy in range(CH):
    b0, b1 = y0+cy*s, y0+(cy+1)*s
    if int(b1) >= im.shape[0]: break
    for cx in range(CW):
        a0, a1 = x0+cx*s, x0+(cx+1)*s
        blk = im[int(np.ceil(b0+0.6)):int(np.floor(b1-0.6)), int(np.ceil(a0+0.6)):int(np.floor(a1-0.6))].reshape(-1,3)
        c = im[int((b0+b1)/2), int((a0+a1)/2)]
        if len(blk) and (blk != c).any(): bad += 1
        full[cy, cx] = c
ry = np.cumsum([0]+rh)
n = 0
for i in range(count):
    r, c = divmod(i, cols)
    cell = full[ry[r]:ry[r+1], c*cw:(c+1)*cw]
    m = ~((cell[:,:,0]==255)&(cell[:,:,1]==0)&(cell[:,:,2]==255))
    if not m.any():
        k = idx[i] if idx else first+i
        print('EMPTY cell', k, titles[k]); continue
    rgba = np.dstack([cell, np.where(m,255,0).astype(np.uint8)])
    k = idx[i] if idx else first+i
    Image.fromarray(rgba, 'RGBA').save(f'{out}/{k:03d}.png'); n += 1
print(f'scale {s:.4f} nonuniform {bad} saved {n}')
