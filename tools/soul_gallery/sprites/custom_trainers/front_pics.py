# Battle / trainer card pictures from carti's two character sprites.
# usage: front_pics.py ROOT BOY_IMAGE GIRL_IMAGE
#  - boy image: 49x74 on a magenta background (soft edges): each pixel is fitted
#    as a blend of a palette colour over the magenta, faint blends are background
#  - girl image: 44x66 with a transparent background
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from cleanup import cleanup
from common import save_indexed
from front_pals import MALE_PAL, FEM_PAL
from fix_fronts import fix_male, fix_female

MAGENTA = np.array([255, 0, 228.])

def blendfit(pix, pal, bg, tmin=0.5):
    pal = np.array(pal, float)
    cm = pal - bg; v = pix - bg
    t = np.clip((v @ cm.T) / ((cm**2).sum(1) + 1e-9), 0, 1)
    rec = bg + t[:, :, None] * cm[None]
    err = ((pix[:, None, :] - rec)**2).sum(2)
    k = np.argmin(err, 1); tt = t[np.arange(len(pix)), k]
    k = k.copy(); k[tt < tmin] = -1
    return k

def place(lab, ox, oy):
    out = np.zeros((64, 64), np.uint8)
    for y, x in zip(*np.where(lab > 0)):
        out[y + oy, x + ox] = lab[y, x]
    return out

def build(root, boy_img, girl_img):
    a = np.array(Image.open(boy_img).convert('RGB')).astype(float)
    k = blendfit(a.reshape(-1, 3), MALE_PAL[1:], MAGENTA).reshape(a.shape[:2])
    boy = cleanup(np.where(k >= 0, k + 1, 0), 8)
    g = np.array(Image.open(girl_img).convert('RGBA')).astype(float)
    pal = np.array(FEM_PAL[1:], float)
    lab = np.argmin(((g[:, :, None, :3] - pal[None, None])**2).sum(3), 2) + 1
    lab[g[:, :, 3] == 0] = 0
    girl = cleanup(lab, 8)
    save_indexed(fix_male(place(boy, 8, -2)), MALE_PAL, root + '/graphics/trainers/front_pics/brendan.png')
    save_indexed(fix_female(place(girl, 11, 3)), FEM_PAL, root + '/graphics/trainers/front_pics/may.png')
    from common import write_jasc
    write_jasc(MALE_PAL, root + '/graphics/trainers/palettes/brendan.pal')
    write_jasc(FEM_PAL, root + '/graphics/trainers/palettes/may.pal')

if __name__ == '__main__':
    build(*sys.argv[1:4])
