# scifi_kitbash: parts for vehicle and spaceship concepting (Sonnet builders, two rounds, manager judges)

A concept artist drags these parts together into ships, trucks, mechs and stations. A part is good when it fits the others, has a strong shape from every side, and looks machined: crisp, with believable joints.

Repo E:\SdfLibrary (work from there; `export GEODE_EXE=E:/_Noiser/target/release/geode.exe`). Read first: `_brief/CONSTRUCTION.md`, `_brief/GUIDE.md`, `examples/construction/recipes/panel_seams.md` with its `.json`, `tools/sdfkit.py`, `tools/scifi_kit.py` (all of it: use its palette and parts).

## Each part
1. Read `<dir>/type.json`, and look at its reference pictures: `_scratch/kitbash_refs/cells/<cell>.jpg` for every entry in `cells`. Take the function, the proportions and the main shapes from them; design the part yourself, do not trace it. The brief wins over the picture. Where the picture is cut off, end the part in a clean mounting face.
2. Write the plan into `about`: what it does, how it is built, where it mounts.
3. Write one function per part in YOUR script `tools/designs/sk_<batch>.py`. It writes `{"about", "tags", "layers"}` as `candidates/cNN.json`, next free number.
4. `python tools/lib.py build <dir> cNN` (always name the candidate). Gates: no floating parts, size in range.
5. LOOK at `img/cNN_color.png`. Fix, rebuild; at most 3 looks per part in a round. Close-up: `$GEODE_EXE --preview <sdf> out.png --color --view iso --focus x,y,z --zoom 4 --size 700`.
6. Do NOT promote or commit. The manager judges and sends notes for round 2.

## Kit rules
- **Grid 0.25 m, real units.** Wall panels are exactly 1.00 x 1.00 m and tile left-right and up-down; trims are exactly 1.00 m long (x) and tile end to end: their section is constant at both ends and nothing sticks out past x = +-0.5. Access panels, grilles and frames: 1.00 x 0.75 m unless the type says otherwise. Panels are 0.05 to 0.12 thick.
- **Origin = where it mounts.** Things on a wall or hull: back flat on z = 0, facing +z, centred on x = 0, y = 0. Things standing: base on y = 0, centred. Engines, tools and arms on a flange: flange on z = 0, the part reaching out along +z. Cockpits and noses: nose to +z, flat rear mating face on z = 0, that face an octagon 1.6 wide x 1.4 high with 0.35 clipped corners (scale it with the part when the type is smaller, and say so). Wings and tails: span along x, nose to +z, a flat underside or root face to sit on a hull.
- **Same standards everywhere** (in scifi_kit): bolts, pipe radii, pin and hub sizes, flanges, palette. Free pipe ends get a collar or flange, never a bare cut.
- **Palette:** HULL greys, FRAME for structure, DARK in seams and recesses, ACCENT only on a real handle, lever or knob (see FORM RULES 6). White and blue shells only for parts from sheet 10.
- **Layers by material** (`_brief/TAGS.md`, which wins): Hull, Frame, Metal, Rubber, Glass, Light, Plastic, Cloth (only those you use), one material each. No Accent layer: the ACCENT colour goes on a shape in the layer of its real material. Leaves, lids and wheels get their own: `Hull_leaf`, `Metal_leaf`. Every candidate has a `tags` block.

## Look
- Big shapes first: one clear silhouette with chamfers and clipped corners (cuts by large planes, `clip_plate`, polygons), then panel lines and recesses, then bolts, latches, pipes. About 60/30/10. Calm areas are good; an even spread of tiny bits is not.
- Panel lines are `mode: "seam"`, depth .004 to .008 m on a 1 m part, scaled with size. Steps, corners and short breaks in the lines, not a plain grid.
- Edges and joins: see FORM RULES at the end.
- Mechanical parts must look as if they work: pins go through both cheeks, cylinders have rod, gland and eye, cables start and end in a gland, wheels have an axle.
- Nothing paper-thin, nothing spindly, no empty backs on parts seen from all sides. The back of a panel is flat and plain.
- **Budget 15 to 60 primitives** for panels, trims and fittings, up to 110 for engines, cockpits, turrets, arms. One repeat instead of N copies, one side and a mirror. `python tools/construct_check.py spec.json` counts.

