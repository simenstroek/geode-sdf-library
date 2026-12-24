"""Architecture pieces of the culture packs, designed without reference sheets (one shared kit size per culture, so a whole house fits together).
  python tools/architecture_types.py    add them to <culture>/types.json and create the type folders (types already there are left alone)
One line per type: id | category | name | real size in metres (largest side) | note. * = hero."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
KIT = {  # length and height of a full wall piece, thickness, corner post height
 "korean": "Kit: walls 3 m long, 3 m high, .4 m thick, corner post 3.1 m; hanok: dark timber frame, white plaster, grey tiles",
 "native_american": "Kit: walls 3 m long, 3 m high, .5 m thick, corner post 3.1 m; pueblo: rounded tan adobe, log beams",
 "maori": "Kit: walls 3 m long, 2.3 m high, .3 m thick, corner post 2.5 m; carved red-brown timber, reed panels, thatch",
 "first_nations": "Kit: walls 3 m long, 3.2 m high, .4 m thick, corner post 3.4 m; Northwest Coast plank house: split cedar, adze marks, crest paint",
 "african": "Kit: walls 3 m long, 3 m high, .5 m thick, corner post 3.1 m; Sahel earth building: smooth ochre mud, protruding palm beams, relief patterns",
 "latin_american": "Kit: walls 3 m long, 3 m high, .5 m thick, corner post 3.1 m",
 "norse": "Kit: walls 3 m long, 2.4 m high, .4 m thick, corner post norse/architecture/posts/post_carved (2.5 m); stave and longhouse timber",
 "celtic": "Kit: walls 3 m long, 2.6 m high, .5 m thick, corner post 2.7 m; dry stone, wattle and daub, thatch",
}
T = {
"korean": """
wall_plaster_timber|walls|Hanok wall|3.0|white plaster panels in a dark timber frame, stone footing; wall sockets
wall_courtyard_tiled|walls|Courtyard wall with tile cap|3.0|stones and mortar in courses, grey tile coping; wall sockets
post_corner_hanok|posts|Hanok corner post|3.1|square timber on a cut stone base, bracket ends at the top; the pack's corner post
window_lattice|windows|Lattice window|1.4|two paper leaves with fine lattice; cut
door_plank_iron|doors|Plank storeroom door|2.2|iron bands and ring; cut
column_round_stone_base|columns|Round pillar on a stone base|3.0|red-brown pillar, painted capital
roof_hip_corner|roofs|Upturned roof corner|3.0|rows of giwa meeting at a hip ridge, sweeping up, painted rafters below
roof_giwa_section|roofs|Tiled roof section|3.0|curved slope with round and flat tiles, rafter ends
floor_maru|floors|Wooden veranda (maru)|3.0|broad planks tongued into beams, short posts on stones
steps_stone|stairs|Stone steps|2.0|four cut granite steps with side blocks
*pavilion|buildings|Garden pavilion|5.0|four pillars, open railings, tiled hip roof with upturned corners
bridge_arch_stone|bridges|Arched stone bridge|5.0|granite arch, low carved railing
chimney_tiled|roofs|Brick and tile chimney|2.4|patterned brick, tile cap; smoke socket
stone_lantern|garden|Stone lantern|2.2|lotus base, octagonal shaft, open light chamber, roof; flame socket
""",
"native_american": """
wall_adobe|walls|Adobe wall|3.0|soft rounded top, slight unevenness, a row of beam ends; wall sockets
wall_adobe_window|walls|Adobe wall with niche|3.0|deep niche with a shelf, straw-flecked patches; wall sockets
post_corner_adobe|posts|Adobe corner buttress|3.1|battered, rounded; the pack's corner post
door_t_shaped|doors|T-shaped doorway|2.2|stone-edged T opening with a hide curtain drawn aside; cut rect
window_adobe|windows|Small deep window|1.0|timber lintel, wooden bars; cut
roof_vigas|roofs|Flat roof with vigas|3.0|log beams, crossed latillas, low mud parapet, water spout
ladder_kiva|stairs|Kiva ladder|3.6|two tall poles, lashed rungs
oven_horno|buildings|Beehive oven (horno)|1.4|adobe dome, arched mouth, soot hole; fire and smoke sockets
*tipi|buildings|Painted tipi|6.0|hide cover with painted bands and animals, smoke flaps, crossing poles, pins, open door
*pueblo_house|buildings|Stepped pueblo house|7.0|three set-back storeys, ladders, vigas, small windows
longhouse_bark|buildings|Bark longhouse|7.0|arched pole frame, elm bark sheets, smoke holes
wigwam|buildings|Birchbark wigwam|4.0|dome of bark sheets tied over saplings, mat door
palisade_log|fences|Log palisade|3.0|pointed stakes, lashed rails
kiva_ring|buildings|Round stone kiva|6.0|ring wall in fine sandstone courses, bench, fire pit, open to the sky; fire socket
""",
"maori": """
wall_tukutuku|walls|Wall with lattice panels|3.0|carved uprights with woven stepped-pattern panels between; wall sockets
wall_reed|walls|Bundled reed wall|3.0|raupo bundles lashed to rails; wall sockets
post_corner_carved|posts|Carved corner post|2.5|spiral bands on all four sides; the pack's corner post
door_sliding|doors|Low sliding door|1.7|one carved slab in a carved frame; cut, the leaf slides
roof_thatch_section|roofs|Thatched roof section|3.0|layered raupo thatch, lashed battens
rafter_painted|roofs|Painted rafter (heke)|3.0|kowhaiwhai scroll pattern in red, black and white along a curved beam
post_ridge_carved|posts|Carved ridge post|3.6|ancestor figure at the foot of the central post
*house_meeting|buildings|Meeting house (whare)|7.0|carved gable front, porch, door and window, thatched roof
*storehouse_pataka|buildings|Raised storehouse (pataka)|4.0|carved house on legs, notched ladder
palisade_carved|fences|Carved palisade|3.0|stakes with carved heads on the main posts, lashed rails
*gateway_carved|gates|Carved village gateway|4.5|tall figure over a low opening; wall sockets both sides
platform_lookout|buildings|Lookout platform|4.5|poles, lashed platform with rail, notched log ladder
canoe_shelter|buildings|Canoe shelter|6.0|open thatched roof on posts
""",
"first_nations": """
wall_plank_cedar|walls|Cedar plank wall|3.0|wide split boards lashed to rails, adze marks; wall sockets
wall_plank_painted|walls|Painted plank wall|3.0|a big crest-style whale across the boards; wall sockets
post_corner_cedar|posts|Cedar corner post|3.4|heavy round log, carved band near the top; the pack's corner post
door_oval_painted|doors|Oval doorway|2.4|round-edged entrance in a painted plank frame; cut
beam_fluted|roofs|Fluted roof beam|4.0|adzed flutes, carved beam end
roof_plank_section|roofs|Plank roof section|3.0|overlapping grooved boards, stones and poles holding them down, smoke hole board
*house_plank|buildings|Plank house|8.0|low gable, painted front, frontal pole over the oval door
*pole_frontal|posts|House frontal pole|7.0|three stacked figures: eagle, bear, frog; oval door hole at the foot
post_welcome|posts|Welcome figure|3.5|standing figure with arms out
smokehouse|buildings|Fish smokehouse|3.6|small plank hut on posts, racks inside; smoke socket
platform_drying|buildings|Raised cache|3.6|small log house on tall posts, ladder
bench_house|interior|House bench platform|3.0|stepped cedar platform with carved front boards
walkway_beach|docks|Beach boardwalk|3.0|planks on log piles
""",
"african": """
wall_earth_beams|walls|Earth wall with beams|3.0|smooth ochre mud, palm beam ends in two rows, rounded crest; wall sockets
wall_relief_painted|walls|Painted relief wall|3.0|raised geometric bands in white, black and red; wall sockets
post_corner_earth|posts|Earth corner pinnacle|3.2|tapering buttress with a rounded cone tip; the pack's corner post
door_studded|doors|Studded plank door|2.2|iron bosses, arched mud surround; cut arch
window_pierced|windows|Pierced earth window|1.2|triangles and diamonds as openings; cut
column_carved_palace|columns|Carved veranda post|3.0|mother and rider figures one over the other
roof_thatch_cone|roofs|Conical thatched roof|4.0|layered thatch, woven peak
roof_flat_parapet|roofs|Flat earth roof|3.0|beams, low parapet with small pinnacles, clay spout
*granary_dogon|buildings|Earth granary|4.0|square mud tower on stones, small carved door, thatched cone hat
*mosque_tower|buildings|Earth tower with beams|7.0|tapering tower, rows of palm beams, pinnacles
hut_round|buildings|Round house|4.5|mud wall with a painted band, thatched cone, low door
shelter_togu|buildings|Men's meeting shelter|5.0|low carved posts under a very thick layered millet roof
stairs_earth|stairs|Earth stairs|2.4|worn rounded steps against a side wall
fence_reed|fences|Woven reed fence|3.0|mats on poles, lashed
""",
"latin_american": """
wall_inca_stone|walls|Fitted stone wall|3.0|large many-sided stones with tight joints, slight lean; wall sockets
wall_adobe_white|walls|Whitewashed wall|3.0|white plaster, blue foot band, tile coping, a bare adobe patch; wall sockets
post_corner_stone|posts|Stone corner pier|3.1|big quoins, moulded cap; the pack's corner post
door_trapezoid|doors|Trapezoid stone doorway|2.8|double jamb, one long lintel; cut
window_grille|windows|Window with iron grille|2.0|turned iron bars standing out, wooden shutters, moulded stone frame; cut
arch_mission|arches|Arcade arch|3.6|round arch on square piers, white plaster and stone trim
balcony_carved|balconies|Carved wooden balcony|3.0|closed colonial balcony with lattice, brackets below
fountain_courtyard|garden|Courtyard fountain|3.0|eight-sided basin with painted tiles, central bowl; water sockets
*pyramid_step|buildings|Stepped pyramid|9.0|nine terraces, central stairs with serpent heads, temple on top
*bell_gable|buildings|Mission bell gable|6.0|curved outline, three arches with bronze bells
column_serpent|columns|Serpent column|3.4|feathered serpent, head at the foot
stairs_serpent|stairs|Temple stairs|3.0|steep steps, sloping side walls ending in serpent heads
roof_thatch_hut|buildings|Thatched house|5.0|oval wattle walls, high palm thatch
bridge_rope|bridges|Grass rope bridge|6.0|thick cables, woven floor, side netting, stone abutments
""",
"norse": """
wall_stave|walls|Stave wall|3.0|upright rounded staves in sill and top beams; wall sockets
wall_turf|walls|Turf wall|3.0|herringbone turf blocks on a stone foot, grass on top; wall sockets
door_carved_stave|doors|Carved stave door|2.4|interlace surround with beasts, iron ring and scroll hinges; cut
window_shutter|windows|Small shuttered window|1.0|carved frame, one shutter; cut
roof_shingle_section|roofs|Shingled roof section|3.0|pointed shingles in rows, carved bargeboard
roof_turf_section|roofs|Turf roof section|3.0|birchbark edge, grass, log that holds the turf
column_stave|columns|Tall stave column|4.0|round stave with a carved mask head and cross brace
*longhouse|buildings|Longhouse|9.0|bowed walls, turf roof, slanting side posts, carved door
*church_stave|buildings|Stave church|8.0|stacked shingled roofs, dragon heads on the gables
hearth_long|interior|Long hearth|2.6|stone-edged fire pit with ember stones and a pot frame; fire and smoke sockets
bench_wall|interior|Raised side bench|3.0|earth-filled platform with plank front, carved posts
dock_ship|docks|Timber jetty|4.0|planks on piles, mooring posts with rope
palisade_wood|fences|Palisade with walkway|3.0|pointed logs, plank walk behind; wall sockets
stone_rune_picture|monuments|Picture stone|2.6|mushroom outline, ship and riders in low relief
""",
"celtic": """
wall_dry_stone|walls|Dry stone wall|3.0|flat stones without mortar, upright coping stones; wall sockets
wall_wattle|walls|Wattle and daub wall|3.0|woven hazel with daub fallen away in places; wall sockets
post_corner_stone|posts|Standing stone corner|2.7|rough pillar with a spiral-carved face; the pack's corner post
door_plank_spiral|doors|Plank door with spiral hinges|2.2|timber frame, carved lintel; cut
window_slit_stone|windows|Stone slit window|1.4|deep splayed frame, one bar; cut
roof_thatch_cone|roofs|Roundhouse thatch|6.0|steep cone tied with ropes and stones
*roundhouse|buildings|Roundhouse|7.0|wattle wall, great thatched cone, porch
*broch|buildings|Stone broch tower|8.0|curving dry stone tower, small door
*dolmen|monuments|Dolmen|3.6|huge capstone on three uprights, mossy, carved spirals
standing_stones|monuments|Three standing stones|3.4|weathered, leaning, ogham notches
tower_round|buildings|Round tower with cone cap|9.0|slender, high door, narrow windows
causeway_crannog|docks|Lake house causeway|4.0|planks on crossed piles, woven rail
gate_hillfort|gates|Hillfort gate|4.5|timber gate tower with walkway, stone ends; wall sockets both sides
hearth_firestones|interior|Round hearth|1.6|ring of stones, spit on forked iron; fire socket
""",
}


def main():
    for c, text in T.items():
        f = ROOT / c / "types.json"
        ts = json.loads(f.read_text(encoding="utf-8")); have = {t["id"] for t in ts}; n = 0
        for line in text.strip().splitlines():
            i, cat, name, size, note = line.split("|"); hero = i[0] == "*"; i = i.lstrip("*"); s = float(size)
            if i in have: continue
            t = {"id": i, "category": "architecture/"+cat, "culture": c, "name": name,
                 "brief": f"{c.replace('_', ' ').title()}: {name[0].lower()+name[1:]}, about {s:g} m at its largest. {note[0].upper()+note[1:]}. {KIT[c]}.",
                 "max_dim_m": [round(s*.75, 2), round(s*1.35, 2)], "scale": 1, "cells": [], "hero": hero}
            ts.append(t); n += 1
            d = ROOT / c / t["category"] / i; (d / "candidates").mkdir(parents=True, exist_ok=True)
            (d / "type.json").write_text(json.dumps(t, indent=1), encoding="utf-8")
        f.write_text(json.dumps(ts, indent=1), encoding="utf-8"); print(c, "+", n, "=", len(ts))


if __name__ == "__main__": main()
