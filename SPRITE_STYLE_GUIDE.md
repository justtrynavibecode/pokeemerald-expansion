# Soul Gallery Sprite Style Guide

This guide comes from a study of the Platinum Lucas and Dawn sprite sheets that carti sent. It is the reference for drawing the Soul Gallery protagonists (and later NPCs) in the Gen 4 style.

Nothing in the game was changed by this study. No assets were replaced and no gameplay code was touched.

**How to read the tags**
- **[V] Verified.** Measured by a script in `tools/soul_gallery/sprites/reference/`, or read directly from the engine source.
- **[E] Estimate.** Judged by eye, or inferred. Treat it as a guess.
- **[?] Unknown.** The sheet doesn't tell us, so it is left open.

The sheets carry no timing data. Every frame duration below comes from the Emerald engine, not from Platinum.

---

## 1. Reference files

Everything lives in `tools/soul_gallery/sprites/reference/`.

| File | What it is |
|---|---|
| `sheets/platinum_lucas.png`, `sheets/platinum_dawn.png` | The source sheets carti sent (1124×534 each) |
| `extract.py` | Cuts each sheet into frames. Writes `frames/<who>/NNN.png` (RGBA, transparent background) and `frames.json` |
| `contact.py` | Writes 3× zoomed contact sheets with frame ids, to `zoom/` |
| `measure.py` → `measure.json` | Groups, bounding boxes, mirror and repeat checks, palettes |
| `analyze2.py` → `analyze2.json` | Intro run, silhouettes, throw, and outline colors |

To regenerate everything, run `python3 extract.py && python3 contact.py && python3 measure.py && python3 analyze2.py`.

**How the sheet is laid out [V]**
- Each frame sits in a light cell (136,184,176) on a teal background (0,128,128).
- Cells sit 2 px apart, so 32 px cells repeat every 34 px.
- The cell background colour is the transparency colour.
- Each sheet has 148 frames:
  - 134 overworld frames at 32×32
  - 6 battle frames at 80×80
  - 8 intro frames at 64×128
- A small poké-ball icon has no cell, so it was skipped.

---

## 2. Frame map (ids are from `frames/<who>/`)

The four direction rows on each block are down, up, left, right [V by eye]. This is the same for Lucas and Dawn.

| Animation | Down | Up | Left | Right | Notes |
|---|---|---|---|---|---|
| Walk | 0–3 | 27–30 | 53–56 | 76–79 | [V] |
| Run | 4–7 | 31–34 | 57–60 | 80–83 | [V] |
| Bike | 8–11 | 35–38 | 61–64 | 84–87 | [V] |
| Fishing | 12–15 | 39–42 | 65–68 | 88–91 | [V] Rod is cast, then held |
| Surf (sitting) | 16–18 | 43–45 | 69–71 | 92–94 | [E] 3 frames per direction |
| Alt outfit walk | 19–22 | 46–49 | 72–75 | 95–98 | [E] Probably the contest outfit |
| Item / back-front poses | 23–26, 50–52, 99–102, 118–123 | | | | [?] Exact use unknown |
| Bike extras | 103, 104, 111, 112, 130–133 | | | | [E] Wheelie or stopped bike frames |
| Head-turn / arms-up poses | 105–110, 124–129 | | | | [?] Possibly a look-around or spin. Not determinable |
| 113–117 | | | | | [?] The sheet marks 116–117 with "x5", which suggests a loop of 5 repeats. Purpose unknown |
| Front battle pic | 134 | | | | [V] |
| Back throw | 135–139 | | | | [V] 5 frames |
| Intro run | 140–143 | | | | [V] 4 frames |
| Intro silhouettes | 144–147 | | | | [V] 4 sizes |

---

## 3. Pixel art rules (the Gen 4 look)

### 3.1 Outline [V]
- The outline is pure black (0,0,0) on most of the silhouette. Black makes up:
  - 68–74% of edge pixels on walk frames
  - about 85% on Lucas's front pic
  - about 52% on back pics
- The rest of the edge uses a darker shade of the local colour. This is "selective outlining":
  - (184,56,72) for red hat and shirt edges
  - (120,64,64) for skin edges
  - (56,96,136) for Dawn's hair
  - (56,64,80) as a dark blue-grey
- Rule: use black for the outer silhouette. Where a bright area (hat top, hand, face) meets the edge, use that material's darkest shade.

### 3.2 Shading [V palettes, E technique]
- Each material gets 2–3 tones: light, base and dark. There is no dithering in the 32×32 sprites [E].
- The light source is the upper left [E]. Highlights sit on the top and left of the hat and hair. Shadows sit at the bottom and right, and under the hat brim.
- Shared base tones in both characters [V]:

