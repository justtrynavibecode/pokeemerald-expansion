# Girl player battle pictures from carti's sheet (src/girl_battle_sheet.png):
#  top-left cell = front pic, bottom row = 5 back frames (hold ball, wind-up,
#  arm up, point/throw, follow-through). The sheet is drawn at 4x on 80x80 cells.
#  Front: cropped to 64x64 (no scaling). Back: 80x80 scaled to 64x64.
# Palette slots follow player_customization.c: 1-4 skin, 5-7 outfit, 8 outline, 9-11 hair.
# usage: python3 girl_battle.py ROOT
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from common import save_indexed, write_jasc

BG = np.array([136, 184, 176])
PAL = [(115, 197, 164), (248, 212, 192), (216, 160, 136), (200, 128, 112), (150, 100, 88),
       (98, 82, 82), (71, 50, 55), (40, 28, 30), (0, 0, 0), (160, 104, 80), (120, 88, 80), (92, 56, 40),
       (248, 248, 248), (200, 200, 216), (96, 96, 112), (192, 64, 64)]
CELLS = [(0, 0)] + [(x, 328) for x in (0, 328, 656, 984, 1312)]


def to_index(img):
    P = np.array(PAL[1:])
    out = np.zeros(img.shape[:2], np.uint8)
    for y in range(img.shape[0]):
        for x in range(img.shape[1]):
            c = img[y, x]
            if (c == BG).all():
                continue
            out[y, x] = 1 + np.argmin(((P - c) ** 2 * np.array([3, 4, 2])).sum(1))
    return out


def build(root):
    sheet = np.array(Image.open(os.path.join(os.path.dirname(__file__), 'src/girl_battle_sheet.png')).convert('RGB'))
    cells = [sheet[y:y + 320, x:x + 320][1::4, 1::4] for (x, y) in CELLS]
    front = to_index(cells[0][14:78, 7:71].astype(int))
    backs = [to_index(np.array(Image.fromarray(c).resize((64, 64), Image.NEAREST)).astype(int)) for c in cells[1:]]
    save_indexed(front, PAL, root + '/graphics/trainers/front_pics/may.png')
    save_indexed(np.concatenate(backs, 0), PAL, root + '/graphics/trainers/back_pics/may.png')
    write_jasc(PAL, root + '/graphics/trainers/palettes/may.pal')


if __name__ == '__main__':
    build(sys.argv[1])
