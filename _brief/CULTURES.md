# Culture packs from reference sheets: how to build a piece

Korean, Native American, Maori, First Nations, African, Latin American, Norse and Celtic. Work in this repo's root folder.

Read once, in this order: `_brief/CONSTRUCTION.md`, `_brief/GUIDE.md`, `_brief/JUDGING.md`, `_brief/TAGS.md` (layers and tags; it wins), `tools/sdfkit.py`, `tools/fantasy_kit.py` (useful: wheel, chain, candle, studs, stone_wall, tiled_slope), and one function of `tools/designs/fantasy_props.py` for style and economy. The level to beat is `contact_sheets/fantasy.png`.

## Each type
1. Read `<dir>/type.json` (brief, `max_dim_m`, `scale`). Look at its reference: `_scratch/refs/<culture>/<cell>.jpg` for each of its `cells`. Join several in one picture to look at once.
2. The reference gives shape, proportions and construction. It is a generated picture: where it is wrong about how the real thing is made or held together, build the real thing. Skip wood grain, crackle, scratches and other texture.
3. Write the construction plan into `about`, then the design as one function in your script `tools/designs/<batch>.py`, which writes `{"about", "tags", "layers"}` to `candidates/cNN.json` (first free number).
4. `python tools/lib.py build <dir> cNN`. All gates and tags must pass.
5. LOOK at `img/cNN_color.png` (iso, front, side, back) beside the reference: `python tools/review.py _scratch/<batch>/look.png <dir>:cNN ...` puts them side by side, several at once. Ask: would a stranger name this object at thumbnail size? Is the silhouette the reference's? Fix and rebuild. At most 4 looks a piece.

## Form
- The rules in `_brief/FANTASY.md`, "Form rules", hold here too (one strong silhouette, CSG, blends only where the real thing is one piece, joints that follow the shape).
- Budget 15 to 60 primitives for a prop, 30 to 90 for furniture and architecture, up to 130 for a building, vehicle or figure. `python tools/construct_check.py spec.json` counts them.
- **Scale.** Small things are modelled enlarged by `scale` in type.json, so that nothing gets too thin: put that same number in the tags as `"scale"` (leave it out when it is 1). `max_dim_m` is already the enlarged size.
- **Pose.** Things that stand, stand on y = 0. Long and hand-held things (weapons, tools, paddles, flutes, spoons, staffs) stand upright along y, business end up, broad face to +z, lowest point on y = 0: lying flat they vanish in the thumbnail. A blade in its sheath stands hilt up. A mount of `held` allows that. Make heads, blades and grips generous (10 to 20% over real size) on anything longer than 1 m. Masks, shields, panels and plaques stand upright facing +z. Pendants and hanging things hang upright, lowest point on y = 0.
- **One thing per asset** (`_brief/TAGS.md`, section 0). A stall without its goods, one shoe instead of a pair: the game puts them together as a set. What stays in one asset touches, or the build fails: a lid or a cork overlaps a little where it rests, and has its own layers.
- **Thin things chunky:** cord, strings, straps, fringe and lattice at least 2% of the longest side, and fewer of them than in the picture (5 strings read as 12).
- **Weave:** coiled baskets are stacked rings (one repeated, with a lathe body behind them). Woven ones are a lathe or box body with a repeated raised pattern of staves and bands: never hundreds of separate strands.
- **Pattern** (paint, beads, embroidery, inlay) is a few bold shapes in clear colours: thin raised relief, or a deeper form if it is one in the real thing. Leave it out before it becomes noise.
- **Carving** is deep, clear cuts: spirals as concentric ring cuts or a tapering groove, interlace as crossing bands with an over and an under. It must read at thumbnail size.
- **Faces and figures:** big smooth masses blended within the head or body, then crisp cuts for eyelids, nostrils, lips and hair. Mirror them in x. A flat board with holes is a failed mask. Give a face real planes: brow over eye socket, nose bridge, cheeks, lips with volume. The back of a mask is hollowed.
- No real writing, runes or glyphs. No nudity: figures wear a cloth.
- No reskins: the same kind of object in another culture (a quern, a spoon, an axe) must differ in shape, not just in colour. Check `contact_sheets/`.
- Slow builds (over a minute) often come from a turned shape inside a group that is repeated radially. Use straight cutters with the radial repeat on the shape itself.
- A door, window or niche must be deeper than the thickest part of the wall it sits in (adobe bulges) and cover its `cut` by at least 5 cm on every side. Look at it in `tools/joint.py --wall` with the wall it belongs to: grey faces or dark slits beside the frame mean the cut shows.
- An opening cut from several stacked shapes: let the cuts overlap by at least 2 cm. Cuts that only touch leave a paper-thin skin across the opening. No gate finds it: look for thin lines in the front view.
- Walls, corner posts, doors and windows need `sockets` or a `cut` (`_brief/TAGS.md`, section 2), or the build fails. Look with `python tools/joint.py <dir> cNN`. Each culture with walls needs a corner post.
- No liquids, flames, smoke: a socket (`_brief/TAGS.md`). Glass is "Glass".

