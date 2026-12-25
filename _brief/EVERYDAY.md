# Everyday, food and vehicles: how to build a piece

For "the Everything Game": a player types a word and the thing appears. These are the words most players try first (`everyday/types.json`, `food/types.json`, `vehicles/types.json`; `batch` in each type groups what shares parts). There are no reference sheets, so look at real pictures of the thing yourself and build the one shape everybody knows, so that it is recognised at a glance from ten metres.

Read once: `_brief/GUIDE.md`, `_brief/CONSTRUCTION.md`, `_brief/TAGS.md` (it wins), `tools/sdfkit.py`, and "Form rules" and "Working" in `_brief/FANTASY.md`.

1. **The plain default.** No culture, no period, no brand, no lettering, no logo, no red cross. Clear friendly colours, true proportions, slightly chunky (nothing under 2% of the longest side). Suitable for children: no blood, no fear, no alcohol or tobacco.
2. **`tags`:** `is` is the plain word a player types (`car`, `dog`, `steak`), the `aka` of the type go in `aka`. Small things are built at real size; use `scale` only if the type's size is not the real one.
3. **Layers by material, moving parts apart**, as the brief of the type lists them. Lids, corks and the like are `loose`, doors `hinge`, wheels `spin`.
4. **Animals:** lifelike figures that stand or sit still on y = 0, facing +Z. One body layer in the meat it is made of (`beef`, `pork`, `lamb`, `venison`, `poultry`, `fish`, else `meat`), hidden inside, and the coat (`fur`, `wool`, `feather`, `skin`) as the layer that is seen, about 3% of the body's height thicker, so they never share a face. Patches and stripes are coat layers too, standing 1 cm proud. Real anatomy first: head to body, leg joints bending the right way, hooves or paws, tail. A few big blended masses, then crisp eyes, nostrils, mouth. Eyes are open and calm. No fur texture. Use `tools/animal_kit.py` if it is there.
5. **Meat:** cooked and raw of one kind are twins in shape: raw is pink or red with pale fat, cooked is brown with grill marks. One clean piece, no plate.
6. **Vehicles:** wheels round and equal, on their axles, arches cut into the body, windows a `clear_glass` layer set in, lights and door seams cut. All sides and the underside finished.
7. **Figures of people:** simple painted figurines with a friendly plain face, nobody real.

Work in batches of 10 to 15 (`batch`). Script per batch: `tools/designs/ev_NN.py`. The rest as under "Working" in `_brief/FANTASY.md`.
