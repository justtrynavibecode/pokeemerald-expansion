"""Build NPC_SPRITE_CATALOG.png: every library NPC (down, up, left, walk
frames) with its name and id underneath, and a mark on the ones in the ROM."""
import json
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
LIB = os.path.join(REPO, 'graphics/object_events/pics/people/platinum')
rep = json.load(open(os.path.join(HERE, 'replacements.json')))
used = {}
for r in rep['replacements']:
    used.setdefault(r['name'], []).append(r['graphics_info'])
COLS, CW, CH, S = 6, 4 * 34 + 8, 32 + 30, 2
chars = sorted(rep['characters'].items(), key=lambda kv: (not kv[0].isdigit(), int(kv[0]) if kv[0].isdigit() else 0, kv[0]))
rows = (len(chars) + COLS - 1) // COLS
img = Image.new('RGB', (COLS * CW * S, (rows * CH + 24) * S), (236, 236, 240))
d = ImageDraw.Draw(img)
d.text((8, 6), 'Soul Gallery NPC library - Platinum NPC sheet ripped by spaceemotion. '
       '* = used in the game. Frames: down, up, left, walk.', fill=(0, 0, 0))
for i, (cid, c) in enumerate(chars):
    x0, y0 = (i % COLS) * CW, (i // COLS) * CH + 24
    strip = Image.open(os.path.join(LIB, c['category'], c['name'] + '.png')).convert('RGBA')
    for k, f in enumerate((0, 1, 2, 3)):
        fr = strip.crop((32 * f, 0, 32 * f + 32, 32)).resize((32 * S, 32 * S), Image.NEAREST)
        img.paste(fr, ((x0 + 4 + 34 * k) * S, y0 * S), fr)
    mark = '*' if c['name'] in used else ' '
    d.text(((x0 + 4) * S, (y0 + 33) * S), f"{mark}{c['source']} {c['name']}", fill=(0, 0, 0))
    d.text(((x0 + 4) * S, (y0 + 33) * S + 12), c['category'], fill=(90, 90, 110))
img.save(os.path.join(REPO, 'NPC_SPRITE_CATALOG.png'))
print('catalog', img.size)
