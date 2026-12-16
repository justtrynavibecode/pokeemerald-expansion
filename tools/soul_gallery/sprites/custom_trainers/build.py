import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import male as M
import girl as G
from extras import field_move_frames, watering_frames, underwater, UW_PAL

D, L, R, U = 0, 1, 2, 3          # sheet rows in both packs

def drop(f, dy):
    return shift(f, 0, dy)

def bottom(f):
    return opaque_rows(f).max()

def emerald9(get):
    """Emerald 9-frame order: down, up, left stand; down x2, up x2, left x2 steps."""
    return [get(0, D), get(0, U), get(0, L), get(1, D), get(3, D), get(1, U), get(3, U), get(1, L), get(3, L)]

def acro27(get):
    """Acro bike: 9 normal frames, then wheelie frames made by lifting the bike frames."""
    base = emerald9(get)
    up = lambda f, n: shift(f, 0, -n)
    out = list(base)
    for d in (D, U, L):
        s, a, b = get(0, d), get(1, d), get(3, d)
        out += [up(s, 1), up(s, 2)]       # back-wheel balance
        out += [up(s, 2), up(s, 1)]       # front-wheel hop
    for d in (D, U, L):
        out += [up(get(1, d), 1), up(get(3, d), 1)]   # moving wheelie
    # Emerald order: 9,10 S back; 11,12 S front; 13,14 N back; 15,16 N front; 17,18 W back; 19,20 W front; 21..26 moving S,N,W
    return out

def head_cx_of(f, hair_rgb):
    m = mask_of(f, hair_rgb)
    ys = np.where(m.any(1))[0]
    m[ys.min()+8:] = False
    xs = np.where(m.any(0))[0]
    return (xs.min() + xs.max()) / 2

def crop_fish(f, ref_cx, hair_rgb, feet):
    """48x40 fishing cell -> 32x32 frame with the head centred like the walk frames."""
    cx = head_cx_of(f, hair_rgb)
    dx = int(round(ref_cx - cx))
    dy = 30 - feet
    out = np.zeros((32, 32, 4), np.uint8)
    ys, xs = np.where(f[:, :, 3] > 0)
    for y, x in zip(ys, xs):
        ty, tx = y + dy, x + dx
        if 0 <= ty < 32 and 0 <= tx < 32:
            out[ty, tx] = f[y, x]
    return out

def fish12(cells, walk_get, hair_rgb):
    """cells(col,row) -> processed 48x40 frame. Emerald: west 0-3, north 4-7, south 8-11;
    frame 0 rod raised ... frame 3 cast."""
    out = []
    for d in (L, U, D):
        frames = [cells(c, d) for c in range(4)]
        feet = min(bottom(fr) for fr in frames)
        ref_cx = head_cx_of(walk_get(0, d), hair_rgb)
        for c in (3, 2, 1, 0):
            out.append(crop_fish(frames[c], ref_cx, hair_rgb, feet))
    return out

def surf6(get):
    fr = [get(0, D), get(1, D), get(0, U), get(1, U), get(0, L), get(1, L)]
    dy = 30 - bottom(fr[0])
    return [drop(f, dy) for f in fr]

def sheet(frames, pal):
    idx = [to_index(f, pal) if f.ndim == 3 else f for f in frames]
    return np.concatenate(idx, axis=1)

def build_boy():
    P = M.MPAL
    W = M.WALK
    B = load_half(M.O + 'Hero_01_Bike.png', (0, 0))
    S = load_half(M.V + 'boy_surf.png', (0, 1))
    F = load_half(M.V + 'boy_fish_offset.png', (0, 1))
    DV = load_half(M.O + 'Hero_01_Dive.png', (0, 0))
    wk = lambda c, d: drop(M.walk_frame(cell(W, c, d), d), 1)
    rn = lambda c, d: drop(M.run_from_walk(cell(W, c, d), d), 1)
    bk = lambda c, d: drop(M.bike_frame(cell(B, c, d), d), 1)
    sf = lambda c, d: M.ethan_swap(cell(S, c, d), d)
    fc = lambda c, d: M.ethan_swap(cell(F, c, d, 48, 40), d, True)
    hair = [P[9], P[10], P[3]]
    out = {
        'walking': emerald9(wk),
        'running': emerald9(rn),
        'mach_bike': emerald9(bk),
        'acro_bike': acro27(bk),
        'surfing': surf6(sf),
        'fishing': fish12(fc, wk, hair),
        'field_move': field_move_frames(wk(0, D), P, sleeve=6, skin=1, outline=8, red=13, white=12),
        'watering': watering_frames([wk(0, D), wk(0, U), wk(0, L)], P, body=11, light=12, dark=5, outline=8, water=12),
        'decorating': [wk(0, D)],
    }
    dv = lambda c, d: drop(cell(DV, c, d), 1)
    out['underwater'] = [underwater(dv(0, D)), underwater(dv(0, U)), underwater(dv(0, L)), underwater(dv(1, L))]
    return out, P