| Use | Colours |
|---|---|
| Outline | (0,0,0) |
| Dark neutral | (56,64,80) |
| Skin | (248,208,184) light, (216,160,120) shade, (120,64,64) darkest/edge |
| White | (232,232,248) highlight, (200,200,216) shade, (168,160,200) deep shade |

- The whites are slightly blue-lavender and never pure white [V]. This is a key part of the DS look.

### 3.3 Proportions (overworld 32×32)
- Body height is about 23 px. Standing frames span y 7→29, so there are about 7 empty px above the head [V].
- Width is about 17 px, from x 7→23 [V].
- Feet sit on y 29 (stand) or y 30 (step) [V]. Never let feet go below y 30. The engine draws the shadow at the bottom.
- The head, including the hat or hair, is about 12–13 px tall, or roughly half the body height. That gives about 1.9 heads tall, which is the chibi look [E].
- The eyes are small, 1–2 px dark marks, with no white sclera at this size [E].
- The arms are 2–3 px wide, and the hands are 2×2 skin blocks [E].

### 3.4 Proportions (battle and intro)
- Front pic (134): Lucas fills about 36×66 px of the 80×80 cell [V]. He is about 3.5–4 heads tall [E], which is far less chibi than the overworld sprite.
- Back pics are drawn bigger and cropped at the bottom edge. Every throw frame touches y 79 [V], so the body is cut off at the waist.
- The intro run is about 59×116 px inside a 64×128 cell, and it uses the full detail palette [V].

### 3.5 Silhouette and readability [E]
- The hat or hair is the biggest shape and reads first. Lucas has a red beret, and Dawn has a white beanie with long dark hair.
- Each character has one strong accent colour (Lucas red, Dawn pink-red) on the hat or scarf, plus the outfit.
- Mirrored side views keep the hair or bag on the "back" side, so the character turns rather than flips.

---

## 4. Overworld animation analysis

### 4.1 Walk [V]
- 4 frames per direction, ordered stand → step A → stand → step B.
- Frame 0 and frame 2 are **pixel-identical** in every direction for both characters. So the walk really has only **3 unique frames per direction**.
- Right is a pixel-exact horizontal mirror of left. That means there are only 3 directions to draw: down, up and left.
- **Bounce:** step frames have their top 1 px higher (y 6 vs 7), and for down/up the bottom is 1 px lower (y 30 vs 29). The step frame stretches by 1 px. There is no separate whole-body bob [V].
- **Arm swing and foot placement [E]:** in step A the left foot goes forward and the right arm swings. Step B is the opposite. Side views show a 1 px stride change at the bottom (bbox bottom 29 → 28).

### 4.2 Run [V]
- 4 frames per direction, and frame 0 == frame 2 again, so there are 3 unique frames.
- Right mirrors left.
- The run stand frame is a crouched lean. Its bottom is y 27 on down (vs 29 when walking) and the body leans forward.
- The run steps are wider (bbox x 5–25) and reach y 30.
- **How run differs from walk:** run has a forward lean, wider strides, arms bent and pumping, and a lower centre of mass [V bboxes, E description].

### 4.3 Bike [V]
- 4 frames per direction, frame 0 == frame 2, right mirrors left.
- The bike fills y 6–30 and is wider on side views (x 4–27).

### 4.4 Fishing [V bboxes, E meaning]
- 4 frames per direction: raise rod, cast, then 2 holding frames. The rod reaches the top of the cell (y 0–2).
- The rod pokes past the body on side views (x 1–30), so it uses the whole 32 px width.

### 4.5 Surf [E]
- 3 frames per direction. The character is seated, and the mon is a separate sprite, as in Emerald.

### 4.6 Not determinable from the sheet [?]
- Frame durations and loop counts, except the "x5" note.
- What 105–133 are used for.

---

## 5. Battle sprites

### 5.1 Front pic (134) [V]
- A single frame, standing in a relaxed 3/4 pose.
- About 36×66 px used inside the 80×80 cell.
- Lucas uses 15 colours; Dawn uses 14.

### 5.2 Back pic throw (135–139) [V frames, E meaning]
| Frame | Bbox x range | What happens [E] |
|---|---|---|
| 135 | 16–63 | Idle. Back turned, holding the ball near the chest |
| 136 | 0–58 | Wind-up. The arm goes back past the left edge |
| 137 | 3–67 | Swing. The arm comes over the top |
| 138 | 9–77 | Release. The arm is fully extended to the right and the body twists |
| 139 | 11–79 | Follow-through. The body leans right |

- About 2,000–2,900 px change between each frame and the next [V]. Every frame is a full redraw, not a small tweak.
- All five frames are touching the bottom edge, y 79 [V].
- The back pic uses fewer colours than the front: 13 for Lucas, 14 for Dawn [V].

