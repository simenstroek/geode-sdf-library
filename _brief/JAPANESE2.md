# Japanese set, second pass (Sonnet builders, two rounds, manager judges)

Repo E:\SdfLibrary (work from there; `export GEODE_EXE=E:/_Noiser/target/release/geode.exe`). Read, in this order: `_brief/CONSTRUCTION.md`, `_brief/GUIDE.md`, `_brief/JUDGING.md`, `_brief/TAGS.md` (layers and the `tags` block; it wins over briefs that say "Accent"), `tools/sdfkit.py` (all of it), and as the bar for style and economy one function of `tools/designs/fantasy_architecture.py` and one of `tools/designs/fantasy_props.py` (their results: `contact_sheets/fantasy.png`).

**What is wrong with the old assets:** hundreds of loose placed boxes (the old stone wall has 836). The new ones read like a modeller's CSG: a few masses, cuts, one repeat instead of N copies, one side and a mirror. **Budget: 30 to 90 primitives** (up to 130 for a whole building). The count includes groups; it comes from `python tools/construct_check.py spec.json`.

## Each asset
1. Read `<dir>/type.json`. For an OLD type look at `<dir>/thumb.png` to know what it was; design it afresh from the brief, do not copy its spec (do not open spec.json, it is huge).
2. Think about the real thing: how is it built, what carries what, what are its telling proportions? Write the construction plan into `about`.
3. Write a function in YOUR script `tools/designs/jp_<batch>.py` (name given to you). It writes the spec `{"about", "tags", "layers"}` as `candidates/cNN.json` with the next free number (old types already have c01...).
4. `python tools/lib.py build <dir> cNN` (always name the candidate: it renders only that one). Gates must pass: no floating parts, size in range.
5. LOOK at `img/cNN_color.png` (panels iso, front, side, back). Fix, rebuild. At most 4 looks per asset in a round. For a small detail: `$GEODE_EXE --preview <sdf> out.png --color --view iso --focus x,y,z --zoom 4 --size 700`.
6. Do NOT promote and do not commit. The manager judges, sends notes, and you do a second round of detailing.

## Helpers for this set (in sdfkit; a slope costs about 8 primitives)
- `slope(...)`: one curved tiled slope facing +z, mirrored to -z. `tiles=False, t=.3`: a thatch shell (cut its layers with `ring`-like or `rad` cutters around the same arc, or stack 2 to 3 shells of falling length).
- `gable_roof(n, W, D, H, c, c2, at=(0, eave_y, 0))`: tiled gable roof with ridge and end tiles. `pitch` sets the tile width (small roofs: .12 to .16; also shrink `roll`, `course`, `ridge`, `t`).
- `hip_roof(n, A, B, H, ...)`: four slopes with hip ridges, half sizes A >= B. `A == B` is a pyramid; `top=.4` cuts it off flat for a pagoda tier.
- `rope(n, half, sag, r, c, tassels=3)`: a twisted straw rope. `horn`, `ring`, `almond`, `ashlar`, `plinth`, `rad`, `lin`: see the file.
- Under every roof show structure: a rafter row (one repeated box, or `slope` direction rotated group), wall plates, bargeboards at gable ends. No open black gap between wall and roof.

## Look
- Palette: vermilion #b8432f, dark timber #5b3b28, aged timber #8a6242, pale timber #b58a5c, plaster #e6dfcd, tile #6d7787 / #59626f, stone #9a9c94 / #7d8079, dark stone #5f635f, thatch #b09a5e / #8d7a48, straw #d9bf7a, bamboo #a8a35a, bronze #6f7f5f, gold #c39a3c, iron #3b3f45, moss or turf #6f8a45, earth #6b5338. Slightly different tones on neighbouring parts help reading.
- Big, medium, small: one clear silhouette, then real joints and trim at edges, then a few small accents. Broad faces stay calm but never empty.
- Rocks: a few big blocks cut by large tilted planes (`intersect`/`sub` boxes), never blobs, never piles of tiny cubes. A fitted-stone wall: one battered mass with cut joints, not separate stones.
- Animals and figures: a few large smooth masses, blended only within the body (blend .03 to .1 of its size), then crisp cuts for eyes, mouth, folds, plates. Splines are fine for tails, necks, limbs and manes.
- Everything stands on the ground on something believable. Chunky, never spindly. No water: leave the basin empty and give it a socket (`_brief/TAGS.md`).

- `mode: "seam"` for flush joints (boards, ashlar, lids): see CONSTRUCTION.md. A few seams beat many thin `sub` boxes.

## Report
At most 8 lines: per asset the directory, candidate number, primitive count, and what you think is still weak.

Do not call `advisor` and start no agents of your own: the manager is your reviewer. Never run geode.exe without arguments (it opens the app). `rope()` is slow to render on big scenes: use it once, on small ropes build your own with fewer lobes.

Thatch: 3 or 4 thick overlapping courses with ragged undercut lower edges and a thick layered eave, never long straight lines (they read as planks).
Roofed things: posts high enough and eaves short enough that what is under the roof shows in the iso view.
Writing on signs, lanterns and stones: abstract brush strokes in vertical columns, never rune-like or cross-like marks.
Stone joints and board lines must show on all faces, the back too: seam cutters longer than the body, blend .02 to .04 on buildings.

**Redo of an old type:** a module (wall, roof, floor, bracket) keeps the size and mounting faces its type.json names, so it still tiles with its neighbours. The new design must be plainly better than the old thumb.
- `slope()` on a small roof can leave the far side of its arc floating above the roof: clip it in y. Never write `mirror=None` (it becomes `"mirror": null` and the build fails); leave the key out.
- Writing: `brush_char(n, i, s, at, ...)` in sdfkit (i 0 to 3) gives a real brush character; do not invent squiggles, they read as digits. No grass tufts on stone plinths.
- An `intersect` or `sub` box paints its own colour on the face it cuts: give the cutter the colour of what it cuts.
- A `sub` that comes first in a group cuts nothing and shows as a raised part: put the body before it.
