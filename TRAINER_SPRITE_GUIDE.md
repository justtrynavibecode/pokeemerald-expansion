# Soul Gallery – Trainer Sprite Guide (Gen 4 study)

Study phase only. No sprite was created or replaced and no gameplay code was touched.
This guide is the rulebook for drawing **original** Soul Gallery trainer battle sprites
that read like Diamond / Pearl / Platinum / HeartGold / SoulSilver art. Nothing here
is meant to be traced or copied from the reference set.

Two kinds of statements are kept apart throughout:

- **[Measured]** comes from Python over the pixels (`tools/soul_gallery/sprites/trainer_reference/`).
- **[Observed]** is my reading of the art by eye at 3× to 6× zoom. It is judgement, not data.

---

## 1. What was studied

Source: Bulbagarden Archives, `Category:Generation_IV_Trainer_sprites`.

| | |
|---|---|
| Files in the category | **210** (the category page says "210 total") |
| Subcategories | **none** (checked through the MediaWiki API) |
| Files captured pixel-exact | **210 / 210** |
| Files not reachable | **0** |

Breakdown by the tags my script gives (by file name and character):

| Group | Count |
|---|---|
| DP fronts / DP backs | 95 / 8 |
| Pt fronts / Pt backs | 25 / 3 |
| HGSS fronts / HGSS backs | 64 / 5 |
| Regular trainer classes | 101 |
| Gym Leaders (Sinnoh + Johto + Kanto, DP and Pt versions) | 32 |
| Elite Four | 12 |
| Champions | 3 |
| Battle Frontier brains | 6 |
| Villains (Galactic + Rocket) | 15 |
| Playable characters | 8 |
| Rivals | 4 |
| Special NPCs (Rowan, Oak, Looker, Buck, Cheryl, Marley, Mira, Riley, Red, Eusine…) | 13 |
| Beta / unused | 6 |

### How the pixels were obtained (and its limits)

- Direct downloads (`curl`) are blocked by a Cloudflare bot check. I did **not** try to get around it.
- I used the cloud browser instead. The wiki's own *Special:ExpandTemplates* page rendered the sprites
  at native size in a magenta table. I then took element screenshots at 2.1× to 4×, with nearest-neighbour scaling.
- `decode_capture.py` maps every source pixel back to 1:1. It also checks that each magnified block is one flat colour.
  **All 9 captures passed with 0 non-uniform blocks**, so the decoded sprites are pixel-exact.
- Canvas sizes and animation flags come from the wiki API (`imageinfo`), not from the screenshots.
- **Limitation:** 49 files are animated APNGs. These are the Platinum leaders, E4 and Frontier brains,
  and the HGSS leaders, E4 and Champions. Each was captured as **one frame**, whichever frame was showing.
  Their colour counts and poses describe that frame only. Some frames are mid-move (Pt Volkner sitting, HGSS Bruno meditating).
  HGSS Koga's animation has blank frames, so I captured a second time to get a visible frame.
- The ripped images are **not committed**. Only the scripts, the measurement JSON and this guide go into the repo.

---

## 2. Canvas and placement  [Measured]

| Metric (80×80 fronts) | min | median | max |
|---|---|---|---|
| Canvas | 80×80 for 200 of 210 files | | |
| Figure height (px) | 41 | **72** | 80 |
| Figure width (px) | 25 | 44 | 80 |
| Top margin (px) | 0 | 7 | 38 |
| Lowest opaque row (feet) | 62 | **78** | 79 |
| Horizontal centre of mass (x) | 31.9 | **39.6** | 46.8 |
| Canvas occupancy (opaque ÷ area) | 12 % | **20 %** | 55 % |

- **Feet sit on row 78** in 125 of 186 fronts, and on row 79 in 40 more. The ground line is fixed: every trainer stands on the same floor.
- **The centre of mass is about x = 40**, the exact centre of the canvas. Trainers are centred, not pushed to one side.
- **Size shows status.** Median figure height:

  | Group | Median height |
  |---|---|
  | Playable characters | 66 |
  | Regular classes | 71 |
  | Gym Leaders | 74.5 |
  | Elite Four | 76.5 |
  | Villain bosses / admins | 78 |
  | Champions | 79 |
  | Frontier brains | 80 |

  The more important the character, the more of the canvas they fill. Champions touch the top edge (top margin 0–1).
