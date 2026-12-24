# Packs from the reference sheets of 24 Dec 2026: Roman, Art Deco, Greek, Mesopotamian

Chinese and Indian belong to the other run (`_brief/RUN.md`).

Work in this repo's root folder. **Read `_brief/CULTURES.md` first and do everything it says** (reading list, form rules, colours, traps, limits, gates, report). This page only adds what is different. The type table is `tools/reference_types.py`.

- **References:** `_scratch/refs/<culture>/<cell>.jpg`, one per entry of `cells` in `type.json` (`p.` props, `e.` elements, `l.` large architecture). `tools/review.py` shows the first one beside your render.
- **The reference is a hint, the brief decides.** Some pictures are cut off (a stump of a column, half a wall, a tower without its foot): build the complete piece the brief names. Some are dressed (a house with market goods, plants, people, a room full of furniture): build only the piece the brief names, bare, and never bake in things that are pieces of their own. Water, fire and lit glow in the picture become sockets. Glass that shines is just "Glass".
- **One thing per asset** (`_brief/TAGS.md` section 0, new). Furniture, stands, stalls, shelves and vehicles are bare: no lamp on the lamp stand, no pestle in the mortar, no pens, oars, pots or goods. One of a pair. What lifts off and belongs to this one thing (a lid, a stopper, a sword in its sheath, a pot made for its tripod) is a `loose` part in layers of its own; two parts never share a layer. If the picture shows more, build only what the brief names and list the rest in your report. Write no set files.
- **Repeats.** A piece that "repeats" ends flat and square at both ends, with its mouldings cut straight through, so that a copy set beside it at the pitch named in the brief continues every line. Column pieces are centred on the axis; a bay has its columns at plus and minus half the pitch or at the ends cut in half, whichever the brief's reference shows. Say which in `about`.
- **Many of these types exist already as an older, weaker piece.** Do not read its candidates and do not copy it: it is being replaced. Use the next free candidate number. If `meta.json` has old tags, still write a fresh `tags` block.
- **One look per pack.** Take shared parts from the pack's kit instead of drawing your own: Roman and Greek `tools/classical_kit.py` (read its docstrings; columns, capitals, mouldings, tiles, bricks, arches). If a part you need is missing, write it in your own script and name it in your report.
- **Moving parts have their own layers** (lids, wheels, leaves, a sword in its sheath): see `_brief/TAGS.md` section 1, and give them `parts`. Never `mixed` or `fused`.
- **Blending.** One piece of metal, clay or carved stone is blended or rounded where its parts meet; separate stones, boards and fitted parts keep crisp edges.
- **No painted detail:** no thin decals standing in for pictures. Vase paintings and murals become a few bold raised shapes or are left out.
- Statues and reliefs of people are fine (stone, bronze, clay), clothed.

Script names: `tools/designs/<batch>.py`, your batch name is in your task.
