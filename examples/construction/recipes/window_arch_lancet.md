# Cut an opening with an arched top (window, door, niche)

Spec: [window_arch_lancet.json](window_arch_lancet.json) (builds as is). Variants rendered below: [window_arch_lancet_variants.png](window_arch_lancet_variants.png).
Author's example, interpreted and extended. Wall is thin along **X**, wide along **Z**, 3 m high, standing on y = 0.

## The idea, in short
An opening is **one group in `sub` mode**. Everything inside the group is the *shape of the hole*, and the shapes inside combine only with each other, so the hole can be rounded, mirrored and clipped without touching the wall. The wall is a plain slab; the group cuts it.

## Reach for it when your object has
Windows, doors, gateways, niches and alcoves, tunnel mouths, arrow slits, shrine and cabinet openings, hatches and portholes, bays in an arcade. Also use the *ideas inside it* without the arch:
- **A cut with a flat end** (a recess that must stop square): put the cutter and an `intersect` clip in the same `sub` group.
- **A pointed or rounded-top outline** (arches, lancets, teardrops, a bullet-shaped plate): a rounded box with `mirror` and an off-centre position.
- **N identical openings** (a row of windows, bays, slots): `repeat` on the cut group, one count and one step, not N copies.
- **A bevelled rim** on any cut: the cut group's own `blend` with `chamfer`.

## Parts (all inside the host's coordinates; the group's `at` is the opening's centre)
| Part | Role |
|---|---|
| `Host_Wall` | Scaffolding: stands in for the surface. Leave it out or replace it with your own surface. |
| `Window_Arch_Lancet` (group, mode `sub`) | The hole. Its `blend` 0.1 with `chamfer` bevels the rim; `repeat` linear [1,1,2] step z 1.0 makes two. |
| `Cutter` | Rounded box (`round` 1.0 = full), taller than the opening and deeper than the wall (2 m through a 0.3 m wall). `mirror` z with `at.z` = -0.2 folds it into a pointed arch (below). |
| `Bottom_Limit` | `intersect` box inside the group: squares off the cutter's rounded bottom at the sill height. Lower edge = `group.y + at.y - size.y/2` = 0.95 m. |
| `Optional_Interior_Profile` | `deboss` thin box: a shallow step in the opening's side. Depth is `blend_strength` (0.025 m). Subtle; remove it for a plain reveal. |
| `Optional_WindowSill` (group, outside the cut) | Sill on both wall faces (`mirror` x); same repeat as the cut. Its `WindowSill_Carve` (a `sub` rounded box) undercuts the overhang. Swap the carve for another shape or delete it. |

## Why the point appears (this is the trick)
A box with full `round` is a stadium: its top is a half circle of radius `size.z/2`. `mirror` z folds space at z = 0, so only the half of the cutter that lies on z >= 0 counts, and it is mirrored. With `at.z` = 0 the whole half circle is kept: a **round arch**. With `at.z` negative the kept half is cut off the arc's shoulder, so the two sides meet in a **point**.
- Opening half-width = `size.z/2 + at.z` (at.z <= 0). Keep it above 0 or the cutter vanishes.
- More negative `at.z` = a sharper point. To keep the same width, raise `size.z` by twice the offset: width 0.6 is `at.z` -0.2 with `size.z` 1.0, or -0.35 with 1.3 (sharper, and taller).
- The apex sits just under `group.y + Cutter.at.y + size.y/2`.

## Linked values (change one, change the other)
- `Repeat` count and `steps` on the cut group and on the sill group **must match**. Change one, change both.
- `Bottom_Limit.size.z` >= the opening's width, and `size.x` > the wall thickness, or the clip trims the sides.
- Cutter depth (`size.x`) must exceed the wall thickness with margin, so the hole goes through.
- Sill top should sit a little above the opening's bottom edge (here 1.0 vs 0.95) so there is no gap.
- Group `blend` (the rim bevel) must stay well under half the wall thickness.

## Verified variants (see the sheet: base, noprofile, round, sharp, nosill, hard, flat, nolimit, one)
- **Round arch:** `Cutter.at.z` 0, `size.z` = the width.
- **Sharper:** `at.z` -0.35, `size.z` 1.3.
- **Flat-topped (rectangular):** `round` 0 and drop the `mirror`; `size.z` = the width, `at.z` 0.
- **One window:** repeat [1,1,1].
- **Hard edge:** group `chamfer` false and `blend` 0.
- **No profile / no sill:** delete the `Optional_` parts.
- **Without `Bottom_Limit`** the bottom stays round and bites into the wall below: do not leave it out.

## Gotchas
- A mode applies to **everything before it in the same list**. That is why the clip lives in the cut group: an `intersect` in the wall's list would clip the wall.
- The sill must sit **outside** the `sub` group, or the cut removes it.
- `emboss` and `deboss` are shallow reliefs (a few cm). They are for borders and steps, not for deep recesses.
- A group's `mirror` keeps the group's side of the plane and mirrors that (build one side; anything past the plane is dropped). Needs Geode built after 2026-12-18.
- Round the numbers you choose (multiples of 0.05 m) and keep the relationships above rather than copying decimals.

## Not tried (ideas, unchecked)
A lintel or hood above (an `add` box outside the group); a second, smaller cutter group for a stepped (recessed) frame; the same cut on a curved host such as a column or dome (cutter depth must then exceed the thickness at its thinnest).