### 5.3 Intro run (140–143) [V]
- 4 **distinct** frames. Neither 0==2 nor 1==3, and they are not mirrors of each other.
- Frames 0 and 2 are "up" frames (top y 2). Frames 1 and 3 are "down" frames (top y 6–8). That's a 6 px bounce.
- They are drawn facing the camera with arms pumping. The palette has 14–15 colours.

### 5.4 Intro silhouettes (144–147) [V]
- These are a flat light-lavender fill with a lighter rim. Lucas uses 3 colours, Dawn 2.
- Heights for Lucas are 96, 66, 43 and 23 px. Each is about 0.69×, 0.65× and 0.53× the one before.
- 144 is in the running pose. 145–147 are a standing pose.
- They are centred on x ≈ 31. The feet are at y 102 for 145–146 and higher for the smallest one.
- So Platinum hand-draws each shrink step instead of scaling one image [V].

---

## 6. Emerald engine compatibility (read from source, nothing changed)

### 6.1 Overworld (`src/data/object_events/`)
- The player uses `gObjectEventGraphicsInfo_BrendanNormal`: 32×32 frames, `.size = 512` bytes (4bpp), and one 16-colour palette slot (`PALSLOT_PLAYER`) [V].
- `sPicTable_BrendanNormal` is a strip of **18 frames**: 9 walk frames followed by 9 run frames. The files are `walking.png` and `running.png` (288×32 each) [V].
- **Frame order** (9 per strip) [V]:

| Index | Frame |
|---|---|
| 0 | stand down |
| 1 | stand up |
| 2 | stand left |
| 3, 4 | down steps |
| 5, 6 | up steps |
| 7, 8 | left steps |

- East is drawn by flipping the west frames [V].
- Walk animation `sAnim_GoSouth` is 3,0,4,0 at 8 ticks each. Fast walk uses the same frames at 4 ticks. Run (`sAnim_RunSouth`) is 12,9,13,9 at 5/3/5/3 ticks [V].

**How Platinum's frames map onto Emerald's**
Platinum's walk is stand, A, stand, B with mirrored right frames, and Emerald's is 3,0,4,0 with flipped east frames. So the 3 unique frames per direction drop straight into Emerald's 9-frame layout. **This needs no engine change.**

| Strip | Size | Platinum frames | Fits? |
|---|---|---|---|
| Walk | 9 frames | 3 unique × 3 directions | Yes, exactly |
| Run | 9 frames | 3 unique × 3 directions | Yes, exactly |
| Mach bike | 9 frames (288×32) | 3 unique × 3 directions | Yes, exactly |
| Acro bike | 27 frames (864×32) | Plain bike frames plus the bike extras | Needs extra drawing [E] |
| Fishing | 12 frames (384×32) | 4 × 3 directions | Yes, exactly |
| Surfing | 6 frames (192×32) | 3 per direction | Must drop to 2 per direction [E] |
| Field move | 5 frames (160×32) | None in Platinum | Must be drawn new |
| Underwater, watering, decorating | Various | None in Platinum | Keep the current ones or draw new |

**Palette limits**
- 16 slots, and slot 0 is transparent, so there are **15 usable colours**.
- Lucas's overworld uses 15, which fits exactly. Dawn's uses 16, so **one colour must be merged** [V].

### 6.2 Customization limits (Soul Gallery specific) [V]
`src/player_customization.c` recolours fixed palette slots, so new sprites **must keep these slot assignments** or colour customization will break.

**Map sprites (boy)**
| Slots | Use |
|---|---|
| 1, 2, 4 | Skin |
| 3, 9, 10 | Hair |
| 5–7 | Jacket |
| 8 | Outline |
| 11 | Headband |
| 12 | White |
| 13 | Pink |
| 14–15 | Pants |

**Battle pics**
| Slots | Use |
|---|---|
| 1–4 | Skin |
| 5–7 | Outfit |
| 8 | Outline |
| 9–10 | Hair (girl uses 9–11) |

### 6.3 Trainer pics (battle)
- The front and back pics are both up to **64×64** per frame. Platinum's are 80×80, so they need cropping or scaling [V].
- The girl's back pic was already done this way: front cropped [14:78, 7:71] with no scaling, back scaled 80→64 with nearest-neighbour [V].
- The back pic has 5 frames, which matches Platinum's throw exactly. `MAX_TRAINER_PIC_FRAMES` is already 5 in `include/data.h`, set for the girl [V].
- **Front and back share one palette** (15 usable colours) [V]. Platinum's combined front+back colours are:
  - Lucas: **17**
  - Dawn: **20**

  So 2–5 colours must be merged. The other option is giving back pics their own palette, but that is an engine change. Merging is recommended.
- The throw timing for the girl is in `sAnimCmd_SoulGirl` (0:20, 1:8, 2:10, 3:12, 4:50). These are Soul Gallery numbers, not Platinum's [V].

