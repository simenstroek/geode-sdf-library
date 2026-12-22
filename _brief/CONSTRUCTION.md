# How to build an asset (read before WORKER.md's build step)

Goal: a spec that reads like a modeller's, short and editable, not a pile of hundreds of placed boxes. Appearance is judged separately; this is about the *way it is built*.

## 1. Write a construction plan first (5-10 lines, before any JSON)
Put it in the spec's `about` field. Say, for this object:
- **Mass:** the one or two solids it starts from (a slab, a drum, a lathe profile).
- **Cut:** what is *physically recessed, hollow, arched, grooved or notched*, and so a cut (`sub`) from that solid.
- **Repeats:** what occurs several times in a row or around a circle, and so a `repeat` (once, not N times).
- **Symmetry:** which plane the object is mirror-symmetric in, and so builds one side and `mirror`s it. If it is not symmetric, say so and build it as it is.
- **Joints:** where do two plates, boards or stones meet flush? That is a `seam`, not a row of thin `sub` boxes and not separate blocks.
- **Trim:** what is clipped to a shape (`intersect`), or raised/recessed by a shallow relief (`emboss`/`deboss`).
- **Added:** what is genuinely a separate part standing on the surface (a handle, a lamp, a knob).
Each answer may be "none". An object with no recesses needs no cuts; an asymmetric one needs no mirror. Do not add an operation to have used it. Do ask the question for every object, because the usual mistake is stacking many small boxes where one cut or one repeat would do.

