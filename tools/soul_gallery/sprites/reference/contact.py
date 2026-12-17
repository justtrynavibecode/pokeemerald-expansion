"""Zoomed, labelled copies of the reference sheets (nearest-neighbour)."""
import json, os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, 'frames.json')))
def region(who, x0, y0, x1, y1, scale, out):
    im = Image.open(os.path.join(HERE, 'sheets/platinum_%s.png' % who)).convert('RGB').crop((x0, y0, x1, y1))
    im = im.resize(((x1 - x0) * scale, (y1 - y0) * scale), Image.NEAREST)
    dr = ImageDraw.Draw(im)
    for r in d[who]:
        if x0 <= r['x'] < x1 and y0 <= r['y'] < y1:
            dr.text(((r['x'] - x0) * scale + 2, (r['y'] - y0) * scale + 1), str(r['id']), fill=(255, 255, 0))
    im.save(out)
if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'zoom'), exist_ok=True)
    for who in ('lucas', 'dawn'):
        region(who, 0, 0, 480, 240, 3, os.path.join(HERE, 'zoom/%s_overworld_left.png' % who))
        region(who, 480, 0, 1124, 240, 3, os.path.join(HERE, 'zoom/%s_overworld_right.png' % who))
        region(who, 0, 240, 412, 404, 3, os.path.join(HERE, 'zoom/%s_battle.png' % who))
        region(who, 0, 404, 600, 534, 3, os.path.join(HERE, 'zoom/%s_intro.png' % who))
