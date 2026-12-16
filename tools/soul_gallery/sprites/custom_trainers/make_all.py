# Soul Gallery custom playable trainers: rebuild every sprite and palette.
#
#   python3 tools/soul_gallery/sprites/custom_trainers/make_all.py . BOY.png GIRL.png
#
# Needs the two free sprite packs unzipped (see tools/soul_gallery/CREDITS.md):
#   OCTAGRAM_DIR = "Project Octagram" folder (Hero_01*.png)
#   GEN4_OW_DIR  = Gen 4 OW Collection folder (trchar001.png, boy_surf.png, ...)
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build, backpics, front_pics
root, boy_img, girl_img = sys.argv[1:4]
front_pics.build(root, boy_img, girl_img)
backpics.build(root)
build.build(root)
print('done')
