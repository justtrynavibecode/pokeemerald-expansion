# Give each body part of the battle pictures its own palette group, so the
# colour picker (skin 1-4, outfit 5-7, hair 9-11) recolours the right pixels.
import numpy as np

def interior(a, y, x):
    H, W = a.shape
    return all(0 <= y+dy < H and 0 <= x+dx < W and a[y+dy, x+dx] for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)))

def fix_male(a):
    b = a.copy()
    for y in range(64):
        for x in range(64):
            v = a[y, x]
            if not v: continue
            hair_zone = y <= 27 and not (27 <= x <= 38 and 12 <= y <= 27)   # above the jacket, outside the band/face
            if y <= 11 or (hair_zone and (x < 27 or x > 38)):
                if v == 8 and interior(a, y, x): b[y, x] = 10     # black hair, not outline
                elif v == 10: b[y, x] = 9                          # hair shine
            elif 24 <= x <= 40 and 38 <= y <= 51:                  # trousers
                if v in (1, 2): b[y, x] = 14
                elif v in (3, 4, 9): b[y, x] = 15
                elif v == 10: b[y, x] = 15
            elif 25 <= y <= 38 and 22 <= x <= 39 and v in (9, 10):
                b[y, x] = 7                                        # jacket shading
            elif v in (9, 10) and y > 27:
                b[y, x] = 7                                        # gloves / shoes
    return b

def fix_female(a):
    b = a.copy()
    for y in range(64):
        for x in range(64):
            v = a[y, x]
            if not v: continue
            face = 18 <= y <= 24 and 30 <= x <= 38
            if y <= 25 and not face:
                if v in (3, 4): b[y, x] = 9                        # hair fitted to skin shades
                elif v == 5 and x < 30: b[y, x] = 11
                elif v == 8 and interior(a, y, x): b[y, x] = 11
            elif 28 <= y <= 34 and 13 <= x <= 22:                  # gloved hand
                if v == 9: b[y, x] = 6
                elif v in (10, 11): b[y, x] = 7
            elif y >= 59:                                          # sneakers
                if v in (10, 11): b[y, x] = 7
                elif v == 9: b[y, x] = 15
                elif v == 3: b[y, x] = 15
                elif v == 2: b[y, x] = 14
            elif y > 25 and v == 10 and not (25 <= y <= 27):
                b[y, x] = 7
    return b
