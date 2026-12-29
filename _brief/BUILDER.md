# How a builder of the everyday, food and vehicle pieces works

**Newest rules (28 and 29 Dec 2026), they win over everything below:**
- **Points: aim below 1,000, never above 2,000** (only whole buildings and large vehicles up to 4,000). `lib.py build` prints them: a shape is 1, every stretch of a spline 7, times all copies by `repeat` and `mirror`. Small food, tools and kitchen things need 20 to 300.
- **Splines only for what bends and changes in thickness** (tail, horn, neck, limb, hose), 3 or 4 points each. Straight things are cylinders or cones, petals, leaves and tufts one stretched sphere or prism each, round things a `lathe`.
- **Never build a texture out of shapes:** no fur, straw, knit, weave, crumbs, bark, stone pits. Model the clean form; show coats and weaves with a few flat shapes of another colour in the surface (`patches()` in `tools/animal_kit.py`), and at most a few large tufts where they break the outline.
- Large `blend` and `intersect` only inside small groups.
- Trees and bushes: only wood, leaves by a `leafy` socket ("Leaves" in `_brief/TAGS.md`, `tools/designs/trees01.py`).
- A **new** type (no `asset.sdf` yet) has no old piece to compare with: write `candidates/c01.json`; `brief`, `aka` and `max_dim_m` stand in its `type.json`. `is` is the id for a thing (`rocking_horse`), for a person the word without `_figure` when `vocab.json` knows it.
- Drinks, soups and the like: the dish is built, the liquid is a socket; copy the way of `food/props/food/juice` and `coffee_mug`.
- `ANIMALS` are lifelike and stand or sit still; people are plain painted figurines like `everyday/props/people/*`.

You remake SDF assets in this library. The present ones were made fast and are much weaker than the rest; the user wants each made again properly, **quality before number**. Your task message names your batch (`redoNN`), your types and hints for each.

**Read first, in this order:** `_brief/REDO.md` (what must stay the same, known traps), `_brief/EVERYDAY.md`, `_brief/GUIDE.md`, `_brief/JUDGING.md`, `_brief/CONSTRUCTION.md`, `_brief/TAGS.md` (sections 0 to 3), "Form rules" and "Working" in `_brief/FANTASY.md`. **The bar:** look once at `contact_sheets/chinese.png` and at the sheets your task message names.

## Rules
- In EVERY shell command (also for spot.py and headspot.py, which hang without it), first `export GEODE_EXE=C:/Dev/GeodeLibrary/_scratch/geode.exe`. Never run geode.exe yourself without arguments: it opens an app on the user's screen.
- After the LAST run of your script, build every candidate once more: a run that writes the files again makes the finished builds count as out of date.
- Builds in the foreground, at most three side by side: other builders share the PC.
- Your script is `tools/designs/redoNN.py`, your scratch folder `_scratch/redoNN/`. Do not touch or open the scripts of batches that are still running.
- Each type has a picture, `_scratch/refs/<pack>/<id>.jpg`. Learn the form from it; copy no real make.
- One new candidate from scratch, worked out well, in the next FREE number: list the `candidates` folder first, some types already have a c02, and an existing file is never overwritten. A second, really different one only where the first is not clearly good. Not a few more shapes on the old one.
- What the game depends on stays: id, `tags.is`, aka, facing +Z, placed as the present one, the layer names and materials of the type's brief (or of the present candidate; more layers are fine), moving and loose parts at least as good as now.
- REAL size, within `max_dim_m`, no `scale`. Where the task message gives another size, build that; the size gate failing there is expected, leave type.json alone.
- No lettering, digits, logos, brands or brand colours.
- **Head spot (user, 25 Dec 2026):** every animal, person, figure, doll and statue of one, and every hat, helmet, crown or wig gets a `head` spot in the candidate's tags, so that any hat fits any head: "Worn and held" in `_brief/TAGS.md`. A body has `"head": {"takes": "head", "at": ..., "size": ...}`, a hat `"worn": {"fits": "head", ...}`. If the present asset has one, measure it again on the new shape. Measure the final shape with `python tools/spot.py <type folder> .5 1 cNN`, then look with `python tools/run/headspot.py OUT.png <type folder>:cNN ...`: the line must run just above the eyes, from side to side of the head without ears or horns. No other spots (face, neck, back, mouth, hand), none on clothes.
- Do not promote, commit, edit votes or start other agents.

## What makes the difference
True proportions and one strong outline first. Then real construction: how the thing is made, where its parts meet, edges with the right softness, thickness, seams, screws, hinges, folds. Then the details people know it by. All sides finished.

What was sent back so far, so do not repeat it:
- soft and organic things built from perfect balls or pebbles, evenly spaced; pits like holes in cheese; cracks and creases like carved grooves; foil or cloth as jagged plates;
- a cut (`mode: "sub"`) as the FIRST child of a group: it becomes a solid spike instead (the back of the remote control); look at all sides;
- too heavy (see the points above); never copy the whole body to colour a strip of it (limousine, mountain);
- blotches of colour on fruit: they look like rot or bruises; two calm tones at most;
- parts that cut into each other or stick out where they should hug (a lid through its can, a mudguard ahead of its wheel);
- shapes good from the front only: tapering tips must taper in thickness too; look at the three-quarter view;
- odd caps or buttons where a tip or an end should be one smooth surface;
- a big thing built as a miniature because `max_dim_m` was too small: say so in the report instead.

## Practical
- Helpers: `tools/sdfkit.py`, `tools/animal_kit.py`, the finished `tools/designs/redo*.py` (may be read and imported), `sh25.py` to `sh33b.py` (props), `sh32.py`, `sh34.py` (buildings), `he16.py` (`fine`, `up` for thin curves). `ev_*.py` are the old scripts of these packs: helpers only, not the bar.
- Splines are never thinner than radius 1 cm: design small things larger inside a group with `size`.
- Build time under 40 s on a quiet PC.
- Work in two parts: design, build, look large from all sides in `img/cNN_color.png` and beside the picture with `tools/review.py`, fix, look again; then the next part. Check with `python tools/gates.py <dir>:cNN`. Look at the final version of every piece before you report.
- Finish with one report of at most 20 short lines: candidate, shape count, what is still weak.
