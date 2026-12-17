# Soul Gallery NPC Sprite Guide

This guide covers the human NPC overworlds: where they came from, the rules they follow, how they plug into the Emerald engine, and how to add more. The general Gen 4 style rules are in `SPRITE_STYLE_GUIDE.md`.

**How to read the tags**
- **[V] Verified.** Measured by a script, read from the engine source, or seen in the emulator.
- **[E] Estimate.** Judged by eye.

---

## 1. Source and pipeline

**Source**
- The source is `tools/soul_gallery/sprites/npc_reference/platinum_npcs_sheet.png`: "PKMN Platinum spritesheet – NPC's", ripped by **spaceemotion**.
- The credit is in `tools/soul_gallery/CREDITS.md`. The sheet's title, logo and credit banner are not used in any game graphic.

**Run these steps in order**

| Step | Script | What it does |
|---|---|---|
| 1 | `npc_reference/extract_npcs.py` | Cuts the sheet into 96 strips in `raw/npcNNN.png`. Removes the backgrounds and stray specks. |
| 2 | `npc_reference/frame_order.py` | Optional. Checks which way each frame faces. |
| 3 | `platinum_npcs.py` | Cleans the colours, reorders frames, writes the library and the engine data, and builds Professor Dank. |
| 4 | `npc_reference/catalog.py` | Writes `NPC_SPRITE_CATALOG.png`. |
| 5 | `npc_reference/write_list.py` | Writes `NPC_REPLACEMENT_LIST.md`. |

**Before you rerun step 3**
Step 3 edits `src/data/object_events/object_event_graphics_info.h` in place. Run `git checkout` on that file first, or the edits will stack up.

### Why the sheet needed cleaning [V]
The upload had been lossy-compressed. Its 575×1955 pixels hold about 187,000 different colours, and each sprite carries ±3–8 noise per channel. The fixes were:
- **Backgrounds:** flood fill from the cell edge, with a tolerance.
- **Holes:** a background-coloured blob inside the sprite is only removed if it's ringed by black outline. That keeps grey or green clothes on grey or green columns.
- **Halo pixels:** light, background-tinted pixels on the outer edge are peeled off.
- **Specks:** 1–2 px specks floating off the body are dropped. The swimmers are skipped, because their water ripples are that small on purpose.
- **Colours:** each character's colours are re-quantised with weighted k-means into 15 colours or fewer, snapped to the GBA's 5-bit colour grid.

Throughout, nothing is scaled, redrawn, smoothed or moved, apart from one shared vertical shift per character to put the feet on the ground line.

---

## 2. Sheet layout (found from the pixels, not assumed)

- **Cells** [V]: 32×32 on a 32 px pitch with no gaps. Columns start at x = 16. One column is one character.
- **Blocks** [V]:

| Block start (y) | Columns | Frames per column |
|---|---|---|
| 96, 384, 672, 960 | 17 | 9 |
| 1248 | 12 | 9 |
| 1561 | 10 + 6 | 9 for the first 10, 12 for the last 6 |

- **9-frame order** [V, checked by eye]: S, N, W, N-step 1, N-step 2, S-step 1, S-step 2, W-step 1, W-step 2.
- **12-frame order** [V]: S, N, W, E, N1, N2, S1, S2, W1, W2, E1, E2.
  - These are the named characters. Their east frames are separate drawings, not pure mirrors: about 300 px differ from a flipped west frame [V].
- **Engine order** (Emerald): S, N, W, S1, S2, N1, N2, W1, W2. East is west flipped by the engine.
- **Total:** 96 characters (ids npc000–npc095).
  - 80 are generic townsfolk and trainer classes (npc000–079).
  - 16 are Platinum's named characters (npc080–095). Those include Team Galactic, gym leaders and league members, and are kept only in the library as `special/`.

---

## 3. Art rules seen across all NPCs

Compared with the Lucas/Dawn study:

| Rule | Detail |
|---|---|
| Same frame and ground line [V] | 32×32 frames. Feet on row 30 after alignment. 87 of 96 characters lift their top 1 px on the step frame. That's the same 1 px bounce as the player. |
| Height by age [V] | Head-to-toe heights in the down frame (median and range): adults 24 px (23–27), children 23 px (18–25), elderly 23 px (20–24). The toddler and the swimmer heads are the shortest, at 18 px. Width is about 17 px for almost everyone. |
| Same head-heavy build [E] | The head, including hat or hair, is about half the height. Age shows mostly through **width and posture**, not head size. Elderly characters stoop, with the head lower and forward. Children have shorter legs and the same big head. Heavy characters are 2–3 px wider. |
| Outline [E] | A black outer outline, as on the player. Hair and hats often use their darkest shade as the outline instead of black. |
| Palette [V] | Almost every character uses 15 colours, the most one palette slot allows. The lowest is 8. |
| Shading [E] | 2–3 tones per material, light from the top left. Whites lean blue-lavender, like the player's. |
| Faces [E] | Two dark eye pixels, sometimes with a 1 px highlight. Mouths are rarely drawn. Glasses are a light lens bar with dark rims. |
| Jobs shown by headwear and colour [E] | Nurse cap, policeman's cap, hard hat, safari hat, sailor cap, straw hat, beret, cowboy hat. The silhouette at the top of the sprite is what makes each job readable at 32 px. |
| Walk cycle [V] | Arms swing opposite to the legs on step frames. Side steps change the stride by about 1 px at the bottom. Hair and skirts don't have extra frames. |

