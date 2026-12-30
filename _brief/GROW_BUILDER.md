# Building things of the grow list: all you need to read

You build small, clean 3D models (signed distance shapes) for a game where a player types a word and the thing appears. Your message names a script `tools/designs/gr_XX.py`, the sheet and rows. Work in `E:/SdfLibrary-grow`, start every command with `cd /e/SdfLibrary-grow &&`.

**Read:** this file, `tools/grow_kit.py` (docstring and the function heads), `tools/designs/gr_example.py`. Nothing else is needed. For animals also the docstrings of `tools/designs/beasts.py` and `tools/animal_kit.py` and `cow` in `tools/designs/ev_01.py`.

## The loop
1. `python tools/grow.py ids SHEET ROW ROW` prints your ids. The pictures: join them with `python -c` and PIL into one image, or look at the run's `look.png`, which shows each picture beside your render. The picture is the model to follow: its outline, proportions, colours, parts.
2. Write your script: one `@piece("id")` function per thing, `run(__file__)` at the end. Write all pieces first, then run once: it writes, builds, checks and draws `_scratch/gr_XX/look.png` (picture, iso, front, back; more files per 6 things).
3. **Look at every look file.** Compare each with its picture as a stranger would: known at a glance? same outline? all sides finished? Fix, run only those ids again. At most three rounds; most of the gain is in the first two.
4. Report in at most 12 lines: ids that are done, ids that are weak and why, `missing word: x (material, under y)`. No praise, no list of what each looks like.

## Size and frame
- Metres, y up, stands on y = 0, centred on x = z = 0, **front to +z**. **True life size**: a coin is 25 mm, a barn 14 m. Write the size in the first comment.
- **Nothing thinner than 1% of the longest side** (better 2%): thinner walls, wires and blades break up or vanish in the render. Make them a little too thick.
- `size` is the full extent; `cyl(n, at, r, h, c)`, `ball(n, at, diameter or [x,y,z], c)`; `cyl`, `lathe` and prisms run along y, `axis="x"` or `"z"` turns them. Angles in degrees. `rotate=[a,0,0]` tips the +z end down.
- Lathe heights must rise strictly. `mirror="x"|"z"|"xz"`: put the shape on the positive side only.
- `cone` tapers a box or prism, not a cylinder: a tapering round thing is a two-point `lathe`. A lathe with many points comes out rounded.
- Helpers of other batches may be imported (`from gr_03a import window`): houses `gr_03a`, castles and towers `gr_03b`, blades `gr_04b`, books `gr_05b`, clothes `gr_10a`.
- A shape's `rotate` turns its `repeat` too: put `repeat` and `mirror` on an unturned `grp` around it.

## Form: what is judged
**The judge is strict (user, 30 Dec 2026).** Compare with real photos in your head, not only with the picture, from the **front, the side and three quarters**; the side view is where pieces fail. "Known at a glance" is not enough: proportions, planes and construction must be right.
**Bodies, faces, animals, skulls, statues, dolls, fruit with character:** the base form itself has the right outline and planes from front and side, from measured landmarks written in a comment. Features are carved into it (`sub` with blend) or grow out of it (large blends). Never an egg or a ball with parts laid on top, no floating strips, tubes and blobs. A human head: `head()` in `tools/human_kit.py`; adapt it, do not make your own.
1. **The outline and true proportions first.** Then how it is made: seams, rims, hinges, thickness, feet. Then the two or three details people know it by. Detail sits at edges and joints, broad faces stay calm.
2. **Cut, do not only add:** hollow things are hollow (`shell`, or `mode="sub"`), panels are recessed, joints are one `mode="seam"` shape (`blend` is the depth). A `sub`, `seam` or `intersect` works on all shapes before it in the same list: put the part and its cutter in one `grp`. Never let one be the first child of a group.
3. **Crisp where parts are joined, soft where the thing is one piece.** `blend` 0 between separate parts. Clay, bodies, cushions, bread, cast iron: a real `blend` and `round`. A cushion, a loaf or a body made of plain boxes and balls is a failed piece.
4. Bent and tapering things (horns, stems, handles that swell, tails, limbs): `spl(n, [[x,y,z,radius], ...], c, blend=...)` with 3 or 4 points; it is never thinner than 1 cm, so build small things 10 times larger inside `fine(n, shapes, 10)`. Even tubes: `bent`. Straight: `rod`.
5. **Colours:** two to five calm ones, taken from the picture, light enough to read. A colour change needs a real edge, groove or own shape; two shapes never share a face (let trim stand 0.5% proud). `"mode": "paint"` does nothing.
6. **No texture out of shapes:** no fur, weave, crumbs, bark, straw, stone pits. Show a basket or knit by a few bold bands or ribs, a coat by a few patches of colour lying in the surface.
7. No lettering, digits, logos, brands. No liquids, flames, smoke or glow: build it empty and unlit and give a socket.
8. Weight on the game: a shape counts 1, a stretch of a spline 7, times every `repeat` and `mirror` copy. Most things need 10 to 200, never above 1,500.
9. All parts touch; the build says so when something floats. Moving parts overlap their neighbour by a few mm.

