# Convert Project Octagram Hero_01 (RPG Maker 4x4 sheet, 2x scale) to GBA 32x32 walking/running sheets
import sys, numpy as np
from PIL import Image
SRC, OUTDIR = sys.argv[1], sys.argv[2]
a = np.array(Image.open(SRC).convert('RGBA'))[0::2, 0::2]   # native 128x128, 4x4 frames of 32x32
# palette slots keep Brendan's roles: 1-4 skin, 5-8 outfit, 9-10 hair
PAL = [(115,197,164),
       (248,208,184),(216,152,112),(176,108,84),(120,64,64),     # skin light, mid, (spare shade), dark
       (116,85,63),(97,69,53),(136,136,136),(43,43,43),           # jacket brown, dark brown, gray, near black
       (92,92,92),(77,77,79),                                      # hair, hair shade
       (200,200,200),(160,184,184),(51,85,150),(232,232,248),(0,0,0)]
MERGE = {(136,160,160):(136,136,136)}
lut = {c:i for i,c in enumerate(PAL) if i}
def frame(r, c, dy=1):
    f = a[r*32:(r+1)*32, c*32:(c+1)*32]
    out = np.zeros((32,32), np.uint8)
    for y in range(32):
        for x in range(32):
            p = f[y,x]
            if p[3] == 0: continue
            col = MERGE.get(tuple(int(v) for v in p[:3]), tuple(int(v) for v in p[:3]))
            if 0 <= y+dy < 32: out[y+dy, x] = lut[col]
    return out
DOWN, LEFT, RIGHT, UP = 0, 1, 2, 3
# GBA order: down, up, left stand; down x2, up x2, left x2 steps (right = flipped left)
frames = [frame(DOWN,0), frame(UP,0), frame(LEFT,0),
          frame(DOWN,1), frame(DOWN,3), frame(UP,1), frame(UP,3), frame(LEFT,1), frame(LEFT,3)]
sheet = np.concatenate(frames, axis=1)
im = Image.fromarray(sheet, 'P'); im.putpalette([v for c in PAL for v in c])
im.save(OUTDIR + '/walking.png'); im.save(OUTDIR + '/running.png')
with open(OUTDIR + '/brendan.pal', 'w', newline='\r\n') as fh:
    fh.write('JASC-PAL\n0100\n16\n')
    for c in PAL: fh.write('%d %d %d\n' % c)
refl = [PAL[0]] + [tuple(int(c[k]*0.5 + (240,240,255)[k]*0.5) for k in range(3)) for c in PAL[1:14]] + [(255,255,255),(106,115,106)]
with open(OUTDIR + '/brendan_reflection.pal', 'w', newline='\r\n') as fh:
    fh.write('JASC-PAL\n0100\n16\n')
    for c in refl: fh.write('%d %d %d\n' % c)
print('frames ok', sheet.shape)
