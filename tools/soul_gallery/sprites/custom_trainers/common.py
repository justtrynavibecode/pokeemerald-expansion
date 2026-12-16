# Shared helpers for the Soul Gallery custom trainer sprites
import numpy as np
from PIL import Image

def load_half(path, phase):
    """Load a 2x-scaled sheet back to native pixels (RGBA uint8, transparent = 0)."""
    a = np.array(Image.open(path).convert('RGBA'))
    py, px = phase
    h = a[py::2, px::2].copy()
    h[h[:, :, 3] < 128] = 0
    h[h[:, :, 3] >= 128, 3] = 255
    return h

def cell(sheet, col, row, w=32, h=32):
    return sheet[row*h:(row+1)*h, col*w:(col+1)*w].copy()

def rgb(px):
    return (int(px[0]), int(px[1]), int(px[2]))

def mask_of(f, colors):
    m = np.zeros(f.shape[:2], bool)
    for c in colors:
        m |= (f[:, :, 3] > 0) & (f[:, :, 0] == c[0]) & (f[:, :, 1] == c[1]) & (f[:, :, 2] == c[2])
    return m

def rows_with(f, colors):
    return np.where(mask_of(f, colors).any(1))[0]

def opaque_rows(f):
    return np.where(f[:, :, 3].any(1))[0]

def shift(f, dx, dy):
    out = np.zeros_like(f)
    H, W = f.shape[:2]
    ys, xs = np.where(f[:, :, 3] > 0)
    for y, x in zip(ys, xs):
        ty, tx = y+dy, x+dx
        if 0 <= ty < H and 0 <= tx < W:
            out[ty, tx] = f[y, x]
    return out

def paste(dst, src, dx, dy):
    out = dst.copy()
    H, W = dst.shape[:2]
    ys, xs = np.where(src[:, :, 3] > 0)
    for y, x in zip(ys, xs):
        ty, tx = y+dy, x+dx
        if 0 <= ty < H and 0 <= tx < W:
            out[ty, tx] = src[y, x]
    return out

def fit_canvas(f, w, h, anchor_bottom=True):
    """Place frame f centered horizontally into a w x h canvas, keeping the feet line."""
    out = np.zeros((h, w, 4), np.uint8)
    H, W = f.shape[:2]
    ox = (w - W)//2
    oy = (h - H) if anchor_bottom else 0
    ys, xs = np.where(f[:, :, 3] > 0)
    for y, x in zip(ys, xs):
        ty, tx = y+oy, x+ox
        if 0 <= ty < h and 0 <= tx < w:
            out[ty, tx] = f[y, x]
    return out

def to_index(f, pal):
    """RGBA frame whose colours are all exact palette entries -> index array."""
    lut = {c: i for i, c in enumerate(pal) if i}
    out = np.zeros(f.shape[:2], np.uint8)
    ys, xs = np.where(f[:, :, 3] > 0)
    for y, x in zip(ys, xs):
        c = rgb(f[y, x])
        if c not in lut:
            raise ValueError('colour %s at %d,%d not in palette' % (c, x, y))
        out[y, x] = lut[c]
    return out

def nearest_index(f, pal):
    p = np.array(pal[1:], int)
    out = np.zeros(f.shape[:2], np.uint8)
    ys, xs = np.where(f[:, :, 3] > 0)
    for y, x in zip(ys, xs):
        d = ((p - f[y, x, :3].astype(int))**2).sum(1)
        out[y, x] = int(np.argmin(d)) + 1
    return out

def save_indexed(idx, pal, path):
    im = Image.fromarray(idx.astype(np.uint8), 'P')
    flat = [v for c in pal for v in c]
    flat += [0] * (768 - len(flat))
    im.putpalette(flat)
    im.save(path)

def write_jasc(pal, path):
    with open(path, 'w', newline='\r\n') as fh:
        fh.write('JASC-PAL\n0100\n%d\n' % len(pal))
        for c in pal:
            fh.write('%d %d %d\n' % tuple(c))

def preview(frames, pal=None, scale=4, cols=None, bg=(190, 190, 190)):
    """frames: list of RGBA arrays or index arrays (with pal)."""
    imgs = []
    for f in frames:
        if f.ndim == 2:
            p = np.array(pal, np.uint8)
            rgba = np.zeros(f.shape + (4,), np.uint8)
            rgba[..., :3] = p[f]
            rgba[..., 3] = (f > 0) * 255
            f = rgba
        imgs.append(f)
    cols = cols or len(imgs)
    hh = max(f.shape[0] for f in imgs); ww = max(f.shape[1] for f in imgs)
    rows = (len(imgs)+cols-1)//cols
    out = Image.new('RGB', (cols*(ww+2), rows*(hh+2)), (255, 255, 255))
    for i, f in enumerate(imgs):
        im = Image.fromarray(f.astype(np.uint8), 'RGBA')
        b = Image.new('RGBA', im.size, bg+(255,)); b.alpha_composite(im)
        out.paste(b.convert('RGB'), ((i % cols)*(ww+2), (i//cols)*(hh+2)))
    return out.resize((out.width*scale, out.height*scale), Image.NEAREST)