- **Back sprites are crops, not full bodies.** All 16 back sprites put their lowest pixel on row 79, so they run off the bottom edge.
  Their top margin is mostly 9. They are wider (median 53 px) and fill more of the canvas (30 %) than fronts.
- **Odd canvases.** Rowan (64×123) and Oak (69×130) are tall cut-in art, not battle sprites. Looker and Charon are on 128×128.
  HGSS Whitney, HGSS Misty and Pt Aaron are 80×88, and Pt Dahlia and Pt Cheryl are 80×81: in these, animation frames poke past the frame.
  HGSS Koga is 86×80.

**Emerald comparison [Measured, our repo].** The 180 Emerald front pics are 64×64, with a median figure of **59 px**,
feet on **row 62** and a top margin of 4. Gen 4 is 72/80 = 0.90 of the canvas, and Emerald is 59/64 = 0.92.
**So the same "fill" ratio carries over: on a 64×64 canvas, aim for a 57–61 px figure with feet on row 62.**

---

## 3. Palette  [Measured]

- The median sprite uses **15 opaque colours**: one palette of 16 with index 0 transparent.
  Range is 10–23, ignoring three edited rips (below).
- **Regular classes never go above 21**, and nearly all sit at 13–15.
- A few have 16–23 colours: Pt Darach & Caitlin (23, two characters merged), DP Swimmer M (21), HGSS Proton (19),
  Bugsy (18), Biker (17), Ariana (17). These are composites, wiki edits, or two palettes in one picture.
  **Treat 15 as the hard rule.**
- `GoldHGSS beta back` (374 colours), `Spr HGSS Silver Beta` (253) and `Spr HGSS Oak` (60) are filtered or edited images.
  They were **excluded** from the style conclusions.
- Most rips are **not** snapped to one exact 5-bit-to-8-bit expansion: only 44 of 210 fit `v<<3` or `v<<3|v>>2` exactly.
  This is because emulators convert colours in different ways. **When importing to the GBA, always snap to multiples of 8.**
- Hue families (30° bins of saturated colours): usually **3–5** per sprite (skin + hair + 1–3 clothing hues),
  with **2–4 value steps** in each family.
- The single most-used colour covers a median of about 20 % of the opaque pixels. That is normally the main clothing colour.

---

## 4. Outline and line work

**[Measured]**

- I counted an edge pixel as "dark" if it is an opaque pixel touching transparency and within 40 luma of the sprite's darkest colour.
  The **median is 60 %** of silhouette pixels (range 18–89 %).
- So the silhouette is **mostly, but not entirely, dark-outlined**. About 40 % of the outer edge uses a dark *version of the local colour* instead of black.
- Dark pixels *inside* the figure are rare: a median of **~10 %** of interior pixels. Inner lines are sparse.
- Champions are the exception at 29–41 %. Cynthia and Lance wear mostly black clothing.

**[Observed]**

- **Selective outlining.** The outer contour is near-black where the figure meets the background at the bottom or in shadow.
  Where light hits it, the contour switches to a dark shade of the hue it surrounds. Examples:
  - blond hair has a dark-gold rim,
  - pale skin on a lit arm has a brown rim,
  - white clothing has a grey-blue rim.
- Inner lines (folds, sleeve seams, collar) are drawn in the **darkest shade of that material**, never black.
  They are 1 px wide and broken, not continuous.
- **No doubled lines.** No 2 px outlines and no anti-aliasing against the background. Anti-aliasing happens only *inside* the figure,
  between two colour areas, and only with a single in-between shade.
- **Clusters, not noise.** Shading lives in solid clumps of 3+ pixels. Single stray pixels are almost always deliberate highlights
  on eyes, metal or a hair shine.

---

## 5. Shading and light  [Observed]

- Light comes from the **upper left / front**. The figure's left side (viewer's left) and its top surfaces are lighter.
  Shadow gathers under the chin, under the arms, inside the legs and along the right-hand edge.
- Ramps are short: **base, shadow, deep shadow, plus one highlight**, which matches the 2–4 steps measured per family.
  Skin often gets only base + shadow + an outline shade.