## What goes wrong
- `mode: "paint"` shows no colour: use a thin raised shape instead.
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
- **Never build the same wedge or facetted body twice.** A panel gap is ONE long `seam` box whose face crosses the body along the line; never a plate that only carries a colour. Batch 05 rebuilt the whole wing for every line and colour and came to 250 primitives for a part worth 80. Budgets are hard limits: 60 for panels, trims and fittings, 110 for big parts (cockpits 170).
- Tiling parts have the same colours at both ends too (a darker end section shows as a half-tone at the joint).
- Extra pictures you render yourself: put your batch number in the file name; other builders use the same scratch folder.
- A tilted (`rotate`) shape with its own radial `repeat` may not tilt with each copy: put the tilted shape inside a group and give the GROUP the radial repeat.
- A seam starts and ends at an edge, a groove or another seam, and sits in one group with only the plate it belongs to; at most two per panel. Wandering lines look like scratches.
- PIPE STANDARD (all pipe-like parts): pipe dia 0.16; flange dia 0.272 x 0.04, 8 holes on a 0.218 circle, outer face FLAT, bolts and nuts on the pipe side only, so any two pieces meet flush. Helper in tools/designs/sk_17.py.
- Lit surfaces: emitter #fffbe6, ring round it #fff0c0 (these two hex values are allowed); pale blue glow #bfe3f2 for plasma only.
- TOOL STANDARD (everything in parts/tools, and the driven side of `joint_rotary` and `actuator_*`): mounting disc dia 0.36 x 0.04, its outer face FLAT on z = 0, 8 countersunk or through holes (dia 0.03) on a 0.29 circle, first hole at the top, bolts only on the tool side. The tool reaches out along +z. So any tool fits any arm.
- Give round 1 the full detail right away: spend about 70 to 90 % of the budget on real parts (pockets, latches, hinges, glands, one readable feature on the front), and check that nothing pokes through a sloped or cut wall.
- Edges lie flush and gaps are even; a part that sits on a slope is turned with that slope.

## FORM RULES (from the user, 23 dec; they override anything above that disagrees)
The user's verdict on the first 124 parts: "the biggest weakness in all of these is the lack of blending and rounding. The pipes should look like they are welded or machined from a single piece of material where that makes sense." Of 5000 shapes only 24 had a blend.
1. **First decide what is ONE PIECE of material** (cast, machined, welded, moulded, pressed) and what is bolted on. Everything in one piece goes in ONE group and its joins have a `blend`. Only separate things (bolt, latch, hinge, hatch leaf, glass, rod, cable) meet hard, and they get `round`.
2. **Blending is not a universal rule: every blend and every crisp edge is a decision.** The user on a part with fillets everywhere: "a little too soft/melted. We still want deliberate edges in some places." Ask at each join how it is made:
   - cast or welded inner corner (arm into body, rib into plate, lug into jaw): `blend` 10 to 20 % of the smaller member's thickness or radius (pipe of radius 0.08: 0.008 to 0.018);
   - machined face, shoulder, step, collar, boss, pocket floor, seat, flange rim: CRISP, blend 0 to 0.006 and a small `round`;
   - pressed or moulded shell (hull, cowl): rule 3.
   Test: the outline must still show its steps and shoulders, and every part has clearly crisp edges right beside its soft joins. If two neighbouring shapes can no longer be told apart, the blend is too big.
