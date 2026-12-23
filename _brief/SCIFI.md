# scifi_kitbash: parts for vehicle and spaceship concepting (Sonnet builders, two rounds, manager judges)

A concept artist drags these parts together into ships, trucks, mechs and stations. A part is good when it fits the others, has a strong shape from every side, and looks machined: crisp, with believable joints.

Repo E:\SdfLibrary (work from there; `export GEODE_EXE=E:/_Noiser/target/release/geode.exe`). Read first: `_brief/CONSTRUCTION.md`, `_brief/GUIDE.md`, `examples/construction/recipes/panel_seams.md` with its `.json`, `tools/sdfkit.py`, `tools/scifi_kit.py` (all of it: use its palette and parts).

## Each part
1. Read `<dir>/type.json`, and look at its reference pictures: `_scratch/kitbash_refs/cells/<cell>.jpg` for every entry in `cells`. Take the function, the proportions and the main shapes from them; design the part yourself, do not trace it. The brief wins over the picture. Where the picture is cut off, end the part in a clean mounting face.
2. Write the plan into `about`: what it does, how it is built, where it mounts.
3. Write one function per part in YOUR script `tools/designs/sk_<batch>.py`. It writes `{"about", "layers"}` as `candidates/cNN.json`, next free number.
4. `python tools/lib.py build <dir> cNN` (always name the candidate). Gates: no floating parts, size in range.
5. LOOK at `img/cNN_color.png`. Fix, rebuild; at most 3 looks per part in a round. Close-up: `$GEODE_EXE --preview <sdf> out.png --color --view iso --focus x,y,z --zoom 4 --size 700`.
6. Do NOT promote or commit. The manager judges and sends notes for round 2.

## Kit rules
- **Grid 0.25 m, real units.** Wall panels are exactly 1.00 x 1.00 m and tile left-right and up-down; trims are exactly 1.00 m long (x) and tile end to end: their section is constant at both ends and nothing sticks out past x = +-0.5. Access panels, grilles and frames: 1.00 x 0.75 m unless the type says otherwise. Panels are 0.05 to 0.12 thick.
- **Origin = where it mounts.** Things on a wall or hull: back flat on z = 0, facing +z, centred on x = 0, y = 0. Things standing: base on y = 0, centred. Engines, tools and arms on a flange: flange on z = 0, the part reaching out along +z. Cockpits and noses: nose to +z, flat rear mating face on z = 0, that face an octagon 1.6 wide x 1.4 high with 0.35 clipped corners (scale it with the part when the type is smaller, and say so). Wings and tails: span along x, nose to +z, a flat underside or root face to sit on a hull.
- **Same standards everywhere** (in scifi_kit): bolts, pipe radii, pin and hub sizes, flanges, palette. Free pipe ends get a collar or flange, never a bare cut.
- **Palette:** HULL greys, FRAME for structure, DARK in seams and recesses, one small ACCENT per part. White and blue shells only for parts from sheet 10.
- **Layers by material:** Hull, Frame, Metal, Rubber, Glass, Light, Accent (only those you use).

## Look
- Big shapes first: one clear silhouette with chamfers and clipped corners (cuts by large planes, `clip_plate`, polygons), then panel lines and recesses, then bolts, latches, pipes. About 60/30/10. Calm areas are good; an even spread of tiny bits is not.
- Panel lines are `mode: "seam"`, depth .004 to .008 m on a 1 m part, scaled with size. Steps, corners and short breaks in the lines, not a plain grid.
- Every edge a hand could touch has a small bevel or round. Broad bevels (2 to 6 cm) on armour.
- Mechanical parts must look as if they work: pins go through both cheeks, cylinders have rod, gland and eye, cables start and end in a gland, wheels have an axle.
- Nothing paper-thin, nothing spindly, no empty backs on parts seen from all sides. The back of a panel is flat and plain.
- **Budget 15 to 60 primitives** for panels, trims and fittings, up to 110 for engines, cockpits, turrets, arms. One repeat instead of N copies, one side and a mirror. `python tools/construct_check.py spec.json` counts.

## What goes wrong
- `mode: "paint"` shows no colour: use a thin raised shape instead. Hazard stripes: a raised YELLOW band with one repeated tilted DARK box, clipped by a group `intersect`.
- A repeat runs along the axes of its own shape or group before turning. For a row that follows a slope, turn an outer group and put the repeat on a group inside it.
- Leave a key out rather than writing None. `sub` and `seam` act only on what comes before them in the same group and layer. A part coming from another layer needs to overlap its neighbour by a few mm, or it counts as floating.
- A cutter exactly flush with a face leaves a skin: go 1 cm past it. A seam cutter as wide as the body rounds its edges: make it clearly longer.
- Closed curved bars: a ring (cylinder minus cylinder) clipped, or a spline with constant radius; not chains of cylinders.

Do not call `advisor`, start no agents of your own, do not edit `sdfkit.py` or `scifi_kit.py`, never run geode.exe without arguments (it opens the app).

## Report
At most 8 lines: per part the directory, candidate number, primitive count, and what is still weak.
- An `intersect` or `sub` box paints its own colour on the face it cuts: give the cutter the colour of what it cuts.
- A `sub` that comes first in a group cuts nothing and shows as a raised part: put the body before it.
- The scifi_kit palette was made lighter on 23 dec (greys rendered too dark): always use its names, never copied hex values. The main body is HULL or HULL_L; FRAME and DARK are for what sits behind or between, at most a third of the visible surface.
- Pipe bends are real elbows (a quarter ring, or a spline with constant radius) with a collar at each end, never a ball.
- **Never build the same wedge or facetted body twice.** A panel gap is ONE long `seam` box whose face crosses the body along the line; a coloured zone on a flat facet is ONE thin plate lying in that facet, 3 mm proud. Batch 05 rebuilt the whole wing for every line and colour and came to 250 primitives for a part worth 80. Budgets are hard limits: 60 for panels, trims and fittings, 110 for big parts (cockpits 170).
- Tiling parts have the same colours at both ends too (a darker end section shows as a half-tone at the joint).
- Extra pictures you render yourself: put your batch number in the file name; other builders use the same scratch folder.
- A tilted (`rotate`) shape with its own radial `repeat` may not tilt with each copy: put the tilted shape inside a group and give the GROUP the radial repeat.
- A seam starts and ends at an edge, a groove or another seam, and sits in one group with only the plate it belongs to; at most two per panel. Wandering lines look like scratches.
- Accent colour only as a band, latch, handle or flush plate: an orange block sitting on the hull looks like a sticker.
- PIPE STANDARD (all pipe-like parts): pipe dia 0.16; flange dia 0.272 x 0.04, 8 holes on a 0.218 circle, outer face FLAT, bolts and nuts on the pipe side only, so any two pieces meet flush. Helper in tools/designs/sk_17.py.
- Lit surfaces: emitter #fffbe6, ring round it #fff0c0 (these two hex values are allowed); pale blue glow #bfe3f2 for plasma only.
