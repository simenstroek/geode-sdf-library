# A plank door in a doorway (and how much detail it deserves)

Spec: [door_wood_medieval.json](door_wood_medieval.json) (builds as is, 20 shapes). Variants rendered: [door_wood_medieval_variants.png](door_wood_medieval_variants.png) (base, arch, nobars, planks3, nolintel, nailsadd).
Author's example, interpreted and trimmed. Wall thin along **X**, **+X is outside**, the door opens toward -X, standing on y = 0. Sibling recipe: [window_arch_lancet](window_arch_lancet.md) (same host wall and the same opening technique).

## The idea, in short
A doorway is two separate things: a **hole** (one `sub` group, as for a window) and a **leaf** (a separate additive group, the door itself, sized to fill the hole). Everything else is optional dressing around those two. The first level of detail is already a door; every later level adds shapes and should earn them.

## Reach for it when your object has
Doors and gates of planks, shutters, hatches, trapdoors, cellar doors, chest or cupboard fronts, palisade gates. The ideas travel on their own:
- **A leaf made from N repeated strips** (planks, slats, louvres, boards): one strip with `repeat`, count x step = the width to fill.
- **Straps or bands across a surface with fixings** (iron bars with nails, bindings, rivet rows): one bar with `repeat`, and a row of fixings repeated *inside* the bar group so each bar carries its own row.
- **A repeated part on a pair of positions** (two hinges, two latches): `repeat` of 2 with a step, centred on `at`.
- **Dressing on both faces of a wall** (lintel, step, sill): a group with `mirror` x, one side built.
- **A turned handle**: a `lathe` profile instead of stacked cylinders.

## Detail budget (read this before you add anything)
Level 1, the object: `Host_Wall`, `Doorway` (Cutter), `Door_Planks`. 4 shapes, and it already reads as a door.
Level 2, what reads from a few metres away: `Optional_Iron_Bars` (rows of bars), `Optional_Door_Hinge`, `Optional_Doorway_Lintel`, `Optional_FootStep`. Pick what fits the building.
Level 3, a handle: `Optional_DoorKnob` (a lathe). One is enough; it is "just an example".
Level 4, not worth it at this scale, so left out of the spec: lock plate, keyhole, bar-to-hinge attachments, per-plank grain. They cost shapes and vanish beyond arm's length. Add them only if the object will be seen close up, and then as one small group.
A house has several doors and windows: spend detail on the silhouette and the rhythm (planks, bars, a step), not on any one hinge.

## Parts
| Part | Role |
|---|---|
| `Host_Wall` | Scaffolding for the surface. |
| `Doorway` (group, `sub`, chamfer 0.1) | The hole. Its rim bevel is the group's `blend` with `chamfer`. |
| `Cutter` | Box through the wall, mirrored in z: 1.5 wide at `at.z` -0.2 gives an opening 1.1 wide (half-width = size.z/2 + at.z). Taller than the leaf, and it starts below the floor (y -0.75) so the threshold is open. Flat-topped as it stands. |
| `Door_Frame_Gap` | `emboss` thin box on the side the door opens to (x = -0.05): a 2.5 cm rebate between leaf and frame. Barely visible; drop it first. |
| `Door` (group) | The leaf's parts, together so the whole door can be moved, hidden or replaced. |
| `Door_Planks` | One plank, `repeat` linear 4 along z, step 0.28, `round` 0.52 (the rounding makes the joints between planks). 0.05 thick, 2.2 tall, sitting in the opening (x 0.01). |
| `Optional_Iron_Bars` | Group `avoid` mode: a bar (`Bar`) repeated 4 times up the door (step 0.5), plus a row of `Nails` (`push` mode, repeat 4 across, step 0.27, `mirror` x so they show on both faces). |
| `Optional_Door_Hinge` | On the hinge side (z +0.55), the knob side is the other (-0.45). A pin (cylinder) and straps, repeated twice up the door (step 1.0). |
| `Optional_DoorKnob` | A lathe on the knob side. |
| `Optional_Doorway_Lintel` | Beveled slab above the opening, flipped so its taper points down; group `mirror` x puts one on each face. |
| `Optional_FootStep` | Slab in front of the door with a chamfered top (a `sub` child with `chamfer`); `mirror` x for both faces. |

## What to change (and what it moves)
- **Opening width** = Cutter `size.z`/2 + `at.z`. **Leaf width** must cover it: `Door_Planks` repeat count x step >= the opening width (here 4 x 0.28 = 1.12 for 1.1). With 3 planks the opening shows through (see the `planks3` tile). A wider plank with fewer planks works if count x step is kept.
- **Opening height:** Cutter `size.y` and `at.y`; the leaf's top (plank `at.y + size.y/2` = 2.31) must reach the opening's top, and the lintel sits just above it (2.51 minus its own flip).
- **Arched top:** the Cutter's `round` (the author's note; 1.0 gives a round top). Remove the lintel with it. The flat-topped leaf stays flat-topped.
- **Number and spacing of bars:** `Optional_Iron_Bars` repeat count and step (centred on its `at`, y 1.25: bars at 0.5, 1.0, 1.5, 2.0). Bar width (`Bar.size.z` 1.14) should stay a little inside the leaf width.
- **Nails per bar:** repeat count and step inside the bar group; they follow the bars automatically.
- **Hinge side:** `Optional_Door_Hinge.at.z` and `Optional_DoorKnob.at.z` on opposite sides; a door opens toward the side the frame gap is on.
- **Plank rounding:** `round` on `Door_Planks` (0 = hard butt joints, 0.52 = soft seams).

## Verified behaviour of the less obvious modes
- **`avoid` on the bar group, with blend strength 0** behaves like an ordinary add (bars sit on the planks). **Keep its strength at 0:** at 0.02 the bars disappear, because `avoid` keeps the group that far clear of everything before it, and the bars lie flush.
- **Nails use `push`:** the heads read as larger, cleaner pyramids than with `add` (see `nailsadd`). Raising their blend strength to 0.02 adds a raised collar around each nail; leave it at 0 for plain heads.
- **`emboss`** (`Door_Frame_Gap`) is a shallow relief (depth is the blend strength, 0.025): a rebate, not a recess.

## Gotchas
- The leaf is **additive and separate**: it must fill the hole you cut or the hole shows. Change the hole and the leaf together.
- A mode applies to everything before it in the same list. The bars' `avoid` is inside the `Door` group, so it sees only the planks; the nails' `push` is inside the bar group.
- The hole and the dressing (lintel, step) must not live in the same `sub` group, or the hole would cut them.
- A group's `mirror` keeps the positive side and mirrors it; put the dressing on x > 0 and let `mirror` make the other face.
- Round the values you keep (multiples of 0.05 m or 0.01 for small parts) and hold the relationships above.

## Not tried
Swinging the door open (rotating the `Door` group about the hinge line needs the group's pivot at the hinge); a stable (split) door; a door set into a curved host such as a round tower.