3. **Hulls, cowls, cockpits, housings, pods, wing tips: big soft forms.** Facets are fine, but they turn into each other: `blend` about 4 to 6 % of the body's height on the facet cuts (see 14); the facets must still be readable as facets. Wing to root, intake to hull and pod to pylon get a fairing (wide add blend, 5 to 15 % of the thinner part). Openings have rounded corners and a rolled lip.
4. **Three sizes of edge in every part:** large (the body's form), medium (fillets and pockets), small (`round` on fittings). All edges the same is as dull as all edges sharp. Mating faces, blade edges and trailing edges stay crisp, and a mating face stays FLAT: keep blends clear of z = 0 and of flange faces.
5. **Panel lines are drawn with several shapes.** One `seam` GROUP whose children combine (add, sub, their own `blend` for rounded corners) outlines a designed panel: steps, notches, a corner that turns with a radius, a line that runs parallel to an edge and then turns off. Lines may run off the edge of the part. No lone rectangles, no crossing lines, no stray diagonals (rule 17 wins). (`blend` on the seam group itself is the groove's depth; `blend` on its children rounds the line.)
6. **No decals and no texturing.** No hazard stripes, painted bands, marks, labels, colour patches, thin plates that only carry a colour, or accent strips. Colour only tells materials apart (hull, frame, steel, rubber, glass, lamp). ACCENT only on a real object that is a handle, lever, knob or cap. If a shape would vanish when everything is one grey, delete it.
7. Blends cost no primitives: when a part gets soft forms, drop the small stuck-on pieces that were there to hide hard joins.
8. **The level to match: `_brief/scifi_form_level.png`** (left: too soft; middle and right: right), made by tools/designs/sk_level.py (pipe_cross c91) and scifi_kitbash/parts/wings/wing_canard/candidates/c90.json (ship; its one mistake: two wing lines cross).
9. Numbers that worked. The user's own edits: pipe swells into a cross 0.018; hull facet cuts 0.03 to 0.055 on a body 0.6 high; upper wing face 0.14; seam boxes with `round` 0.3 to 0.7. Hub into the pipe cross only 0.004: its machined edge stays. Ship level piece: hull facets 0.08 to 0.10, wing group into hull 0.07, scoop into hull 0.05.
10. How blends behave: they only work between shapes in the SAME layer and group, so a flange that is forged onto a pipe goes into the pipe's group, not into a "Frame" layer. The two shapes must OVERLAP by 1 to 2 cm (touching faces give no fillet). A group's own `blend` joins the whole group to what comes before it (wing into hull). Order: add everything, then cuts, then seams, then the bolts in a later group without blend. `round` is a share (0 to 1) of the shape's smallest half size, `blend` is in metres.
11. A wide `sub` blend eats thin edges: on wings keep it to 0.02 on the lower and rear faces, and check that plates and bolts in other layers have not come loose from the softer body.
12. Soft does not mean empty. After the one-piece body is right, put real fittings on it (bolted covers in pockets, pins, bushings, glands, clipped lines, latches): body calm and soft, fittings small, crisp and few.
13. A panel line outlines a REAL thing (a removable cover, a hatch, a skin panel, a joint between two castings). It steps round what is in its way and ends at an edge or closes on itself. A line that winds over a face like a cable is wrong.
14. **Hull planes must survive.** On a facetted body the blend on the facet cuts is 4 to 6 % of the body's height; the wide blends (8 to 15 %) belong only at wing, fin, pylon and scoop roots. If the body looks like a bar of soap, halve them.
15. **An intake is a scoop, not a box:** it rises out of the hull from flush at the back, has a rounded mouth with a thin lip, a dark duct that goes in, and a splitter gap to the hull.
16. **Panel lines on hulls of 2 to 3 m:** groove depth .020 to .026, colour a clearly darker tone of the hull, two or three LARGE stepped outlines per hull (side access panel, stepped nose ring, roof or spine cover) instead of many small ones; accepted example: `_brief/scifi_panel_lines.png`.
17. **Panel lines follow the shape they sit on (the user's own examples: `_brief/scifi_panel_examples.png`, spec `_brief/scifi_panel_examples.json`; ours: `_brief/scifi_panel_follow.png`). This wins over 5, 9, 13 and 16 where they differ.** A box, or two boxes joined, laid over a body is the mistake: its lines ignore the body's edges.
   - Every stretch of line is either PARALLEL to an edge of the face it lies on (even margin, about 8 to 15 % of the face's width) or meets that edge at 90 degrees; 45 degrees is also fine. It may turn smoothly from one to the other. No other angles.
   - **How: cut with a copy of what shaped the body.** Tapered body: the cutter has the same taper (`cone`). Body cut by a sphere, ellipsoid or cylinder: the cutter is that same sphere or cylinder, same place and rotation, moved or made 10 to 20 % smaller. Rounded box: a smaller rounded box. Swept wing: a cutter with the wing's own sweep and taper, so lines run along the leading edge, trailing edge and ribs.
   - Flat facets: `from panel_lines import follow` (tools/panel_lines.py). It takes the face's corner points and a margin per edge and makes the inset outline; `open` edges let lines run off, `cut` gives 45 degree corners, `tabs` a small notch. Two faces that meet: give both the same margins and mark the shared edge `open`, and the line runs round the corner in one piece. Use: tools/designs/sk_p01.py, `nose_section_drone`.
   - Line groups: `seam` group, `chamfer: true`, `blend` .015 to .025 on a 1 to 3 m body. Corner radius of the outline .03 to .13 (blend on the children), up to .185 for a long sweep.
   - Interest comes from a line running off the edge, a 45 degree corner, one long curve, or ONE small tab (about .12 long, .03 deep, 45 degree ends) set into a long straight run. One to three lines per side; leave calm surface.
   - A line goes round a window, vent or bolt with an even gap, or ends square against it. It never clips its corner.
   - **Do not lock every line inside one face.** Closed outlines nested in every facet look as mechanical as the boxes did. On each body of some size, one or two lines cross a border of the face at 90 degrees, run over the edge and carry on across the next face, until they meet a lid, a window, another line or the end of the body. How: add to the seam group a box that sticks out through that border (`over_shoulder` in sk_p01.py), blend .04 to .06 so the panel outline turns into the crossing line with a round corner. Mix per body: about one line that follows its face, one that crosses, some calm surface. Small parts under 0.5 m may do with one line.
   - Such a crossing box goes from side to side in one piece (x -1 to 1), never mirrored with its end at x = 0: that leaves a stray line along the middle.
   - **The same rules hold for raised (emboss) and sunk (deboss) panels**, plates, pads, covers and recesses: outline parallel to the edges of the shape or at 90 or 45 degrees to them, and now and then one that runs over an edge onto the next face. No plain box stuck on or cut into a shaped body. Picture `_brief/scifi_panel_relief.png` (left raised, right sunk), code `tools/designs/sk_p01_relief.py`:
     - on one flat face: `follow(...)` with a small `t` as an added plate, or as a `sub`;
     - over an edge or on a curved body, raised: a group of (copy of the body grown by h) INTERSECT (panel cutter); sunk: a `sub` group of (panel cutter) MINUS (copy of the body shrunk by h). The panel then has the same height everywhere and bends with the body.
     - h about .010 to .020 on a 1 to 3 m body, edge blend .004 to .008. These copies cost primitives: one or two per part, for the main panel. Vary: lines, one raised or one sunk panel, not all three everywhere.
     - Real boxes (a latch, a control box, a hinge) stay boxes, but sit square to an edge of the shape.
   - Look at the side and top views, not only the iso, and ask for every line: which edge is it parallel to?