## Colours to start from
Red-brown wood #7a4a2c, pale wood #b98d5a, dark wood #4a2f20, bamboo #a8a35a, straw #cdb06a, wicker #b08347, rope #b0905c, hide #c9a876, leather #7a4527, bone #dccfae, horn #6b5a48, iron #565a5f, bright steel #9a9fa5, brass #b08d3f, bronze #8a6d3a, copper #b0683e, silver #b4b8bc, gold #c39a3c, grey stone #8f8d84, dark stone #5f635f, terracotta #a95f3c, black ware #2e2f31, celadon #8fb59d, greenstone #3f7a55, turquoise #3fa7a0, red #a63a2b, cream #e2d6b8, black #2b2b2b.

- **Round things** (jars, bowls, bells): the lathe profile is a real smooth curve, 12 to 20 points computed from a formula or a spline, not 6 typed by hand: corners show as bands. Compare the outline with the reference's: where is it widest, how does the foot start?
- **Rough stone** (standing stones, boulders, sinkers): a thick mass, depth at least 60% of the width, cut by 8 to 14 big tilted planes on ALL sides so that no face is flat or parallel to another, edges rounded a little (.02 to .05). Not a slab with nicks along its edge. Look at the back.
- **Soft things** (hide, leather, cloth bags, pouches, cushions): pillowy, never a box. Start from a flattened ellipsoid or a strongly rounded cube with real blends, faces bulging, edges pinched thin at the seams, corners pulled in, flap lying over the bulge with its own curve, a sag or two. Straps and cords bend.
- **Glaze and polish:** low roughness (.2 to .35) on glazed, lacquered and polished layers.

- **Level to beat for figures and beasts:** `korean/props/statues/statue_haetae` and `latin_american/architecture/carvings/jaguar_head` (`thumb.png`). Coloured masks: `first_nations/props/masks/mask_eagle`, script `tools/designs/he04.py` (`paint`, `eye`, `brow`, `lips`). Interlace: `weave` in `tools/designs/he03.py`. Script `tools/designs/he01.py` has `Field`, `view` and `drape`: they place grooves, ridges and scales on a blended surface. Import them.

- **Decoration on a bulge** (beads on a pouch, paint on a mask): one layer per colour, all its patches as straight prisms in ONE group, clipped once by ONE cheap inflated copy of the body (a single ellipsoid or rounded cube, 0.5% larger). Not the whole body again for every patch: two bags got 300 shapes that way.

- **Weight:** the game weighs every layer. Sheet metal, pots, bags, drums, boxes, mail, helmets and metal fittings are built thicker than real: give those layers `"hollow": true` (only what is truly solid goes without: a stone, a blade, a club, an anchor).

## Known traps
- **Build time:** a piece builds in under 30 seconds. `repeat` on a GROUP copies it for every step (22 x 10 copies of a ring took 4.5 minutes): put big repeats on a single shape, use a few long grooves or seams instead of hundreds of small parts, and never repeat in two directions on groups.
- `mode: "paint"` shows nothing in the render: do not use it. Make the pattern a shape raised by about 0.5% of the object's size, clipped to the surface with `intersect`.
- Never run geode without arguments: it opens the app on the user's screen. Render only through `tools/lib.py`. For a close look use `--preview <sdf> out.png --color --view iso --focus x,y,z --zoom 4 --size 700`.
- `repeat`ed shapes inside a `sub` group: put the repeat on a group. No `"mirror": null`. A `seam` or `sub` that comes first in its group is added as a solid.
- A shape on the negative side of its own `mirror` vanishes.
- Splines are never thinner than radius .01 m. `S()`-made shapes default to blend 0 and round 0. For sharp tips, barbs and thin wires put the spline in a group with `size` below 1 and draw it larger (`fine` and `up` in tools/designs/he16.py), or cut the point from a flat plate. On a shape with `axis: "z"` a radial repeat needs `"axis": "y"` to make a ring that faces z; with "z" the ring lies flat and disappears.
- Cutters that only touch leave a skin: overlap them by 1 cm. A cutter paints its own colour on what it cuts.
- Faces of two layers never coincide: 1 cm proud (scaled to the object).