---

## 4. Engine integration

**Frame size and graphics info** [V]
- Every replaced NPC now uses `.width = 32, .height = 32, .size = 512`, with `gObjectEventBaseOam_32x32` and `sOamTables_32x32`.
- That's the same setup as the player, so no new engine code was needed.
- The game used to have 16×32 NPCs. Going to 32×32 keeps the Platinum art at full size instead of squeezing it.

**Palettes** [V]
- Each character gets its own 16-colour palette: slot 0 is the transparent key colour plus 15 colours.
- Each palette has its own tag, `OBJ_EVENT_PAL_TAG_PLAT_<NAME>`, numbered from 0x1180 in `include/constants/event_objects_gen4.h`.
- The engine loads a palette when the first NPC using it appears.
- Two graphics infos that share a character also share its palette. For example, Scientist1 and Scientist both use the same scientist, so they load one palette between them.
- This is the same mechanism the old 53 Gen 4 NPCs used.

**Generated files**
- `src/data/object_events/object_event_graphics_gen4.h` (pics and pic tables)
- `src/data/object_events/object_event_palettes_gen4.h`
- `include/constants/event_objects_gen4.h`

The file names stayed the same so nothing else had to change. Only the 74 characters actually in use are compiled into the ROM. The other library PNGs are never referenced, so they don't take ROM space.

**Animation**
- `sAnimTable_Standard` works without changes.
- The nurse gets a 10th frame with a 2 px bow for `sAnimTable_Nurse`. It's a separate `nurse_bow.png` strip.

**Memory** [V]
- A 9-frame strip is 4.5 KB of ROM.
- In VRAM the engine keeps one 512-byte frame per visible NPC.
- The build fits: ROM at 91.17%, EWRAM and IWRAM unchanged.

---

## 5. Library layout

```
graphics/object_events/pics/people/platinum/
    civilians/ children/ elderly/ trainers/ workers/ scientists/
    nurses/ shopkeepers/ gym_staff/ special/ custom/
graphics/object_events/palettes/platinum/<name>.pal
```

- Every PNG is an indexed 32×288 strip in engine frame order.
- Palette index 0 is the key colour (115,197,164).
- Names describe the look, for example `granny_red` or `hardhat_worker`. Job guesses are only guesses.
- `NPC_SPRITE_CATALOG.png` shows them all. A `*` marks the ones used in the game.
- There is no `giggleswick/` folder yet. Team Giggleswick has no overworld sprites in the game so far, and its designs are carti's to give.

---

## 6. Adding another NPC

**To use a library character for an existing graphics id**
1. Add `('GraphicsInfoName', <npc id>)` to `REPLACE` in `platinum_npcs.py`.
2. Run `git checkout src/data/object_events/object_event_graphics_info.h`.
3. Rerun `platinum_npcs.py`.

**To use a library character for a new NPC type**
1. Add a new `OBJ_EVENT_GFX_` constant and graphics info, copying an existing 32×32 one.
2. Then follow the three steps above.

**To make a custom character** (a gym leader, a Team Giggleswick member, and so on)
1. Start from the library character with the closest body type.
2. Write a builder like `make_dank()`. It recolours parts by **row offset from the top of each frame**, so walk-frame bounce is handled for you, and it puts new colours in free palette slots.
3. Keep 15 colours or fewer.
4. Keep the feet on row 30.
5. Keep the black outline.
6. Don't redraw the walk cycle.

---

## 7. What was tested (emulator, mGBA core, new game with a test warp)

| Map | Seen in game [V] |
|---|---|
| Sandgem Lab | Professor Dank (headband and shades), the scientist facing away, and the navy-haired woman. Correct colours, feet on the floor, walking frames moving. |
| Sandgem Pokémon Center | Nurse behind the counter, old gentleman, and the green-haired boy. The heal dialogue opened. |
| Jubilife City | Four NPCs on screen at once (red-cap trainer, navy-haired woman walking, bald old man, schoolboy), with no palette mix-ups. |
| Hearthome City | Antler-haired beauty and granny. |
| Hearthome Gym | Brown-hat man and the purple-bun hex maniac. |

**Not tested**
- The nurse's bow frame during an actual heal. The dialogue was opened but not finished.
- Trainer battles started from an NPC.
- Every single map.
- The Hoenn and Kanto maps, which are not part of Soul Gallery's region.
- Scripted cutscene movement.
