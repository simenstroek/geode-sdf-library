# Writing an asset spec (read fully, with JUDGING.md, before you write anything)

A spec is JSON that Geode turns into a signed-distance-field shape. `geode` below means the built executable.

    python tools/lib.py build DIR cNN   # the normal way: builds, checks and renders candidates/cNN.json
    geode --build SPEC.json OUT.sdf     # only for a spec without a `tags` block, Geode refuses that key
    geode --validate OUT.sdf
    geode --schema            # every brush, setting and preset

Fix every build error and validate warning ("separate pieces", "never reaches the surface").

## Units and frame
- 1 unit = 1 metre. Y is up. The asset sits on y = 0, centred on x = 0, z = 0.
- `size` is the FULL extent. Angles are degrees. `rotate` may not be combined with `axis` or `from`/`to`.
- Cylinder, prism, polygon run along local Y; `axis` ("x"|"y"|"z") or `from`/`to` + `radius` point them elsewhere.
- `rotate [a,0,0]` with positive a tips the +Z end DOWN. `rotate [0,a,0]` turns local +X toward -Z.
- The viewer looks from +Z (front) and +X. Fronts, stair feet and open or concave sides face +Z.
- `type.json` `max_dim_m` is the allowed [min, max] of the LARGEST dimension.
- Do not draw details thinner than about 2% of the longest side.

## Spec format
    {"tags": {...see _brief/TAGS.md...}, "layers": [ {"name": "Stone", "roughness": 0.8, "metallic": 0, "shapes": [ <shape>, ... ]} ]}

Shape: `{"name", "brush": "sphere|cube|cylinder|prism|polygon|lathe", "at", "size", "color": "#rrggbb", "round": 0..1, "blend": metres, "mode": "add|sub|intersect|seam|emboss|deboss|paint", "rotate", "axis", "mirror": "x|z|xz", "repeat", "children"}`

- Shapes combine in list order; `sub` and `intersect` act on what came before IN THE SAME LAYER or group. A cut that must pass through two materials is repeated in both layers.
- A `sub` shape paints its colour on the faces it carves. A group's `color` is not inherited: colour every child.
- `mirror`: put the shape on the POSITIVE side only. A shape on the negative side vanishes.
- `repeat`: `{"linear":[nx,ny,nz],"steps":[sx,sy,sz]}` is centred on `at`. Radial repeat works (`{"radial": n, "radius": r, "axis": "z"}`: each copy sits `r` from `at` and turns with it; check the render). On a group it makes one inner group per copy.
- `lathe` (vases, column shafts, bowls): `{"brush":"lathe","at":[0,mid,0],"profile":[[radius,height],...]}`, 2 to 22 points, heights strictly increasing and relative to `at`. Radius 0 at an end closes it. Make sharp rings and mouldings as separate thin cylinders.
- `round` is a fraction. A short wide disc with round near 1 becomes a ball: keep discs at 0.05 to 0.2.

## How many shapes, and when a spline (measured in the game, 28 Dec 2026)
The game turns every model into triangles while people walk, so heavy models make it stutter. `lib.py build` prints each candidate's **points**: a shape is 1, every stretch of a spline between two points is 7 (that is what it costs), and each copy made by `repeat` or a group's `mirror` counts again.
- **Aim below 1,000 points** (three quarters of the library are below 720). Above 2,000 say why in `about`. Only whole buildings and large vehicles may go to 4,000; above that a third of all models is slow.
- **A spline only where a thing bends and changes in thickness, and one shape cannot do it:** tails, horns, necks, limbs, curved stems, hoses. Use as few points as the bend needs, mostly 3 or 4.
- **No spline for** anything straight (cylinder with `from`/`to`; `cone` when it tapers), short tufts, petals, leaves and scales (one stretched sphere, box or prism each), round things (`lathe`), or arcs of a circle (a ring clipped by a cube).
- **Never scatter a texture out of shapes.** The game adds noise of its own to rough stone, soil, gravel, mud, adobe, bark, thatch, bread, cork, cheese and ice. Natural rock under `nature/` (`is` rock, boulder, cliff, moss_rock, an ore, cave or mountain) gets layers and cracks up to 35 cm deep: model the plain, large form, let moss and crystals sit well into it, and use the right `is`. Fur, straw, knit and weave get none yet: show them with colour: a few shapes of another colour lying in the surface, or `patches()` in `tools/animal_kit.py` (`"mode": "paint"` does nothing). Either way model the clean form, then 20 to 150 larger tufts, wisps or lumps where they break the outline. The first gopher had 1,000 locks of 4 stretches each (29,700 points, 1.4 MB); the one with a smooth coat has about 900.
- **Small and apart is cheap, wide and overlapping is dear.** The game skips shapes that are far from the spot it works on. It cannot skip an `intersect`, and a large `blend` makes everything around it count. Keep both inside small groups, and group shapes by where they are.
- Thin parts still follow the 2% rule: thinner ones break up in the distance.

## Layers: one per material, moving parts apart
Read `_brief/TAGS.md`: it has the layer rules and the `tags` block that every new spec needs.
Textures are added per layer later. Names: Stone, Marble, Brick, Concrete, Plaster, Terracotta, Wood, Metal, Tile, Glass, Cloth, Rope, Paper and so on: the material, never "Accent". A moving part: `Wood_lid`. Faces of two layers must never coincide (the render speckles): let trim stand 1 cm proud.
No liquids, flames or gases: build it empty and unlit and give it a socket (`_brief/TAGS.md`).

## Rules from the human judge (rejections come from breaking these)
- **Sharp.** `blend` 0 between distinct parts, and small `round`. Soft blends read as melted sausages.
- **No ornament or metalwork from blended splines.** Build capitals, scrolls, legs, rings and spokes from cut solids with clear grooves and seams. Splines are only for smooth organic things, unblended.
- **Curved bars are machined:** a ring (cylinder minus cylinder) clipped by an `intersect` cube. Never a chain of short capsules.
- **Subtract, not only add:** recessed panels, niches, joints, grooves, sockets. Flush joints and panel lines are one `seam` shape (see CONSTRUCTION.md), not thin boxes.
- **Show how it is made:** a lid has a seam and hinges, stones have joints, bands have nail heads.
- **Detail every face**, not only the +Z projection (vaults, plinths, towers).
- **Detail at edges** and transitions; keep broad faces calm.
- **Nothing floats, half-touches or looks fragile.** Rubble rests on something. Pediment rakes meet at the apex. Arch stones, mouldings and mullions meet exactly; concentric arches share centres.
- **One asset, one module.** Stairs and platform are two assets. Paving is a large tileable block with no edge trim.
- **Real objects work like the real thing.** Look at how it is built before modelling it (an oil lamp has the wick hole facing up at the spout tip and a small air hole in the middle).
- A keystone is clearly larger than its neighbours.

## Masonry and arches
- Courses: thin `sub` cubes (0.025 high, 0.045 deep) as bed joints on both faces, plus staggered head joints. A plain flat wall is a failed candidate.
- Arch ring: group of a big cylinder (axis z) minus a smaller one, minus thin radial cubes as joints, `intersect` a cube keeping the upper half; a larger keystone on top.
- Pointed arches, masonry and crenels: see the helpers in `tools/med_lib.py`.

## Variety
Candidates of one type must differ visibly from across the room: proportions, construction, period, ornament level. A culture's assets are designed for that culture, never a recoloured copy of another's.