## Limits
Touch only your own type folders, your script and `_scratch/<batch>/`. Do not promote, commit, push, change shared tools, edit `vocab.json`, run `elo.py`, start agents or call advisor. Run one build at a time. Be economical: do not reread files or print whole specs.

## Architecture pieces (no reference picture)
The types with an empty `cells` in their `type.json` have no reference: the brief names the shape and the kit size, you design it. Look at the finished pieces of the same culture (`contact_sheets/<culture>.png`) and match their materials, colours and carving. Rules:
- Read `_brief/TAGS.md` section 2 again for these: walls have `left` and `right` sockets at their foot, exactly at the ends and on the centre line; the corner post has one `post` socket; doors and windows have mount `opening` and a `cut` hidden behind the frame, with no wall around them. Run `tools/joint.py` on every wall, post, door and window and look at the picture.
- Keep to the kit size in the brief: all walls of a kit have the same length, height and thickness, and their ends are flat and square so that they repeat in a row. The post is a little higher and wide enough to hide the notch.
- Whole buildings are models a player places as they are: real proportions, a door a person can use, several depths (plinth, wall, opening, eave, ridge), detail where the eye goes, not everywhere. Roofs show thickness at the edge. Use repeats and mirrors for tiles, beams, stones and shingles.
- Stone, mud and thatch need uneven edges and a few larger irregular shapes, never a smooth box or a perfect cone.
- Empty and unlit: hearths, ovens, lanterns, chimneys and fountains get sockets instead of fire, smoke or water.

## Statues of people and animals
- **No living people or animals (user, 24 Dec 2026), only statues.** It must read as a made object: one material or a few (stone, bronze, carved or painted wood, clay), carved hair and eyes, tool marks or casting seams, a plinth or base where one fits. Dead game, fish and meat as food are fine.
- Static figures in a natural pose with weight in it: hips and shoulders tilted against each other, one leg carrying, head turned a little. Never a stiff T or a symmetric doll: build the body without the mirror, or mirror it first and then bend and turn the parts.
- Adult people are 7 to 7.5 heads tall. Order: ribcage, pelvis, limbs as tapered blended masses, then hands with separate fingers that really grip what they hold, then clothes as their own thicker shells with folds and hems, then belts, jewellery and weapons.
- Faces are small, so keep them simple and firm: brow, eye sockets with lids, nose, lips, chin, hair as a mass with grooves. Dignified people, no caricature. Skin, cloth, hair, metal and leather are layers of their own. Figures stand on their own feet; a thin base only where one is needed.
- Animals: look for the real skeleton: shoulder blade, elbow, the backward hock, the belly line, the neck coming out of the chest. Fur is a few large tufts and grooves, not spikes.
- Rigs for the anatomy: `tools/designs/beasts.py` (animals) and `tools/designs/people.py` (people); read their docstrings. Give every layer the material of the statue, not skin or fur.
- Tags: `is` is `statue`, `figurine`, `carving` or the like, and `depicts` says what it shows.
- Weight: cloaks, hats, bags, sails, kites, mail and sheet metal are shells: `hollow: true`.

## Last check before the report
Run `python tools/gates.py <type dir>:cNN ...` over ALL your final candidates (it reads the build results). Fix every FAIL (floating bits, size outside the limits, changed after its last build) and run it again until it says all pass. Never write "passes gates" without this.

## Report (at most 10 lines)
Per type: `<dir>:cNN`, primitive count, what is still weak. Then any `missing word:` for `vocab.json`. A type that you could not get right after 4 looks: say so plainly.
