import os
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
O = os.environ.get('OCTAGRAM_DIR', '/tmp/octa_zip/Project Octagram') + '/'
V = os.environ.get('GEN4_OW_DIR', '/tmp/g4ow_zip') + '/'

# Map palette: same slot roles as the battle picture where it matters for the colour picker
MPAL = [(115, 197, 164),
        (248, 208, 184), (216, 152, 112), (24, 24, 36), (120, 64, 64),   # 1-2 skin, 3 hair darkest, 4 skin dark
        (70, 124, 138), (32, 92, 112), (16, 58, 76),                      # 5-7 jacket teal
        (0, 0, 0),                                                         # 8 outline
        (72, 72, 96), (44, 44, 62),                                        # 9-10 hair
        (136, 176, 206), (240, 240, 248), (226, 96, 124),                  # 11 cyan, 12 white, 13 pink
        (214, 198, 182), (168, 146, 140)]                                  # 14-15 beige

# Octagram hero colours
HAIR1, HAIR2, DARK, BLACK = (92, 92, 92), (77, 77, 79), (43, 43, 43), (0, 0, 0)
SKIN1, SKIN2, SKIN3 = (248, 208, 184), (216, 152, 112), (120, 64, 64)
JACKET, SHOE, JGRAY, COLLAR, SHIRT, EYEW, EYEB, PANTSH = (116, 85, 63), (97, 69, 53), (136, 136, 136), (200, 200, 200), (160, 184, 184), (232, 232, 248), (51, 85, 150), (136, 160, 160)

def regions(f):
    jr = rows_with(f, [JACKET, JGRAY, SHIRT])
    head_end = jr.min() - 1
    pants_start = rows_with(f, [JACKET]).max() + 1
    return head_end, pants_start

def recolor_walk(f):
    head_end, pants_start = regions(f)
    out = np.zeros_like(f)
    P = lambda i: MPAL[i] + (255,)
    for y in range(32):
        for x in range(32):
            if not f[y, x, 3]: continue
            c = rgb(f[y, x])
            if c == BLACK: i = 8
            elif c == HAIR1: i = 9
            elif c == HAIR2: i = 10
            elif c == DARK: i = 3 if y <= head_end else (7 if y < pants_start else 14)
            elif c == SKIN1: i = 1
            elif c == SKIN2: i = 2
            elif c == SKIN3: i = 4
            elif c == JACKET: i = 6
            elif c == JGRAY: i = 5
            elif c == COLLAR: i = 12 if y <= head_end else 13
            elif c == SHIRT: i = 5
            elif c == EYEW: i = 12
            elif c == EYEB: i = 7
            elif c == PANTSH: i = 14
            elif c == SHOE: i = 10
            else: raise ValueError(c)
            out[y, x] = P(i)
    # pants: lighten the dark-beige fill so the legs read as light beige pants
    return out


def face_span(f, e):
    m = mask_of(f[e:e+3], [SKIN1, SKIN2])
    xs = np.where(m.any(0))[0]
    return xs.min(), xs.max()

def headband(f, band_top, span):
    """2-row headband: cyan with a white shine on top, teal underneath."""
    out = f.copy()
    x0, x1 = span
    for k in range(2):
        y = band_top + k
        for x in range(x0, x1+1):
            if not f[y, x, 3]: continue
            if k == 0: col = 12 if x0+2 <= x <= x1-3 else 11
            else: col = 11 if x0+1 <= x <= x1-1 else 5
            out[y, x] = MPAL[col] + (255,)
    return out

def eye_row(f):
    r = rows_with(f, [EYEB])
    return r.min() if len(r) else None

def walk_frame(f, direction, off=3):
    """direction: 0 down, 1 left, 2 right, 3 up (sheet rows)."""
    e = eye_row(f); top = opaque_rows(f).min()
    g = recolor_walk(f)
    if direction == 0:
        sp = face_span(f, e); sp = (sp[0]-1, sp[1]+1)
    elif direction in (1, 2):
        xs = np.where(f[e-off, :, 3] > 0)[0]; sp = (xs.min()+1, xs.max()-1)
    else:
        e = top + 13
        xs = np.where(f[e-off, :, 3] > 0)[0]; cx = (xs.min()+xs.max())//2; sp = (cx-7, cx+7)
    return headband(g, e-off, sp)

# ---------- head swap onto other bodies ----------
WALK = load_half(O + 'Hero_01.png', (0, 0))
def walk_head(direction):
    """Recoloured walk stand frame (with headband) cut at the chin, plus its chin row."""
    f = cell(WALK, 0, direction)
    head_end, _ = regions(f)
    g = walk_frame(f, direction)
    g[head_end+1:] = 0
    return g, head_end

def silhouette_cx(f, y0, y1):
    xs = np.where(f[y0:y1+1, :, 3].any(0))[0]
    return (xs.min() + xs.max()) / 2

def swap_head(body, body_head_end, direction, dx_adj=0, dy_adj=0, keep=None):
    """Erase the body's head (rows <= body_head_end) and paste the hero's walk head there,
    lining up the chins. keep: mask of body pixels to keep anyway (hands etc)."""
    head, he = walk_head(direction)
    top_b = opaque_rows(body).min()
    cx_b = silhouette_cx(body, top_b, body_head_end)
    top_h = opaque_rows(head).min()
    cx_h = silhouette_cx(head, top_h, he)
    dy = body_head_end - he + dy_adj
    dx = int(round(cx_b - cx_h)) + dx_adj
    out = body.copy()
    out[:body_head_end+1] = 0
    if keep is not None:
        out[keep] = body[keep]
    out = paste(out, head, dx, dy)
    return out