def build_girl():
    P = G.FPAL
    V = G.V
    WK = load_half(V + 'trchar001.png', (0, 1))
    RN = load_half(V + 'girl_run.png', (0, 1))
    BK = load_half(V + 'girl_bike.png', (0, 1))
    SF = load_half(V + 'girl_surf.png', (0, 1))
    FS = load_half(V + 'girl_fish_offset.png', (0, 1))
    DV = load_half(M.O + 'Hero_01_Dive.png', (0, 0))
    def mk(sheet_, dy=None):
        cache = {}
        def get(c, d):
            if (c, d) not in cache:
                cache[(c, d)] = G.girl_frame(cell(sheet_, c, d), d)
            return cache[(c, d)]
        st = get(0, D)
        k = 30 - bottom(st) if dy is None else dy
        return lambda c, d: drop(get(c, d), k)
    wk = mk(WK); rn = mk(RN); bk = mk(BK, dy=None)
    sfr = lambda c, d: G.girl_frame(cell(SF, c, d), d)
    def fc(c, d):
        f = cell(FS, c, d, 48, 40)
        return G.girl_frame(f, d, G.fish_keep(f))
    hair = [P[9], P[10], P[11]]
    out = {
        'walking': emerald9(wk),
        'running': emerald9(rn),
        'mach_bike': emerald9(bk),
        'acro_bike': acro27(bk),
        'surfing': surf6(sfr),
        'fishing': fish12(fc, wk, hair),
        'field_move': field_move_frames(wk(0, D), P, sleeve=6, skin=1, outline=8, red=13, white=12),
        'watering': watering_frames([wk(0, D), wk(0, U), wk(0, L)], P, body=14, light=12, dark=15, outline=8, water=12),
        'decorating': [wk(0, D)],
    }
    # underwater: the swimming body of the dive sheet with her bob haircut on top
    def dive_girl(c, d):
        f = drop(cell(DV, c, d), 1)
        head = G.t9_head(d if d != R else R)
        top = opaque_rows(f).min()
        hm = mask_of(f, [M.HAIR1, M.HAIR2, M.DARK]); hm[top+14:] = False
        g = f.copy(); g[hm] = 0
        xs = np.where(mask_of(f, [M.HAIR1, M.HAIR2]).any(0))[0]
        cx = (xs.min()+xs.max())/2
        return paste(g, head, int(round(cx - G.T9_CX[d])), top - G.T9_TOP[d])
    out['underwater'] = [underwater(dive_girl(0, D)), underwater(dive_girl(0, U)), underwater(dive_girl(0, L)), underwater(dive_girl(1, L))]
    return out, P

def reflection(P, outline=8):
    out = [P[0]]
    for i, c in enumerate(P[1:], 1):
        out.append((106, 115, 106) if i == outline else tuple(int(c[k]*0.5 + (232, 240, 255)[k]*0.5) for k in range(3)))
    return out

def fly_map_icon(walk_down, P, path):
    """16x16 head for the fly map, cut from the map sprite's front-facing frame."""
    a = walk_down
    ys, xs = np.where(a > 0); top = ys.min()
    sk = np.isin(a, [1, 2]); sx = np.where(sk[top:top+18].any(0))[0]; cx = (sx.min() + sx.max())//2
    c = a[top+1:top+17, cx-7:cx+9].copy()
    for y in range(16):
        for x in range(16):
            if c[y, x] and (x in (0, 15) or y in (0, 15)):
                c[y, x] = 8
    save_indexed(c, P, path)

def build(root):
    for who, fn in (('brendan', build_boy), ('may', build_girl)):
        frames, P = fn()
        d = root + '/graphics/object_events/pics/people/' + who
        for name, fr in frames.items():
            pal = UW_PAL if name == 'underwater' else P
            save_indexed(sheet(fr, pal), pal, '%s/%s.png' % (d, name))
        write_jasc(P, root + '/graphics/object_events/palettes/%s.pal' % who)
        write_jasc(reflection(P), root + '/graphics/object_events/palettes/%s_reflection.pal' % who)
        write_jasc(P, root + '/graphics/decorations/%s.pal' % who)
        walk = sheet(frames['walking'][:1], P)
        fly_map_icon(walk, P, root + '/graphics/pokenav/region_map/%s_icon.png' % who)

if __name__ == '__main__':
    build(sys.argv[1])