## 2. Facts about the operators (all checked against the build)
- `mode` (`sub`, `intersect`, ...) applies to **everything before it in the same list**. To cut or clip only one part, put that part and its cutter in a `children` group.
- A `sub` shape **paints its own colour** on the surface it cuts: give cutters the colour of the thing they cut, or the recess goes grey.
- `repeat: {"linear": [3,1,1], "steps": [1.2,0,0]}` makes 3 copies **centred on `at`** (at x-1.2, x, x+1.2). `repeat: {"radial": 9, "radius": 0.3, "axis": "z"}` puts 9 around `at`.
- `repeat` and `mirror` also work on a **group** (needs a Geode built after 2026-12-18; the clipping mirror after the commit that says so in `git log`): every copy of the group is evaluated, linear ones centred on `at`, radial ones `radius` from `at` turned about `axis`; a group's mirror, like a shape's, keeps the positive side of the plane through the group's parent origin and mirrors that (what lies past the plane is dropped), so build one side. Unlike a shape's linear repeat, odd copies are not flipped. Use it for a pilaster with its capital and base, a bay of a colonnade.
- A repeat steps along the shape's *own* (rotated) axes: for a rotated shape, repeat inside an unrotated group, or rotate the group instead.
- A radial repeat's `radius` is each copy's distance from `at`; the copies turn with it.
- `mirror: "x"` (or "z", "xz"): put the shape on the **positive** side only. Works on groups: one group mirrored makes the other half.
- `emboss` / `deboss` are shallow reliefs (depth is set by `blend`): subtle, good for plaques and panel lips. For visible grooves and recesses use `sub`; for visible ribs use an added shape.
- `seam` (Geode 0.43 and later) leaves the body whole and cuts a groove **exactly where the shape's surface crosses it**: panel lines, plank and stone joints, lid and hatch lines, parting lines. `blend` is the groove's depth and about its half width (nothing at blend 0; use 0.5 to 1.5% of the asset's size); `chamfer: true` makes a V. It paints the shape's colour into the groove: a darker tone than the plate reads best. It follows curved and chamfered bodies all the way round, so make the cutter longer than the body, or end it inside the body to stop the line there. A group with `mode: "seam"` draws the outline of its union: two or three boxes give a stepped plate line. See the `panel_seams` recipe.
- `lathe` turns a profile: use it for anything round (columns, urns, domes) instead of stacked cylinders.
- **A solid building is not a thin wall.** A through-cutter (window, door) bored into a block goes right through it. Clip the cut group's depth with an `intersect` box inside the same group (as the arch recipe clips the sill), sized to the depth you want (e.g. 0.25 m for a recess).
- **A cut acts only on its own layer.** When material parts are separate layers (stone, plaster, wood), a door or window cut must be repeated in every layer it passes through. Build the cutter once in your script and emit the same group into each layer.
- **Grooves on a convex block** (mortar courses, tile lines): a ring-shaped cutter, an outer box minus an inner box in a `sub` group, then `repeat` it up the block. A plain slab cutter would split the block in two.
- **A gable or wedge** from a cube clipped by two rotated `intersect` boxes (each in its own group with the cube), or a `prism`: a prism's triangle lies in the shape's local X-Z plane and it extrudes along the local **Y** axis, as with cylinders (`axis` points that Y elsewhere). `rotate` on a `sub` group works.
- Place a shape from a feature of another (the top of the wall is `at.y + size.y/2`), not by guesswork; name every shape.

## 2b. Recipes: reuse techniques, not objects
`examples/construction/recipes/` holds small worked techniques, each a spec that builds plus a note on when to use it, which numbers to change, which values are linked, and what goes wrong. Read the index below **before writing your construction plan**, and match on the *technique your object needs*, not on its type: a windmill has no arched window, but its sails want a radial repeat and its frame wants a joint. Open every recipe whose "reach for it when" fits any part of your object. **Adapt, do not paste:** recompute the linked values for your sizes, drop `Host_*` (scaffolding for the surface) and `Optional_*` parts you do not need, and keep your own names.

| Recipe | Technique | Think of it for |
|---|---|---|
| [window_arch_lancet](../examples/construction/recipes/window_arch_lancet.md) | One `sub` group = the hole; rounded box + off-centre `mirror` = pointed arch; `intersect` inside the group = flat sill; `repeat` on the group = N openings; group `blend`+`chamfer` = bevelled rim | windows, doors, gateways, niches, tunnel mouths, slots, hatches, anything recessed with a clipped end or an arched or pointed top |
| [door_wood_medieval](../examples/construction/recipes/door_wood_medieval.md) | A leaf of repeated strips filling a cut hole; bands with their fixings repeated inside the band group; two-position repeat for hinges; a detail budget (what reads at a distance and what does not) | plank or slat doors, gates, shutters, hatches, trapdoors, cupboard and chest fronts, anything built from repeated boards or straps |
| [panel_seams](../examples/construction/recipes/panel_seams.md) | `seam` as panel lines: outline, stepped line from a group, a whole grid from two shapes, rings and long lines on a drum or dome, one side mirrored | sci-fi hulls and armour, hatches, access panels, machine housings, planks, ashlar, lids |

(More recipes are added by the author over time; the index grows with them.)

## 3. Examples (all build: `_scratch`-free copies are in `examples/construction/`)
Panelled wall: one slab; three recessed panels as ONE repeated cut; a buttress pair as ONE mirrored shape; a sunburst as ONE radial repeat.
```
{"shapes":[
 {"name":"wall","brush":"cube","at":[0,1.5,0],"size":[4,3,0.4],"color":"#efe2c0","round":0.01},
 {"name":"panel_cut","brush":"cube","at":[0,1.5,0.2],"size":[0.8,2.2,0.12],"mode":"sub","color":"#c9b88a","round":0.01,"blend":0,"repeat":{"linear":[3,1,1],"steps":[1.2,0,0]}},
 {"name":"buttress","brush":"cube","at":[2.1,1.5,0],"size":[0.4,3,0.7],"color":"#efe2c0","round":0.01,"mirror":"x"},
 {"name":"sunburst","brush":"cube","at":[0,0.05,0.3],"size":[0.08,0.5,0.1],"color":"#c9a227","repeat":{"radial":9,"radius":0.3,"axis":"z"}}]}
```
Arched openings, a domed cap clipped flat: the cut group is mirrored; the cap and its clip sit in their own group so the intersect touches only the cap.
```
{"shapes":[
 {"name":"block","brush":"cube","at":[0,1,0],"size":[2.4,2,0.8],"color":"#efe2c0","round":0.01},
 {"name":"arch","at":[0.8,0,0],"mode":"sub","blend":0,"mirror":"x","children":[
   {"name":"opening","brush":"cube","at":[0,0.6,0],"size":[0.8,1.2,1.0],"color":"#33445a","round":0},
   {"name":"arch_top","brush":"cylinder","at":[0,1.2,0],"axis":"z","size":[0.8,1.0,0.8],"color":"#33445a","round":0}]},
 {"name":"cap","children":[
   {"name":"dome","brush":"sphere","at":[0,2.1,0],"size":[2.4,0.8,0.8],"color":"#c9a227","round":0},
   {"name":"flat_bottom","brush":"cube","at":[0,2.2,0],"size":[2.4,0.6,0.8],"mode":"intersect","color":"#c9a227","round":0.01}]}]}
```

## 4. Check, then look
`python tools/construct_check.py spec.json` lists shapes that are identical but for position (use `repeat` or `mirror`) and counts cuts. It only advises. If a hint is wrong for this object (the repeats are not evenly spaced, the two sides differ on purpose), leave it. Then look at the render as always: a short spec that looks worse is not better.
