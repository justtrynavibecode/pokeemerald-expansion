"""Cut the Platinum NPC sheet (spaceemotion rip) into per-character strips.

Sheet facts found by scanning (see SPRITE_STYLE_GUIDE.md / NPC_SPRITE_GUIDE.md):
  * 32x32 cells on a 32 px pitch, no gaps; columns start at x=16.
  * blocks: y=96,384,672,960 (17 columns x 9 frames),
            y=1248 (12 columns x 9 frames),
            y=1561 (columns 0-9: 9 frames, columns 10-15: 12 frames).
  * every column is one character, frames go top to bottom.
  * the upload was lossy-compressed (JPEG-like noise, ~190k colours), so
    backgrounds are removed by flood fill and colours are re-quantised.
Writes raw/<id>.png  (RGBA strip, 32 x 32*n, transparent bg)
       raw/index.json
"""
import json
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).parent
SHEET = HERE / "platinum_npcs_sheet.png"
OUT = HERE / "raw"

BLOCKS = [  # (y0, first_col, last_col, frames)
    (96, 0, 16, 9), (384, 0, 16, 9), (672, 0, 16, 9), (960, 0, 16, 9),
    (1248, 0, 11, 9),
    (1561, 0, 9, 9), (1561, 10, 15, 12),
]


def strip_bg(cell):
    """cell: HxWx3 int. Flood fill from the border; returns alpha mask (True = sprite)."""
    h, w, _ = cell.shape
    bgmask = np.zeros((h, w), bool)
    # reference background: median of the border ring
    # the outer 1 px of every cell can hold the sheet's light separator
    # lines, so the reference colour comes from the ring one pixel in
    ring = np.concatenate([cell[1, 1:-1], cell[-2, 1:-1], cell[1:-1, 1], cell[1:-1, -2]])
    ref = np.median(ring, axis=0)
    bgmask[0, :] = bgmask[-1, :] = bgmask[:, 0] = bgmask[:, -1] = True
    def isbg(p):
        return np.abs(p - ref).sum() < 60
    q = deque()
    for y in range(1, h - 1):
        for x in (1, w - 2):
            q.append((y, x))
    for x in range(1, w - 1):
        q.append((1, x)); q.append((h - 2, x))
    while q:
        y, x = q.popleft()
        if bgmask[y, x] or not isbg(cell[y, x]):
            continue
        bgmask[y, x] = True
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not bgmask[ny, nx]:
                q.append((ny, nx))
    # enclosed holes: pixels very close to the bg colour that are not dark
    # enclosed holes (e.g. between an arm and the body): a blob of bg-coloured
    # pixels counts as a hole only if it is ringed by dark outline pixels,
    # so grey or green clothing on a grey or green column is kept
    from scipy import ndimage
    close = (np.abs(cell - ref).sum(-1) < 30) & ~bgmask
    lab, n = ndimage.label(close)
    for i in range(1, n + 1):
        blob = lab == i
        ring = ndimage.binary_dilation(blob, np.ones((3, 3))) & ~blob & ~bgmask
        if ring.any() and (cell[ring].sum(-1) < 220).all() and cell[ring].sum(-1).mean() < 130:
            bgmask |= blob
    # compression ringing: light, bg-tinted pixels on the outer edge.
    # Gen 4 NPCs always have a dark outline, so a bright edge pixel that is
    # near the bg colour is a leftover, not art.
    lum = cell.sum(-1)
    for _ in range(2):
        sp = ~bgmask
        pad = np.pad(bgmask, 1, constant_values=True)
        edge = sp & (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:])
        peel = edge & (lum > 200) & (np.abs(cell - ref).sum(-1) < 120)
        if not peel.any():
            break
        bgmask |= peel
    return ~bgmask, ref


KEEP_SPECKS = {72, 73}  # the swimmers' water ripples are tiny on purpose


def drop_specks(strip):
    """Remove stray 1-2 px blobs (compression noise) that float away from the body."""
    from scipy import ndimage
    for f in range(strip.shape[0] // 32):
        a = strip[32 * f:32 * f + 32, :, 3] > 0
        lab, n = ndimage.label(a, structure=np.ones((3, 3)))
        if n < 2:
            continue
        sizes = ndimage.sum(a, lab, range(1, n + 1))
        for i, sz in enumerate(sizes, 1):
            if sz <= 2:
                strip[32 * f:32 * f + 32][lab == i] = 0


def main():
    a = np.array(Image.open(SHEET).convert("RGB")).astype(int)
    OUT.mkdir(exist_ok=True)
    index = []
    n = 0
    for bi, (y0, c0, c1, nf) in enumerate(BLOCKS):
        for c in range(c0, c1 + 1):
            x0 = 16 + 32 * c
            strip = np.zeros((32 * nf, 32, 4), np.uint8)
            refs = []
            for f in range(nf):
                cell = a[y0 + 32 * f: y0 + 32 * f + 32, x0: x0 + 32]
                m, ref = strip_bg(cell)
                refs.append([int(v) for v in ref])
                strip[32 * f: 32 * f + 32, :, :3] = cell
                strip[32 * f: 32 * f + 32, :, 3] = m * 255
            cid = f"npc{n:03d}"
            if n not in KEEP_SPECKS:
                drop_specks(strip)
            Image.fromarray(strip, "RGBA").save(OUT / f"{cid}.png")
            index.append({"id": cid, "block": bi, "col": c, "x": x0, "y": y0,
                          "frames": nf, "bg": refs[0]})
            n += 1
    json.dump(index, open(OUT / "index.json", "w"), indent=1)
    print(n, "characters")


if __name__ == "__main__":
    main()