### 6.4 Intro
- The current intro shrinks the player with an affine scale (`Task_NewGameBirchSpeech_ShrinkPlayer` / `SpriteCB_ShrinkPlayer` in `src/main_menu.c`). It keeps the feet on the platform [V].
- Hand-drawn silhouettes aren't needed for that. They would only be needed if carti wants the exact Platinum-style stepped shrink [E].
- A 64×128 intro-run sprite is taller than one OAM sprite can be (64×64 max). It would need two stacked 64×64 sprites, or a 64×64 redraw. Either one is new intro code, so **it needs carti's OK** [E].

### 6.5 Memory [V/E]
- One 32×32 4bpp frame is 512 bytes, so a 9-frame strip is 4.5 KB [V].
- One 64×64 frame is 2 KB, so a 5-frame back pic is 10 KB [V].
- All of this is small next to ROM space. Only VRAM matters at runtime, and the engine loads one frame at a time for players [E].

---

## 7. How to apply this to the Soul Gallery protagonists

1. **Keep 32×32 frames and the Gen 4 style.** This is carti's rule.
   - Body about 23 px tall, feet on y 29 (stand) and y 30 (step).
   - About 1.9 heads tall.
   - Black outer outline with selective dark outlines.
   - 2–3 tones per material, light from the upper left, and blue-tinted whites.
2. **Draw 3 unique frames per direction** (stand, step A, step B) for down, up and left. That's 9 per strip. Make the step frames 1 px taller.
3. **Make the run strip** with a lean-forward stand, wide strides and pumping arms. Same layout.
4. **Keep the customization palette slots** from 6.2. Draw with indexed colours that land in those slots.
5. **Battle pics**
   - Front: a single frame up to 64×64.
   - Back: 5 frames (idle, wind-up, swing, release, follow-through), cropped at the bottom.
   - Front and back together get 15 colours or fewer.
6. **Optional extras, only when carti asks:** bike, fishing, surf, field move, intro run, and stepped silhouettes.
7. **Checks before putting a sprite in the game** (scriptable from `measure.py`):
   - Frame sizes are right.
   - 15 colours or fewer.
   - Feet are on y 29/30.
   - Each step frame differs from the stand frame.
   - Nothing important is lost when east is made by flipping.
8. Don't copy Lucas or Dawn pixels. Use the measurements and rules here, and draw original characters.

---

## 8. What is still open

- The exact purpose of frames 23–26, 50–52, 99–133. The sheet has no labels.
- Platinum's real frame timings. They aren't on the sheet. Emerald's own timings are used instead.
- Whether carti wants the Platinum-style stepped silhouette intro, or to keep the current affine shrink.

---

## 9. NPC sheet study (Platinum NPCs, added with the NPC overhaul)

The full NPC details are in `NPC_SPRITE_GUIDE.md`. What the NPCs add to this guide:

**The same rules as the player hold for 96 more characters.**
- 32×32 frames.
- Feet on the ground row.
- A 1 px step bounce (87 of 96 characters).
- A black outer outline.
- 2–3 tones per material.
- About 15 colours each [V].

**Height**
- Adults are about 24 px tall, children about 23 px and toddlers 18 px [V].
- The head stays about half the height at every age.
- Age and job show through width, posture (elderly characters stoop) and headwear, not through head size [E].

**Frame layout**
- The NPCs use their own frame order: S, N, W, N1, N2, S1, S2, W1, W2. Named characters have 12 frames with separate east frames.
- So never assume a sheet's layout. Measure it (`npc_reference/frame_order.py`).

**Compression noise**
- Uploaded sheets can be compressed.
- Clean them with flood-fill background removal, outline-ringed hole checks, and re-quantising to the 5-bit grid.
- Never scale or smooth them.

**Custom characters**
- Build them from the closest library body and recolour by region.
- Professor Dank is the worked example: `make_dank()` in `platinum_npcs.py`.

## 10. Gen 4 trainer battle sprite study (added Dec 2026)

The full study of all 210 files in Bulbagarden's `Generation_IV_Trainer_sprites` category is in
**`TRAINER_SPRITE_GUIDE.md`**. The points that change how we draw:

- Gen 4 trainer pics are 80×80. The median figure is 72 px tall, its feet are on row 78, and it is centred (x ≈ 40). It uses 15 colours.
- Figure height grows with rank, from players at 66 px to champions and brains at 79–80.
- The outline is selective: about 60 % of the silhouette is near-black, and the rest is a dark shade of the local hue.
- Emerald's trainer pics are 64×64 with 15 colours, and our existing fronts have their feet on row 62 and a median figure of 59 px.
  New trainers are **drawn natively at 64×64** using the same ratios. Never shrink 80-px art.
- Opponent fronts are a single still frame in Emerald. Gen 4 Platinum/HGSS idle animations would need new code.