## What it is made of (tags)
- One `layer(name, material, shapes, hollow=, finish=)` per material, named after it: `Wood`, `Steel`, `Cloth_shade`. Use the most exact material you are sure of. The common ones: stone granite marble brick concrete plaster soil sand clay gravel ice snow terracotta porcelain ceramic enamel clear_glass mirror_glass stained_glass iron steel stainless_steel cast_iron aluminium copper brass bronze gold silver lead tin lumber oak pine plywood log bark bamboo cork wicker leaf grass straw flower moss herb cloth cotton linen wool silk canvas velvet felt rope paper cardboard leather fur feather skin bone horn shell hair flesh beef pork poultry fish bread dough cheese fruit vegetable butter chocolate sugar rice spice wax foam plastic rubber lamp embers gemstone crystal obsidian (for eyes).
- **What opens, turns or comes off has layers of its own**, `Wood_lid`, `Steel_wheel_1`, and a part: `{"parts": {"lid": part(["Wood_lid"], "hinge", [x,y,z], [1,0,0])}}`. Wheels, propellers and fans `spin` (pivot at the hub, axis along the axle), doors and lids `hinge`, drawers `slide`, lids that lift off and corks `loose`. Not handles, buttons or clock hands.
- `hollow=True` on a layer that is modelled solid but is empty or thin in real life (car body, cupboard, barrel, ball, clothes, buildings), or it weighs tons.
- `mount`: `ground` (default), `surface` (stands on a table), `wall` (back flat on z = 0), `ceiling`, `opening` (doors, windows, with `"cut": {"shape": "rect", "at": [0,0,0], "size": [w,h]}`, no wall around it), `water`, `held`.
- `sockets`: `{"flame": {"for": "fire", "at": [x,y,z], "size": width}}` on a wick; for drinks, soups and full bowls `"for"`: `water milk juice oil wine stew potion ale hot_chocolate` at the middle of the surface, `size` its width. Leave the room empty.
- Animals, figures, dolls, skulls and hats: a head spot. Body: `"head": {"takes": "head", "at": [x, y just above the eyes, z], "size": width of the head there}`. Hat, helmet, wig: `"worn": {"fits": "head", "at": [middle of the opening], "size": width of the opening}`.
- Trees and leafy bushes: model trunk and branches; leaves are a socket: `"leaves": {"leafy": "oaktwig", "land": "forest", "places": [[x,y,z, dx,dy,dz, size], ...]}`, 30 to 90 places on the ends of branches. Kinds: oaktwig mapletwig birchtwig bough pinepad acaciapad tuft blossom frond curtain. Small plants, flowers and single leaves are modelled.
- `is` and `aka` are filled in. Where the id has an odd word order, set the plain word: `{"is": "tin_whistle"}`.
- `finish`: painted polished varnished glazed plated gilded printed. `depicts` for a statue, toy or picture of something.

## Which thing
- The name counts, the picture shows the shape. Leave out what the picture adds: roots under trees, drinks, steam, glow, letters, a real maker's design. Clothes: choose a friendly colour instead of beige.
- **A pair is built once**: one shoe, one glove, one earring, one sock; ice skates and slippers too. Wedding rings, chopsticks, drumsticks and dice, which lie together, are two, touching.
- **No goods in the furniture:** shelf, market stall, wardrobe, plate rack and tool belt are empty. What cannot be taken out stays: coins heaped in the treasure chest, books glued by a relief, food on its own plate.
- **Clothes** hang empty on an invisible body, with thickness, open neck, sleeves and hems, `hollow=True`. The bar are the ones by `tools/designs/redo43.py` (`t_shirt`, `jeans`, `jacket`, `glove`, `sock`), `redo18.py` (`suit_jacket`, `shorts`) and `redo50.py` (`pajamas`, `sweater`): read the one nearest to your piece and its small helpers (`Cloth`, `folds`, `dents`, `wall`, `over_`, `ovals`, `U`), import them, and change cut, length, collar, closure and colour. Sleeves hang straight down at a slant, never bowed like balloons; shoulders slope; cloth shows a few soft folds. One base per kind of garment in your script, several garments from it.
- Portraits, maps and prints in the picture: a plain sign instead (a star, a few hills), or nothing. Never a crude face.
- Buildings: walls closed, windows recessed 10 to 25 cm with a frame and sill, a plinth, a roof that overhangs, all four sides finished; no ground plate unless the thing is a place (park, harbour). Up to 1,500 points.

## Never
Never more than one run of your script at a time, never in the background: the user works on this computer. The kit lets three builds run for all builders together. A piece that says TOO HEAVY gets a simpler design. While you change one piece, run only that id.
Never run geode.exe yourself, promote, commit, push, change shared tools or the brief, touch other builders' scripts, start agents. Do not read other design scripts for style; if one thing needs a trick, grep for its name in `tools/designs/` and read that function only. Keep commands short and output small: tokens are the budget.
