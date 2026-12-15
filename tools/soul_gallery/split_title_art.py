import numpy as np, json, sys
from PIL import Image
from scipy import ndimage as ndi
src, out = sys.argv[1], sys.argv[2]
a = np.asarray(Image.open(src).convert('RGBA')).astype(int)
A = a[..., 3]; R, G, B = a[..., 0], a[..., 1], a[..., 2]
L = (R + G + B) / 3
SH, SW = A.shape
edition = (R == 39) & (G == 42) & (B == 57)
sky = A == 235
cloud = A == 242
soul = (A == 253) | (A == 254)
tyr_any = (A == 255) & ~edition
tyr_black = tyr_any & (L < 30)
tyr_white = tyr_any & (L >= 200)
# Tyranitar behind front clouds: vertical closing
tyr_full = ndi.binary_closing(tyr_any, structure=np.ones((41, 1))) | tyr_any
tyr_full = ndi.binary_fill_holes(tyr_full)
# sky tone field (normalized convolution)
sig = 5
num = ndi.gaussian_filter(np.where(sky, L, 0.0), sig)
den = ndi.gaussian_filter(sky.astype(float), sig)
tone = num / np.maximum(den, 1e-3)
# fill far holes with larger blur
num2 = ndi.gaussian_filter(np.where(sky, L, 0.0), 25); den2 = ndi.gaussian_filter(sky.astype(float), 25)
tone = np.where(den > 0.05, tone, num2 / np.maximum(den2, 1e-3))
TW, TH, TOP = 240, 135, 25
def down(x):  # area average to 240x135
    return np.asarray(Image.fromarray(x.astype(np.float32)).resize((TW, TH), Image.BOX))
tone_t = down(tone)
cov = {k: down(v.astype(float)) for k, v in dict(cloud=cloud, soul=soul, ed=edition, tyr=tyr_full, tw=tyr_white).items()}
cloudL = down(np.where(cloud, L, 0.0)) / np.maximum(cov['cloud'], 1e-3)
H = 160
def pad(x, fill_row=True):
    top = np.repeat(x[:1], TOP, axis=0) if fill_row else np.zeros((TOP,) + x.shape[1:], x.dtype)
    return np.concatenate([top, x], 0)
tone160 = pad(tone_t)
# darken the added rows slightly toward the top for a natural fade
for y in range(TOP): tone160[y] *= 0.85 + 0.15 * y / TOP
tyrm = cov['tyr'] >= 0.5
# extend Tyranitar silhouette upward by extrapolating each column run in the top rows
ext = np.zeros((TOP, TW), bool)
r0 = tyrm[0]; r1 = tyrm[6]
cols0 = np.where(r0)[0]
if len(cols0):
    # shift per row = how far the silhouette edge moves between row 6 and row 0
    c1 = np.where(r1)[0]
    shift = (cols0.min() - c1.min()) / 6.0 if len(c1) else 0
    for y in range(TOP):
        d = TOP - y
        ext[y] = np.roll(r0, int(round(shift * d)))
        if shift > 0: ext[y, :int(round(shift * d))] = False
tyr160 = np.concatenate([ext, tyrm], 0)
white160 = pad(cov['tw'] >= 0.35, False) & tyr160
soul160 = pad(cov['soul'] >= 0.3, False)
ed160 = pad(cov['ed'] >= 0.5, False)
cl160 = pad(cov['cloud'] >= 0.5, False) & ~soul160 & ~ed160
clL160 = pad(cloudL, False)
# sky levels and 4x4 ordered dither
levels = [24, 40, 56, 72, 96, 120, 152, 184, 216, 248]
bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 + 1 / 32
skyidx = np.zeros((H, TW), int)
lv = np.array(levels, float)
for y in range(H):
    for x in range(TW):
        t = tone160[y, x]
        if t <= lv[0]: skyidx[y, x] = 0; continue
        if t >= lv[-1]: skyidx[y, x] = len(lv) - 1; continue
        k = np.searchsorted(lv, t) - 1
        f = (t - lv[k]) / (lv[k + 1] - lv[k])
        skyidx[y, x] = k + (1 if f > bayer[y % 4, x % 4] else 0)
# clouds: dithered tones, two banks (back / front) on a 256 px loop
CL = [48, 64, 80, 96, 112, 144, 160, 176, 192, 208, 224]
cl_lv = np.array(CL, float)
clq = np.zeros((H, TW), int)
for y in range(H):
    for x in range(TW):
        if not cl160[y, x]: continue
        t = clL160[y, x]
        if t <= cl_lv[0]: clq[y, x] = 1; continue
        if t >= cl_lv[-1]: clq[y, x] = len(CL); continue
        k = np.searchsorted(cl_lv, t) - 1
        f = (t - cl_lv[k]) / (cl_lv[k + 1] - cl_lv[k])
        clq[y, x] = k + 1 + (1 if f > bayer[y % 4, x % 4] else 0)
lab, n = ndi.label(cl160, structure=np.ones((3, 3)))
near_tyr = ndi.binary_dilation(tyr160, iterations=2)
clouds = []
for i, sl in enumerate(ndi.find_objects(lab), 1):
    m = lab[sl] == i
    if m.sum() < 3: continue
    front = bool((near_tyr[sl] & m).any())
    d = np.where(m, clq[sl], 0)
    clouds.append(dict(x=int(sl[1].start), y=int(sl[0].start), w=int(m.shape[1]), h=int(m.shape[0]), front=front,
                       d=''.join('%x' % v for v in d.flatten())))
# eye = white component nearest the source eye (~450,115)
ex, ey = 450 * 0.375, TOP + 115 * 0.375
wl, wn = ndi.label(white160, structure=np.ones((3, 3)))
best = min(((((s[0].start + s[0].stop) / 2 - ey) ** 2 + ((s[1].start + s[1].stop) / 2 - ex) ** 2, i) for i, s in enumerate(ndi.find_objects(wl), 1)))
tyrmap = np.where(tyr160, 1, 0); tyrmap[white160] = 2; tyrmap[wl == best[1]] = 3
textmap = np.where(soul160, 1, 0); textmap[ed160] = 2
res = dict(levels=levels, cloudLevels=CL, top=TOP, sky=''.join(str(v) for v in skyidx.flatten()),
           tyr=''.join(str(v) for v in tyrmap.flatten()), text=''.join(str(v) for v in textmap.flatten()), clouds=clouds)
json.dump(res, open(out + '/layers.json', 'w'))
# previews
img = np.array(levels)[skyidx].astype(np.uint8)
img2 = img.copy()
for c in clouds:
    if not c['front']:
        d = np.array([int(ch,16) for ch in c['d']]).reshape(c['h'], c['w'])
        sub = img2[c['y']:c['y'] + c['h'], c['x']:c['x'] + c['w']]; sub[d > 0] = np.array(CL)[d[d > 0] - 1]
img2[tyrmap == 1] = 0; img2[tyrmap >= 2] = 255
img2[textmap == 1] = 248; img2[textmap == 2] = 45
for c in clouds:
    if c['front']:
        d = np.array([int(ch,16) for ch in c['d']]).reshape(c['h'], c['w'])
        sub = img2[c['y']:c['y'] + c['h'], c['x']:c['x'] + c['w']]; sub[d > 0] = np.array(CL)[d[d > 0] - 1]
Image.fromarray(img2).resize((720, 480), Image.NEAREST).save(out + '/recon.png')
Image.fromarray(img).resize((720, 480), Image.NEAREST).save(out + '/sky.png')
print(len(clouds), 'clouds', [(c['x'], c['y'], c['w'], c['h'], c['front']) for c in clouds], file=sys.stderr)