def bike_head_end(f):
    e = eye_row(f)
    m = mask_of(f, [JACKET, SHOE])
    for y in range(e+1, 32):
        if m[y].any():
            return y - 1
    raise ValueError

def recolor_bike_body(f, direction, head_end):
    legs_start = {0: 24, 1: 24, 2: 24, 3: 23}[direction]
    top = opaque_rows(f).min()
    legs_start = legs_start + (top - 5 if direction != 1 and direction != 2 else top - 6)
    m = {BLACK: 8, SKIN1: 1, SKIN2: 2, SKIN3: 4, EYEW: 12,
         (56, 56, 80): 10, (48, 48, 56): 10, (48, 48, 48): 3, (47, 46, 47): 3,
         (88, 96, 128): 9, (104, 104, 144): 9, (160, 152, 192): 11, HAIR1: 9, HAIR2: 10, DARK: 7}
    out = f.copy()
    for y in range(head_end+1, 32):
        for x in range(32):
            if not f[y, x, 3]: continue
            c = rgb(f[y, x])
            if c == JACKET: i = 14 if y >= legs_start else 6
            elif c == SHOE: i = 15 if y >= legs_start else 7
            else: i = m[c]
            out[y, x] = MPAL[i] + (255,)
    return out

def bike_up(f):
    """Back view on the bike: only hair shows, so recolour it and draw the headband."""
    top = opaque_rows(f).min()
    # chin/neck: first row below the hair that has skin (hands) or brown
    hair_end = rows_with(f, [HAIR1]).max()
    m = {BLACK: 8, SKIN1: 1, SKIN2: 2, SKIN3: 4, EYEW: 12, HAIR1: 9, HAIR2: 10,
         (56, 56, 80): 10, (48, 48, 56): 10, (48, 48, 48): 3, (47, 46, 47): 3,
         (88, 96, 128): 9, (104, 104, 144): 9, (160, 152, 192): 11}
    out = f.copy()
    for y in range(32):
        for x in range(32):
            if not f[y, x, 3]: continue
            c = rgb(f[y, x])
            if c == DARK: i = 3 if y <= hair_end + 1 else 7
            elif c == JACKET: i = 6 if y < top + 20 else 14
            elif c == SHOE: i = 7 if y < top + 20 else 15
            else: i = m[c]
            out[y, x] = MPAL[i] + (255,)
    y = top + 10
    xs = np.where(f[y, :, 3] > 0)[0]; cx = (xs.min()+xs.max())//2
    return headband(out, y, (cx-7, cx+7))

def bike_frame(f, direction):
    if direction == 3:
        return bike_up(f)
    he = bike_head_end(f)
    return swap_head(recolor_bike_body(f, direction, he), he, direction)

# ---------- Ethan (VanillaSunshine) bodies with the hero head ----------
E_CAP = [(248, 176, 32), (184, 112, 32)]
E_MAP = {(0, 0, 0): 8, (248, 208, 184): 1, (216, 160, 120): 2, (120, 64, 64): 4,
         (192, 56, 56): 6, (240, 104, 72): 13, (56, 64, 64): 7, (72, 96, 96): 5,
         (184, 176, 208): 14, (152, 144, 176): 15, (144, 136, 168): 15, (40, 40, 56): 10,
         (232, 232, 248): 12}
ROD = [(240, 104, 72), (192, 56, 56)]

def ethan_head_end(f):
    return rows_with(f, E_CAP).min() + 13

def ethan_body(f, direction, keep_rod=False):
    he = ethan_head_end(f)
    out = np.zeros_like(f)
    for y in range(he+1, f.shape[0]):
        for x in range(f.shape[1]):
            if f[y, x, 3]:
                out[y, x] = MPAL[E_MAP[rgb(f[y, x])]] + (255,)
    keep = None
    if keep_rod:
        rod = mask_of(f, ROD)
        rod[he+1:] = False
        # the rod's dark edge next to the red line
        dark = mask_of(f, [(56, 64, 64)])
        near = np.zeros_like(rod)
        near[1:] |= rod[:-1]; near[:-1] |= rod[1:]; near[:, 1:] |= rod[:, :-1]; near[:, :-1] |= rod[:, 1:]
        keep = rod | (dark & near)
        keep[he+1:] = False
        for y, x in zip(*np.where(keep)):
            out[y, x] = MPAL[E_MAP[rgb(f[y, x])]] + (255,)
    return out, he, keep

def ethan_swap(f, direction, keep_rod=False, dy_adj=0):
    body, he, keep = ethan_body(f, direction, keep_rod)
    head, hhe = walk_head(direction)
    top_b = opaque_rows(f).min() if not keep_rod else rows_with(f, E_CAP).min()
    capm = mask_of(f, E_CAP + [(56, 64, 64), (72, 96, 96)])
    capm[he+1:] = False
    xs = np.where(capm.any(0))[0]; cx_b = (xs.min()+xs.max())/2
    cx_h = silhouette_cx(head, opaque_rows(head).min(), hhe)
    dy = he - hhe + dy_adj
    dx = int(round(cx_b - cx_h))
    out = body.copy()
    if keep is not None:
        pass
    out = paste(out, head, dx, dy)
    return out

def run_from_walk(f, direction):
    """Running: lean the upper body 1px into the direction of travel."""
    g = walk_frame(f, direction)
    _, pants_start = regions(f)
    upper = g.copy(); upper[pants_start:] = 0
    lower = g.copy(); lower[:pants_start] = 0
    dx = {0: 0, 1: -1, 2: 1, 3: 0}[direction]
    return paste(lower, shift(upper, dx, 1), 0, 0)