- Hue-shifting is mild. Shadows drift a little cooler or more saturated (skin shadow goes rosy-brown, not grey).
  Highlights on hair go toward white-yellow.
- DP is the flattest: big flat areas with one shadow. HGSS is the most painterly, with more mid-tones in fabric folds and
  hair strands. Platinum is between the two.
- Dark clothing (Cynthia, Galactic grunts, Rocket) is shaded *upward* with dark greys and one cool highlight. It is never pure black.

---

## 6. Anatomy and proportions  [Observed, checked against the measurements]

- **Head height: about 13–16 px** on a 70–75 px adult, so adults are about **5 heads tall**.
  Kids and the playable characters are 4–4.5 heads (Lucas: 66 px tall with a ~15 px head, top margin 13).
- Heads are a little large for realism but not chibi. The trainer art is clearly older and taller than the overworld sprites.
- **Eyes** are 2–3 px tall and 2 px wide:
  - a dark iris with one light pixel,
  - often one eye partly hidden by hair, because of the 3/4 view,
  - eyebrows only when the expression needs them.
  Mouths are 1–3 px, usually a single dark or pink dash. Smiles open into a 2-px shape with a light tooth row.
- **Hair** is the biggest personality tool. It is drawn as 3–6 large locks with a highlight band, and it breaks the silhouette
  (spikes, ponytails, scarves).
- **Hands** are 3–5 px blobs. A fist or a held Poké Ball is the default. Pointing fingers get 1 px.
- **Feet** are 4–7 px wedges with a dark sole line on row 78.
- **Folds** are 1-px dark-shade strokes at the elbows, knees, waist and under the collar, 2–4 per limb at most.

---

## 7. Pose, perspective and personality  [Observed]

- **3/4 view.** Almost every front sprite faces the **viewer's left**, toward where the player's Pokémon stands.
  Shoulders are turned, and the far arm and leg are partly hidden.
- **Contrapposto.** The weight is on one leg and the hips are tilted. Very few sprites stand symmetrically.
  The few who do (Lady, Gentleman, Jasmine, Maid) use it to read as reserved or polite.
- The pose tells you the job in one glance:
  - Hiker: hunched with a backpack.
  - Cyclist: on the bike.
  - Skier: mid-turn.
  - Fisherman: rod raised.
  - Ace Trainers: Poké Ball held forward.
  - Black Belt: fighting stance.
  - Psychic: hands raised with glowing balls.
- **Leaders and the E4 get "action" poses**: pointing (Gardenia), throwing (Roark), arms wide (Crasher Wake), a spin (Fantina).
  They also often hold an **iconic prop**: a shovel, a cane, a net or a cape. Classes are calmer.
- **Villains** stand tall and closed: arms crossed or a hand on the hip, a cold stare, symmetric and dark.
  Grunts copy one stance across the whole group.
- **Silhouette test.** Each sprite is readable as a solid shadow: hair shape, a prop, a spread pose.
  This is why occupancy varies so much (12–55 %): bulky or prop-heavy classes fill the frame, and slim ones leave air.
- **Back sprites** are over-the-shoulder, waist-up and bigger in frame. The ball hand is visible at the right edge,
  and the hat or hair is the main shape.

---

## 8. DP vs Platinum vs HGSS  [Measured + Observed]

| | DP | Pt | HGSS |
|---|---|---|---|
| Median fig. height (fronts) | 71 | 74 | 73 |
| Median top margin | 8 | 5 | 5 |
| Median colours | 15 | 14 | 15 |
| Outline share (median) | 0.60 | 0.70 | 0.50 |
| Animated in the wiki rip | none | leaders, E4, brains | leaders, E4, champions |

- **DP** has crisper, flatter shapes and heavier black outlines.
- **Pt** has the same art redrawn with more action and stronger outlines, plus animation.
- **HGSS** is softer: more hue-coloured outlines (lowest dark share), richer fabric shading and more varied poses.
  It is also the most "painted" look.

---

## 9. Emerald engine requirements  [Read from our source, nothing changed]

- `include/data.h` sets the trainer pic frame to `TRAINER_PIC_WIDTH 64`, `TRAINER_PIC_HEIGHT 64` and
  `TRAINER_PIC_SIZE` = 64×64 at 4 bpp (2048 bytes).
- **One 16-colour palette** for each pic. Index 0 is transparent, so there are **15 usable colours**.
  This matches the Gen 4 median of 15, so the colour budget carries over directly.
- `MAX_TRAINER_PIC_FRAMES 5` (already raised for the girl's back pic).
  - **Opponent front pics are shown as a single still frame** in battle. Platinum- and HGSS-style idle animation would need new code.
  - Back pics are the throw sequence.
- All 180 existing Emerald front pics are 64×64 indexed PNGs (checked).
- **80→64 does not scale.** A 0.8× nearest-neighbour shrink drops or doubles every fourth row and column and breaks outlines.
  New Soul Gallery trainers must be **drawn natively at 64×64**, keeping the Gen 4 ratios (section 2).

---

## 10. Rules for original Soul Gallery trainers (checklist)

1. Canvas is 64×64, indexed, with index 0 transparent and ≤ 15 visible colours. Snap colours to multiples of 8.
2. Feet sit on **row 62**. The figure is centred with its centre of mass at x ≈ 32.
3. Figure height depends on rank:

   | Rank | Height (px) |
   |---|---|
   | Kids / players | 50–54 |
   | Regular classes | 56–58 |
   | Gym Leaders | 58–60 |
   | E4 / bosses | 60–62 |
   | Champion | 62–64 (may touch the top) |

4. About 5 heads tall for adults (head ≈ 11–13 px at 64-scale) and 4–4.5 for kids.
5. Use a 3/4 view facing left, contrapposto, and one clear "job" pose or a signature prop.
6. Selective outline: near-black on shadowed and bottom edges, a dark hue on lit edges, no 2-px lines, no outer anti-aliasing.
7. Ramps of base + 1–2 shadows + 1 highlight per material. Light from the upper left. Keep clusters solid.
8. Spend colours on skin (3), hair (3), main outfit (3–4), accent (2) and outline/dark (1–2).
9. Run the silhouette test: fill the sprite black and check it still says who it is.
10. The back pic is a waist-up crop, larger in frame and running off the bottom edge, and shares the front pic's palette.
11. Mistakes to avoid:
    - pillow shading,
    - pure black for dark clothes,
    - symmetrical "T-pose" stances,
    - noisy single-pixel dithering,
    - heads bigger than 1/4 of the height,
    - outlines inside every fold,
    - scaling 80-px art down,
    - tracing any reference sprite.

### Applying it to the cast (when carti gives the go-ahead)

- **Heeraboo (Eterna leader):** a leader-tier height of 58–60 px. Use the orange hair as the silhouette hook,
  with the flannel shirt drawn as 2-shade plaid clusters, not a per-pixel grid. A confident pointing or "plant hand" pose
  with a Grass prop. The current battle pic preview (Brendan-pose based) should be redone with these rules before it goes in.
- **Professor Dank:** a special-NPC tier, calm stance, with the headband and shades as the silhouette hook.
- **Team Giggleswick:**
  - Grunts share one stance and palette layout, as villain grunts do.
  - Admins are taller (≥ 60 px), with a closed posture and a darker ramp.
- **Gym Leaders with Mell's sprites:** check them against items 1–3 and 6 so they sit on the same floor and scale.

---

## 11. Files

- `tools/soul_gallery/sprites/trainer_reference/decode_capture.py`: turns a magnified screenshot back into 1:1 sprites and proves it is pixel-exact.
- `tools/soul_gallery/sprites/trainer_reference/measure_trainers.py`: all the [Measured] numbers above.
- `tools/soul_gallery/sprites/trainer_reference/trainer_measurements.json`: one row per file (210 rows). It holds the canvas, bbox,
  feet, centre, occupancy, colours, outline share, hue families and the animated flag.
- `tools/soul_gallery/sprites/trainer_reference/titles.json` and `meta.json`: the full category list, and the canvas size and APNG duration per file.
- The ripped sprites and contact sheets are **not in git**. Contact sheets for review are in the project folder
  (`soul-gallery/trainer-study/`).
