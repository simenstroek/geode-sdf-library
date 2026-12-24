"""Type lists made from the reference sheets of 24 Dec 2026 (three 8 x 8 sheets a culture: p = props, e = architectural elements, l = large architecture).

  python tools/reference_types.py [culture ...]   write <culture>/types.json and the type folders; a type that already exists keeps its folder and gets the new brief
  python tools/reference_types.py refs DIR        cut the sheets in DIR into _scratch/refs/<culture>/<sheet>.<row>.<col>.jpg
  python tools/reference_types.py left [culture]  the types that still need a new piece

One line per type: cells | id | category | name | real size in metres (largest side) | note. A * before the id marks a hero asset.
Cells left out are repeats, recolours, or dressed scenes that the listed pieces already build. RETIRED: old types that a new one replaces."""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SHEETS = {
 "roman": {"p": "rome_props", "e": "rome_architectureElements", "l": "rome_architecturelarge"},
 "art_deco": {"p": "artDecoObjects", "e": "artDecoArchitecture", "l": "artDecoArchitectureLarge"},
 "greek": {"p": "Greek Objects", "e": "Greek Architectural Elements", "l": "Greek Large Architectural Blocks"},
 "mesopotamian": {"p": "Mesopotamian Objects", "e": "Mesopotamian Architectural Elements", "l": "Mesopotamian Large Architectural Blocks"},
 "chinese": {"p": "chineseProps", "e": "chinese architectural elements", "l": "chinese architecture large"},
 "indian": {"p": "indianprops", "e": "indian architectural elements", "l": "indian architecture large"},
}
NAMES = {"roman": "Roman", "art_deco": "Art Deco (1925 to 1939)", "greek": "Ancient Greek", "mesopotamian": "Mesopotamian", "chinese": "Chinese", "indian": "Indian"}
KIT = {
 "roman": "Kit: walls 3 m long, 3 m high, .5 m thick, corner post 3.1 m; column bays 3 m from axis to axis, columns 3.6 m high and .45 m thick; warm travertine #c8b896, white marble #dcd8cf, red-brown brick #a4553a, terracotta tiles #b5603c",
 "art_deco": "Kit: walls 3 m long, 3.5 m high, .4 m thick, corner post 3.6 m; pale limestone #cfc4b0, dark granite #4a4b4c, bronze #8a6a3a, aged brass #a88545, terracotta #b5644c, green copper #7fa08c; ornament is stepped, ribbed and fanned, never red, green and gold all over",
 "greek": "Kit: walls 3 m long, 3 m high, .5 m thick, corner post 3.1 m; column bays 3 m from axis to axis, columns 4.4 m; warm white marble #d9d1c1, painted blue #4f6f9c and red #a04a38, clay tiles #b5603c, white plaster #ddd6c8, grey-tan stone #b3a283",
 "mesopotamian": "Kit: walls 3 m long, 3.2 m high, .6 m thick, corner post 3.3 m; sun-dried brick #b98a5c, fired brick #b4704a, glazed blue #2c4f93, glaze yellow #d29a3c, cream #e6dcc0, turquoise #3f9a94, alabaster #d6cdb8, bitumen #2a2724",
 "chinese": "Kit: walls 3 m long, 3 m high, .4 m thick, corner post 3.1 m; column bays 3 m from axis to axis, columns 3.4 m; red lacquer #8f2f26, ochre glaze #c98a2b, green glaze #3f7a62, grey brick #6d6f6e, grey tile #55595a, white marble #d3d0c8, brown timber #6e4630, white plaster #ddd9cf",
 "indian": "Kit: walls 3 m long, 3 m high, .5 m thick, corner post 3.1 m; column bays 3 m from axis to axis, columns 3.4 m; red sandstone #a9574a, buff sandstone #c4a27c, white marble #ddd8ce, teak #7a4a2c, brass #a8823c",
}
RETIRED = {
 "roman": "wall_corner wall_doorway wall_window",
 "art_deco": "cont_cabinet_tall cont_marble_urn door_chevron_double furn_radio_cabinet light_ceiling_dome light_table_ziggurat ramp_streamline_curve roof_setback_corner street_pylon_fin tech_mainframe_cabinet wall_ziggurat_parapet window_stepped_tower",
}
TABLE = {
"roman": """
p.1.1|amphora|props/containers|Amphora with a pointed foot|1.0|slim shoulder, two strap handles from neck to shoulder, spike foot; stands upright on its spike
p.1.2|amphora_flat|props/containers|Flat-bottomed amphora|.7|broad shoulder, foot ring, two handles
p.1.3|dolium|props/containers|Dolium storage jar|1.2|huge round belly, thick rolled rim, small lugs; hollow
p.1.4|olla_handled|props/containers|Two-handled cooking pot|.35|round, wide neck, small loop handles
p.1.5|bowl_samian|props/tableware|Red samian bowl|.25|glossy red, foot ring, a band of simple leaf relief
p.1.6|barrel_oak|props/containers|Oak barrel|.95|bulging staves, sunk head, six iron hoops
p.1.8|basket_handled|props/containers|Wicker basket with two handles|.5|
p.2.1|basket_lidded|props/containers|Coiled basket with lid|.55|loose lid
p.2.3|crate_slatted|props/containers|Slatted crate|.6|open top, corner posts
p.2.4|crate_braced|props/containers|Crate with braces and iron corners|.8|loose lid
p.2.5|cauldron_tripod|props/kitchen|Cauldron on an iron tripod|.8|copper bowl resting in a ring with three legs; stew socket
p.2.7|cauldron_hanging|props/kitchen|Hanging bronze pot|.45|round belly, bail handle, a few chain links and a hook above; water socket
p.2.8|situla_bucket|props/containers|Bronze bucket|.35|tapering, bail handle on two eyes; water socket
p.3.1|*couch_kline|props/furniture|Dining couch|2.0|scrolled head and foot ends, turned legs, mattress, bolster
p.3.2|sella_curulis|props/furniture|Curule folding chair|.7|two crossed S-curved pairs of legs with a pivot, slung leather seat
p.3.3|bench_marble|props/furniture|Marble bench|1.4|slab on two scrolled lion-foot supports
p.3.4|bench_wood|props/furniture|Wooden bench|1.4|two splayed board legs, a wedged stretcher
p.3.5|*table_tripod_lion|props/furniture|Bronze tripod table|.8|three legs that end in lion heads above and paws below
p.3.6|table_mensa|props/furniture|Round marble table on one leg|1.0|marble top, turned post, three curved feet
p.3.7|table_trestle|props/furniture|Oak work table|1.5|four legs, H stretcher
p.3.8|stall_market|props/market|Market stall|2.4|counter, two back posts with a pole; finish it with a striped cloth awning on front posts
p.4.1|lucerna|props/lighting|Oil lamp|.12|round body with fill hole, one spout with a wick hole facing up, ring handle; flame socket, contents oil
p.4.2|lamp_hanging|props/lighting|Hanging bronze lamp|.5|round body with three spouts, lid, three chains to a ring; mount ceiling; flame sockets
p.4.3|candelabrum|props/lighting|Bronze candelabrum|1.2|turned shaft on three paws, five cups on curved arms, no candles
p.4.4|brazier_stand|props/lighting|Fire bowl on a folding stand|1.2|bowl of coals on crossed iron rods; Coal and Embers layers, fire socket
p.4.5|brazier_coal|props/lighting|Bronze brazier|.7|wide bowl of coals, ring handles, three broad legs; fire socket
p.4.6|torch_bracket|props/lighting|Wall torch in an iron cage|.7|wall plate, arm, angled wooden torch; fire socket
p.4.7|lantern_bronze|props/lighting|Bronze lantern|.4|four horn panes in a frame, pyramid cap, ring, small door
p.4.8|lampstand_clay|props/lighting|Clay lamp stand|.35|turned foot with a dish on top; bare, no lamp
p.5.1|scroll_open|props/writing|Open scroll|.4|one sheet between two turned rods, partly rolled
p.5.1|scroll_rolled|props/writing|Rolled scroll|.35|one tight roll on a rod with knobs, a tied cord and a small tag
p.5.2|capsa_scrolls|props/writing|Scroll case|.4|leather cylinder, lid, shoulder strap; loose lid
p.5.3|tablet_wax|props/writing|Wax tablet|.22|two hinged leaves, dark wax field; no stylus
p.5.3|stylus_bronze|props/writing|Bronze stylus|.15|point at one end, flat spatula at the other
p.5.4|strigil|props/bath|Strigil|.28|one curved scraper with a hollow blade and a loop handle
p.5.4|aryballos|props/bath|Oil flask on a cord|.15|round bronze flask, stirrup handle
p.5.5|bottle_glass_square|props/containers|Square glass bottle|.25|blue-green, short neck, thick lip
p.5.5|bottle_glass_round|props/containers|Round glass bottle|.2|blue-green ball, slim neck
p.5.6|jug_glass|props/tableware|Glass jug|.3|round body, trefoil lip, high handle
p.5.7|balance_scales|props/market|Hanging balance|.4|beam with pointer, two pans on chains, ring; hung on a small stand so that it stands by itself
p.5.8|sundial|props/town|Marble sundial|.6|round plate with hour lines, bronze gnomon
p.6.1|*sarcophagus|props/tombs|Marble sarcophagus|2.2|gabled lid with corner horns, figures in deep relief between end pilasters; the lid is a part
p.6.2|urn|props/containers|Marble ash urn|.5|two handles, domed lid with a knob; loose lid
p.6.3|*stele_relief|props/tombs|Grave stele with two figures|1.6|arched pediment with a wreath, framed niche, base
p.6.5|stele_plain|props/tombs|Plain round-topped gravestone|1.2|weathered, on a block; inscription as a few sunk lines
p.6.6|*altar|props/town|Marble altar|1.3|two bolsters on top, relief panel with a garland on the front, moulded base
p.6.7|lararium|props/religious|House shrine|1.3|pediment on two columns, arched niche, base
p.6.8,e.2.8|plinth_statue|architecture/temple|Statue plinth|1.3|recessed panels, moulded cap and base
p.7.1|cart_two_wheel|props/transport|Two-wheeled cart|2.6|plank box with stakes, spoked wheels with iron tyres, two shafts; wheels are parts
p.7.2|*chariot|props/transport|Racing chariot|2.4|curved wicker and wood front, rail, spoked wheels, pole; wheels are parts
p.7.3|cart_wheel|props/transport|Spoked cart wheel|1.1|ten spokes, bronze hub, iron tyre
p.7.4|handcart|props/transport|Handcart|1.6|small box, two wheels, two legs, handles; wheels are parts
p.7.5|yoke_ox|props/farm|Ox yoke|1.3|carved beam with two rope bows and an iron ring
p.7.6|quern_rotary|props/kitchen|Rotary hand mill|.5|two stones in a trough, wooden handle; upper stone is a part
p.7.7|sickle|props/tools|Sickle|.45|
p.7.7|dolabra|props/tools|Pick axe (dolabra)|.7|axe blade one side, pick the other
p.7.7|spade_iron|props/tools|Iron-shod spade|1.1|
p.7.8|fish_trap|props/harbour|Wicker fish trap|.8|bulging cage of bars and hoops, funnel mouth
p.8.1|*scutum|props/arms|Legionary shield|1.05|curved red board, bronze edge, boss, golden wings and thunderbolts in relief
p.8.2|gladius|props/arms|Gladius in its sheath|.7|bronze fittings, bone grip, wooden ball pommel; the sword is a loose part
p.8.3|pugio|props/arms|Dagger|.35|waisted blade with a midrib, bare
p.8.4|*helmet_galea|props/arms|Legionary helmet|.35|bowl with brow ridge, neck guard, hinged cheek pieces
p.8.5|*helmet_centurion|props/arms|Centurion helmet|.45|sideways crest of bristles, embossed bowl, cheek pieces
p.8.6|wreath_laurel|props/decor|Golden laurel wreath|.3|two branches of thick leaves on a small stand
p.8.7|patera|props/religious|Bronze offering bowl|.3|two loop handles, boss in the middle
p.8.8|brazier|props/lighting|Tripod brazier|.9|shallow dish on three legs with hoofs, ring brace, ring handles
|krater|props/containers|Krater|.7|wide-mouthed wine bowl on a foot, two handles low on the belly; black with a red band of leaves
|chest_arca|props/furniture|Strongbox (arca)|1.0|wooden chest plated with bronze bands and round studs, big lock plate; the lid is a part
|puteal|props/town|Carved well head|1.0|marble drum with garlands, rope grooves in the rim; hollow, water socket deep inside
|millstone_mola|props/town|Hourglass donkey mill|1.6|lava hourglass over a cone on a round table, wooden beam frame; hourglass is a part
|chariot_wheel|props/transport|Light chariot wheel|.8|six slim spokes, thin rim, bronze hub cap
|columbarium_niche|props/tombs|Columbarium wall|3.0|three rows of arched empty niches with name plates; no pots; wall sockets
|mausoleum_drum|architecture/buildings|Round mausoleum|9.0|drum on a square base, frieze with ox skulls, cone roof, small door
e.1.1|tuscan_capital|architecture/orders|Tuscan capital|.7|square abacus, round echinus, necking; short plain shaft below
e.1.2|doric_capital|architecture/orders|Doric capital|.8|egg-and-dart echinus, rosettes in the necking, short fluted shaft
e.1.3|*ionic_capital|architecture/orders|Ionic capital|.9|two scrolls with clear spirals front and back, bolsters at the sides, egg-and-dart between; short fluted shaft
e.1.4|*ionic_capital_diagonal|architecture/orders|Four-sided Ionic capital|.9|scrolls on the diagonals
e.1.5|*corinthian_capital|architecture/orders|Corinthian capital|1.1|two rows of eight curling acanthus leaves around a bell, corner volutes, curved abacus with a flower
e.1.6|*composite_capital|architecture/orders|Composite capital|1.1|acanthus below, full Ionic scrolls and egg-and-dart above
e.2.1|column_base|architecture/orders|Attic column base|.9|two rolls and a hollow, start of a fluted shaft
e.2.2|column_base_square|architecture/orders|Column base on a square plinth|1.0|start of a plain shaft
e.2.3|column_shaft_fluted|architecture/orders|Fluted column shaft|2.8|24 flutes, slight swelling; ends flat to take the pack's base and capital
e.2.4|column_shaft_plain|architecture/orders|Plain column shaft|2.8|travertine, two drum joints, slight swelling
|doric_column|architecture/orders|Tuscan column, complete|3.6|base, plain shaft with swelling, capital
e.2.5|column_pier|architecture/orders|Square pier|3.6|the reference is cut short: full height, moulded base and cap
e.2.6,e.2.7|pilaster|architecture/orders|Fluted pilaster|3.6|shallow, back flat for a wall; mount wall
e.8.2|pier_brick|architecture/orders|Brick pier|3.1|courses laid in bond, stone cap; the pack's corner post: post socket, .85 square
e.3.1|entablature_doric|architecture/entablature|Doric entablature|3.0|triglyphs and plain metopes, guttae, cornice; repeats every 3 m
e.3.2|entablature|architecture/orders|Ionic entablature|3.0|three-stepped architrave, plain frieze, dentils, cornice; repeats every 3 m
l.8.7|entablature_corner|architecture/entablature|Entablature corner|1.6|the Ionic entablature turning an outer corner, garland on the frieze
e.3.3|cornice_dentil|architecture/entablature|Dentil cornice|3.0|
e.3.4|cornice_bracketed|architecture/entablature|Bracketed cornice|3.0|scroll brackets with a leaf, coffers with a rosette between
e.3.5|frieze_egg_dart|architecture/entablature|Egg-and-dart moulding|1.5|
e.3.6|frieze_guilloche|architecture/entablature|Guilloche band|1.5|two strands that really pass over and under
e.3.7|frieze_anthemion|architecture/entablature|Palmette frieze|1.5|palmettes and lotus in turn, joined by scrolls
e.5.7|frieze_garland|architecture/entablature|Garland relief block|1.5|hanging garland of leaves and fruit with ribbons, moulded frame
e.3.8|acroterion_corner|architecture/roofs|Corner ornament of a gable|1.0|standing palmette on the corner of the raking cornice
e.4.1,l.3.5|*pediment|architecture/temple|Pediment|9.0|for three bays of 3 m; raking cornices meet at the top, a few figures in deep relief, three standing palmettes
e.4.2|ceiling_coffer|architecture/temple|Square ceiling coffer|1.5|stepped frame with egg-and-dart, rosette; mount ceiling; tiles
e.4.3|coffer_hexagonal|architecture/ceilings|Hexagonal ceiling coffer|1.5|as above, six sides; mount ceiling; tiles
e.4.4|arch_segment_stone|architecture/arches|Flat arch of stone blocks|1.8|over a door or window
e.4.5|arch_segment_brick|architecture/arches|Flat arch of bricks|1.8|over a door or window
e.4.6|keystone_carved|architecture/arches|Carved keystone|.7|acanthus scroll
e.4.7|arch_single|architecture/arches|Round arch moulding|3.0|moulded half ring of wedge stones to set over an opening; ends flat on y = 0
e.4.8|semidome|architecture/arches|Half dome|4.0|concrete shell over a niche, open to the front, stone rim
e.5.1|wall_reticulate|architecture/walls|Net-pattern wall (opus reticulatum)|3.0|diamond stones in panels between brick bands
e.5.2|wall_straight|architecture/walls|Brick wall|3.0|long flat Roman bricks, one tile course band, travertine base
e.5.3|wall_rubble|architecture/walls|Rubble stone wall|3.0|
e.5.4|wall_ashlar|architecture/walls|Travertine block wall|3.0|big blocks with drafted edges, moulded base
e.5.5|*wall_niche|architecture/walls|Wall with a shell niche|3.0|half round niche with a shell head, pilasters and arch; wall sockets
e.5.6|wall_ruined|architecture/walls|Broken plastered brick wall|3.0|plaster fallen off in patches, broken top; wall sockets
|wall_battlement|architecture/walls|Battlement wall|3.0|walkway and merlons, 4 m high, .8 m thick; wall sockets
|wall_tower|architecture/buildings|Wall tower|9.0|square, two floors of slit windows, string courses, merlons, door
|wall_fresco|architecture/walls|Painted interior wall|3.0|red panels in frames, dark base, ochre band and dentil cornice; front only, plain back
l.6.6|*door_panelled|architecture/doors|Panelled double door|3.2|two leaves with six panels and bronze studs in a marble frame with side columns and a cornice; opening with cut; leaves are parts
e.5.6|window_brick_arch|architecture/windows|Window with a brick arch|1.4|stone sill and frame, flat brick arch, an iron grille; opening with cut
|doorway_arch_stone|architecture/doors|Arched stone doorway|2.6|wedge stones with a big keystone, imposts, threshold; opening with cut arch
e.5.8|column_broken|architecture/ruins|Broken column|1.8|snapped fluted shaft on its base, a fallen drum resting against it
e.6.3|fountain_bowl|architecture/town|Fountain bowl|1.8|lobed bowl on a foot, small jet pipe; water socket
e.6.4,l.6.2|impluvium|architecture/town|Atrium pool (impluvium)|3.0|shallow stepped marble basin set in paving, drain; hollow, water socket
e.6.5|paving_slab|architecture/town|Basalt road paving|3.0|big fitted many-sided stones; square tile, no edge trim
l.7.5|road_section|architecture/town|Road with kerbs|4.0|cambered basalt paving between raised travertine walks, wheel ruts; repeats
e.6.6|floor_travertine|architecture/floors|Travertine floor|3.0|square tile
|floor_mosaic|architecture/floors|Mosaic floor|3.0|black and white wave border, eight-petal star in the middle: thin raised shapes, not tiny stones
e.6.7|steps_wide|architecture/temple|Wide steps with cheek walls|4.5|
e.8.8,l.1.2|*seating_wedge|architecture/amphitheatre|Curved seating wedge|8.0|six curved rows, one stair down the middle, back wall with a walkway; edges on radii so that wedges make a ring
e.7.1|tile_tegula|architecture/roofs|Flat roof tile (tegula)|.6|raised side edges
e.7.2|tile_imbrex|architecture/roofs|Half round roof tile (imbrex)|.6|tapering
e.7.3|roof_tegula|architecture/roofs|Tiled roof section|3.0|slope of 25 degrees, rows of flat and half round tiles, eave with antefixes; repeats sideways
|roof_ridge|architecture/roofs|Roof ridge section|3.0|both slopes meeting under ridge tiles, fits roof_tegula
e.7.4|antefix_palmette|architecture/roofs|Palmette antefix|.4|terracotta
e.7.5|antefix_rosette|architecture/roofs|Rosette antefix|.4|pointed arch outline
e.7.6|*lion_head_marble|architecture/carvings|Lion head relief|.8|deep mane, open mouth, on a square block; mount wall
e.7.7|*spout_lion|architecture/carvings|Terracotta lion spout|.7|head on a plaque, open channel out of the mouth; water socket; mount wall
e.7.8|finial_stone|architecture/roofs|Pine-cone finial|.9|smooth egg on a stepped foot
e.8.1|hypocaust_pillar|architecture/baths|Hypocaust pillar|.8|stack of round bricks between square ones
l.5.2|hypocaust_floor|architecture/baths|Raised bath floor|3.0|rows of brick pillars carrying a thick floor, a corner broken off to show them
e.8.3|tile_bipedalis|architecture/floors|Large square floor brick|.6|
e.8.4|flue_tile|architecture/baths|Hollow flue tile|.4|box open at both ends, keyed sides
e.8.5,l.5.3|plunge_pool|architecture/baths|Plunge pool|4.0|marble basin with steps down into it on one side; hollow, water socket
e.8.7|balustrade|architecture/orders|Marble balustrade|2.0|five vase balusters between two posts
l.1.1|*arcade_bay|architecture/amphitheatre|Amphitheatre facade bay|12.0|one bay of the Colosseum's wall: two arched storeys with half columns, Doric then Ionic, attic with a window; repeats sideways every 6 m, square ends
l.1.3|vomitorium|architecture/amphitheatre|Vaulted entrance passage|5.0|tunnel through the seating with ramped side walls
l.1.4|arena_gate|architecture/amphitheatre|Arena gate|4.0|arched stone front with an iron lattice gate; the gate slides up as a part
l.1.6|obelisk_spina|architecture/monuments|Obelisk|8.0|red granite, stepped base, gilt tip; no glyphs
l.1.7|*stage_front|architecture/theatre|Stage front bay|8.0|two storeys of columns around a tall door niche; repeats sideways
l.2.1|*arch_triumphal|architecture/arches|Triumphal arch|10.0|one passage, four engaged columns, reliefs of winged victories, attic with a blank panel
l.2.2|*arch_triumphal_triple|architecture/arches|Triumphal arch with three passages|14.0|
l.2.3|*city_gate|architecture/town|City gate with round towers|14.0|two arches between two brick drum towers, merlons
l.2.6,l.2.7,e.6.1|aqueduct_arch_tier|architecture/arches|Aqueduct bay, two tiers|10.0|one big arch below, three small ones above, water channel on top; repeats sideways
l.2.8|arch_bridge|architecture/arches|Stone bridge span|8.0|one arch, cutwaters, parapets, slight hump; repeats at its ends
l.3.1|podium|architecture/temple|Temple podium with steps|9.0|moulded base and cap, front stairs between cheek walls
l.3.2,l.3.3|*temple_rectangular|architecture/buildings|Temple|14.0|podium, six columns in front, cella with a door, tiled roof, pediment
l.3.4|*temple_round|architecture/buildings|Round temple|10.0|ring of columns, cella, tiled ring roof with a dome
l.3.6,l.4.1|*basilica_apse|architecture/temple|Apse|7.0|half round niche with a coffered half dome and marble floor, brick outside
l.3.7,l.3.8|altar_platform|architecture/temple|Altar on a stepped platform|6.0|balustrades round it, steps in front
l.4.2|arcade_two_storey|architecture/orders|Arcade with a window storey|8.0|columns carrying round arches, clerestory windows above; repeats every 3 m, three bays
l.4.3,l.4.4|*dome_oculus|architecture/arches|Coffered dome with an oculus|10.0|coffers inside too, stepped rings outside
l.4.5|vault_barrel|architecture/arches|Barrel vault bay|5.0|brick and concrete, coffered inside, on side walls; repeats lengthwise
l.4.6|vault_groin|architecture/arches|Groin vault bay|6.0|two crossing vaults on four piers; repeats both ways
l.4.7|*basilica|architecture/buildings|Basilica|14.0|high nave, lower aisles, arched windows, three doors
e.6.8,l.4.8|*exedra_wall|architecture/temple|Curved wall with statue niches|7.0|half round, columns between five niches
l.5.1|caldarium_apse|architecture/baths|Bath hall apse|8.0|brick, big half round window with bronze bars above three tall ones
l.5.4|*fountain_grand|architecture/town|Wall fountain with statues|7.0|arched niche with a goddess, two side niches, bowls and a round basin; water sockets
l.5.5|fountain_trough|architecture/town|Street fountain|3.0|stone trough, post with a lion mask; water sockets
l.5.8|latrine_bench|architecture/baths|Latrine bench|3.0|stone seat with keyhole openings, gutter in the floor; against a wall
l.5.7,l.6.3|peristyle_corner|architecture/town|Colonnade corner|4.0|three columns, tiled lean-to roof turning an inner corner; fits portico_bay
l.8.3,l.8.5|portico_bay|architecture/town|Portico bay with tiled roof|4.0|two columns, beam, lean-to tiles; repeats every 3 m
l.8.1,l.8.2|peristyle_bay|architecture/town|Colonnade bay with balustrade|4.4|two columns, entablature, low balusters; repeats every 3 m
l.8.4|temple_bay|architecture/temple|Doric temple bay|4.6|two fluted columns on steps, Doric entablature; repeats every 3 m
l.8.6|arch_gate|architecture/arches|Brick gate arch with columns|5.0|engaged marble columns and entablature
|fountain_basin|architecture/town|Round tiered fountain|4.0|wide round basin, stem with a dish; water sockets
|nymphaeum_niche|architecture/town|Mosaic fountain niche|3.0|small garden niche with a pediment, blue half dome, steps for water; water socket
l.6.1|insula_wall|architecture/town|Apartment front, one bay|9.0|shop opening below, two storeys of windows, a balcony; repeats sideways every 4 m
l.6.7|*insula|architecture/buildings|Corner apartment house|13.0|four storeys, shops with awnings, balconies, tiled roof
l.6.4|shopfront|architecture/town|Shop front (taberna)|4.5|counter with sunk jars, wide opening, mezzanine window with a rail
l.6.8|tunnel_vault|architecture/town|Vaulted tunnel|6.0|stone barrel tunnel with two light shafts; repeats lengthwise
l.7.1|*monument_column|architecture/temple|Spiral relief column|12.0|a broad band winding up the shaft with a few simple figures, square pedestal, bronze statue on top
l.7.2|column_rostral|architecture/monuments|Column with ship prows|9.0|bronze rams in pairs, an eagle on top
l.7.3|*statue_equestrian|props/statues|Bronze rider on a plinth|5.0|emperor with a raised hand on a walking horse; bronze patina
l.7.4|milestone|architecture/town|Milestone|1.8|round pillar on a block, sunk frame with a few lines
l.7.6|drain_arch|architecture/town|Arched drain with a grille|3.0|
l.7.7|warehouse|architecture/buildings|Warehouse (horreum)|11.0|brick, three loading arches, small high windows, tiled roof
l.7.8|*market_rotunda|architecture/buildings|Round market hall|10.0|ring of columns, two tiled cone roofs, one above the other
l.8.8|pedestal_column|architecture/orders|Column pedestal|1.2|square moulded block that carries a column base
""",
"art_deco": """
p.1.1|clock_sunburst|props/decor|Sunburst wall clock|.7|gilt rays of three lengths; mount wall
p.1.2|lamp_table_tiffany|props/lighting|Table lamp with a panelled shade|.55|stepped fan-shaped bronze foot, eight-panel glass shade
p.1.3|*chandelier_bowl|props/lighting|Hanging glass bowl lamp|1.0|scalloped petals of frosted glass on three rods; mount ceiling
p.1.4,p.1.8|light_wall_sconce_fan|props/lighting|Fan wall sconce|.45|five stepped glass blades in bronze edges; mount wall
p.1.5|lamp_banker|props/lighting|Brass desk lamp|.4|half round shade on two jointed arms, stepped foot
p.1.6|light_floor_torchiere|props/lighting|Floor lamp with a glass dish|1.8|fluted glass column in brass, pleated dish on top
p.1.7|lantern_hexagon|props/lighting|Six-sided lantern|.45|polished steel, glass sides, ring, empty; a door as a part
p.2.1|bar_cart|props/furniture|Brass bar cart|.9|two glass trays, raised handles, four castors; wheels are parts
p.2.2|decanter_cut|props/tableware|Cut-glass decanter|.28|square body with cut fans, faceted stopper as a loose part
p.2.3|shaker_cocktail|props/tableware|Cocktail shaker|.25|eight-sided tapering steel, cap as a loose part
p.2.4|ashtray_octagon|props/tableware|Brass ashtray|.18|
p.2.5|bucket_ice|props/tableware|Ice bucket|.24|fluted, two ring handles
p.2.6,p.7.6|tray_serving|props/tableware|Serving tray|.5|rounded corners, two bar handles
p.2.7|stand_cake|props/tableware|Two-tier cake stand|.35|
p.2.8|teapot_faceted|props/tableware|Faceted silver teapot|.25|black handle and knob; loose lid
p.3.1|tech_deco_telephone|props/tech|Black dial telephone|.25|handset on a cradle, dial with ten holes, thick cord; handset is a loose part
p.3.2|*radio_cathedral|props/tech|Arched wooden radio|.45|stepped arch, carved grille over cloth, dial, three knobs
p.7.2|tech_streamline_radio|props/tech|Portable radio with a handle|.32|rounded brown case, slotted speaker, round dial
p.3.3|box_cigarette|props/containers|Black lacquer case|.2|gold bands across one corner; hinged lid as a part
p.3.4|inkstand_marble|props/writing|Marble desk set with two inkwells|.35|glass wells with brass caps, an empty pen holder
p.3.5|magnifier_jade|props/writing|Magnifier with a green handle|.25|
p.3.6,p.4.8|tech_deco_clock_mantel|props/tech|Mantel clock|.3|round-topped brass case between stepped side fins
p.3.7|calendar_desk|props/writing|Desk calendar|.25|blank leaves on rings in a frame; no writing
p.3.8|tray_letter|props/writing|Brass letter tray|.33|
p.4.1|mirror_dressing|props/decor|Dressing-table mirror|.5|pointed glass between stepped fins
p.4.2|perfume_atomizer|props/decor|Perfume bottle with a bulb|.15|faceted glass ball, brass neck, netted rubber bulb
p.4.3|frame_photo|props/decor|Fretwork picture frame|.25|empty, with a strut behind
p.4.4|*bookend_antelope|props/decor|Antelope bookend|.35|one bronze antelope lying against a stepped slab
p.4.5|cont_jewel_casket|props/containers|Marble jewel box|.3|black, brass corners, lock plate, green plaque; hinged lid as a part
p.4.6|compact_powder|props/decor|Powder compact, open|.08|mirror in the lid; hinged lid as a part
p.4.7|mirror_hand|props/decor|Silver hand mirror|.28|
p.5.1|candelabrum_stepped|props/lighting|Five-arm candelabrum|.4|stepped square arms, no candles; flame sockets left out
p.5.2|stand_fire_irons|props/interior|Stand for fire irons|.7|bare: base, post and hooks
p.5.2|poker_deco|props/interior|Fire poker|.7|stepped brass handle
p.5.2|tongs_hearth_deco|props/interior|Fire tongs|.7|
p.5.2|shovel_hearth_deco|props/interior|Hearth shovel|.7|
p.5.2|brush_hearth_deco|props/interior|Hearth brush|.7|
p.5.3|handle_lever|props/hardware|Door lever on a plate|.25|stepped plate, keyhole; mount wall
p.5.4|knob_plate|props/hardware|Door knob on a stepped plate|.25|mount wall
p.5.5|tech_elevator_dial|props/tech|Lift floor dial|.9|half round, pointer over a fan; plain ticks instead of numbers; mount wall
p.5.6|doorbell_grille|props/hardware|Speaker grille with a bell button|.25|mount wall
p.5.7|stand_umbrella|props/furniture|Umbrella stand|.6|bent brass bands, a drip tray; empty
p.5.7|umbrella_closed|props/decor|Closed umbrella|.9|black silk rolled round the shaft, stepped handle
p.5.8|andiron|props/interior|Fire dog|.45|one: stepped upright in front, iron bar behind on a foot
p.6.1|furn_club_armchair|props/furniture|Leather club chair|.9|rolled arms with nail heads, loose cushion, worn deep seat
p.6.2|*armchair_shell|props/furniture|Velvet shell chair|.85|seven upright lobes, tapered brass-tipped legs
|furn_deco_sofa|props/furniture|Streamlined sofa|2.1|stepped rounded arms in walnut, three cushions
p.6.3|sideboard_walnut|props/furniture|Walnut sideboard|1.2|two drawers over two doors, brass pulls; doors and drawers are parts
|furn_cocktail_bar|props/furniture|Curved cocktail bar|2.4|walnut ribs, black top, chrome bands and foot rail
|furn_vanity_dresser|props/furniture|Dressing table with a round mirror|1.5|two low drawer blocks, big round mirror; drawers are parts
|furn_streamline_bench|props/furniture|Lobby bench|1.7|tufted leather between two curved bronze ends
p.6.4|table_pedestal_fluted|props/furniture|Fluted marble table|.9|
p.6.5|table_side_stepped|props/furniture|Side table with fan legs|.6|two black shelves
p.6.6|table_round_brass|props/furniture|Round black-topped table|.7|four black legs, crossed stretcher
p.6.7|screen_deco|props/furniture|Folding screen with stepped corners|1.7|four panels in a zigzag; each panel a part on hinges is not needed: one piece
p.6.8|ottoman_pattern|props/furniture|Padded footstool|.6|fan lines quilted into the cover
p.7.1|*tech_gramophone_console|props/tech|Horn gramophone|.7|eight-lobed brass horn, wooden box, turntable, crank; crank is a part
p.7.3|opera_glasses|props/tech|Opera glasses|.13|
p.7.4|trophy_cup|props/decor|Bronze trophy cup|.35|angular handles, eight-sided foot
p.7.5|*statue_greyhound|props/statues|Seated bronze greyhound|.6|
p.8.3|*statue_dancer|props/statues|Bronze dancer|.6|on one leg, arms out, short pleated dress, round base
p.7.7|cards_box|props/games|Pack of playing cards|.1|closed card box with a stepped border and a plain diamond pattern
p.7.8|bookrack|props/furniture|Small book rack|.45|
p.8.4|mirror_sunburst|props/decor|Sunburst mirror|.8|many thin rays in two layers; mount wall
p.8.6|vase_glass_fluted|props/decor|Fluted glass vase|.3|
p.8.7|bowl_marble|props/decor|Black marble bowl|.3|brass rim and foot
p.8.8|knocker_door|props/hardware|Stepped door knocker|.2|the swinging bail is a part; mount wall
|cont_deco_trunk|props/containers|Wardrobe trunk|1.1|brass corners, wooden ribs, clasps; lid is a part
|cont_hat_box_stack|props/containers|Hat box|.8|one; ribbon handle, stepped bands; loose lid
|cont_safe_deposit|props/containers|Bank safe|1.6|thick stepped door, spoked wheel, dial; door is a part on a hinge
|street_litter_pedestal|props/street|Litter bin|1.0|fluted cast iron, bronze flap
|street_clock_column|props/street|Street clock on a post|4.0|four faces in a stepped bronze head, fluted post
|light_lamp_post|props/lighting|Street lamp|4.5|fluted post, two stepped glass lanterns
|util_letterbox_pillar|props/street|Post box|1.7|bronze, stepped top, slot, small door as a part
|util_ornate_radiator|props/interior|Radiator with a fan grille|1.0|
e.1.1|parapet_stepped|architecture/roofs|Stepped parapet block|2.4|vertical ribs climbing to the middle; repeats sideways
e.1.2|*roof_spire_finial|architecture/roofs|Setback spire|6.0|weathered copper tiers with bronze fins and a needle
e.1.3|fanlight_sunburst_stone|architecture/windows|Stone fanlight with gilt rays|1.8|blind: a relief to set over a door; mount wall
e.1.4,e.7.1|panel_eagle|architecture/reliefs|Bronze eagle panel|1.4|spread wings in stepped feathers; mount wall
e.1.5|*bracket_eagle|architecture/carvings|Eagle bracket|1.3|stone and bronze, wings folded back along the wall; mount wall
e.7.2|*statue_eagle_stone|architecture/carvings|Standing stone eagle|1.6|half open wings, straight cut feathers
e.1.6|parapet_corner|architecture/roofs|Stepped parapet corner|1.6|fits parapet_stepped
e.1.7|finial_bud|architecture/roofs|Fluted bud finial|1.0|
e.1.8|cresting_bronze|architecture/roofs|Bronze roof cresting|1.6|zigzags rising to a ribbed middle; repeats sideways
e.2.1|frieze_chevron|architecture/walls|Zigzag frieze|1.6|repeats
e.2.2,e.2.8|cornice_zigzag|architecture/walls|Cornice with a bronze zigzag|3.0|repeats
e.2.3|frieze_wave|architecture/walls|Wave scroll frieze|1.6|repeats
e.2.6|wall_frieze_panel|architecture/walls|Terracotta leaf frieze|1.6|stylised leaves in arches; repeats
e.8.7|frieze_fan|architecture/walls|Fan and arc frieze|1.6|repeats
e.2.4|post_corner_fluted|architecture/posts|Fluted stone corner pier|3.6|the pack's corner post: post socket, .85 square, moulded cap, dark granite foot
e.2.5|cornice_stepped_corner|architecture/walls|Stepped cornice corner|1.2|
e.2.7|lintel_stepped|architecture/doors|Stepped lintel|2.4|to set over an opening
e.3.1|pilaster_gilt|architecture/orders|Square fluted pillar with gilt leaves|3.4|
e.3.2|capital_lotus|architecture/orders|Lotus capital|.9|
e.3.3,e.3.4|util_stepped_column_base|architecture/orders|Fluted column, complete|3.4|round, stepped base and lotus-free plain cap
e.3.5,e.3.8|*capital_bronze_scroll|architecture/orders|Bronze capital with scrolls|.9|angular fern leaves
e.3.6|column_octagon|architecture/orders|Eight-sided granite column|3.4|
e.3.7|arch_wedge_stones|architecture/arches|Stepped wedge-stone arch|2.6|to set over an opening
e.4.1,e.4.6|doorway_stone_deco|architecture/doors|Stone doorway with a stepped surround|2.8|opening with cut
e.4.2|*door_bronze_grille|architecture/doors|Bronze double door|2.8|broken-line grille over glass; leaves are parts; cut
e.4.3|*door_lift_sunburst|architecture/doors|Lift doors with a sunburst|2.6|two sliding leaves as parts, dial above; cut
e.4.4|doorway_arch_deco|architecture/doors|Arched stone doorway|2.8|opening with cut arch
e.4.5|*door_revolving_frame|architecture/doors|Revolving door|2.6|four glass wings on a spindle as one spinning part, round bronze drum; cut rect
e.4.7,e.5.1|window_fan_leaded|architecture/windows|Half round leaded window|1.8|gold and white glass in a fan; cut arch
e.5.2,e.5.7|grille_iron_deco|architecture/windows|Wrought-iron grille|1.6|for a window; mount opening with cut rect
e.5.4|window_octagon|architecture/windows|Eight-sided window|1.4|petal bars; cut circle hidden behind the frame
e.5.6|window_arched_sash|architecture/windows|Arched sash window|2.2|ribbed stone surround; lower sash slides as a part; cut arch
e.5.8,e.8.5|util_bronze_vent_grille|architecture/utilities|Bronze vent grille|.8|stepped star pattern; mount wall
e.6.1|balcony_stepped_bay|architecture/stairs_balconies|Balcony|2.4|stone slab, iron rail with lozenges, two brackets; mount wall
e.6.2|awning_striped|architecture/street|Shop awning|2.6|scalloped canvas on two iron brackets; mount wall
e.6.3,e.6.6|railing_chevron|architecture/stairs_balconies|Bronze railing|2.0|zigzag bars on a stone kerb; repeats
e.6.4|gate_lift_folding|architecture/doors|Folding lift gate|2.2|crossing lattice bars; one sliding part; cut rect
e.6.5|shelf_bracketed|architecture/interior|Bronze shelf on brackets|1.2|mount wall
e.6.8|lantern_bracket_deco|props/lighting|Street lantern on a bracket|1.0|mount wall
e.8.4|sconce_tube|props/lighting|Tall glass wall light|.7|frosted tube in stepped bronze caps; mount wall
e.7.3|panel_flowers|architecture/reliefs|Flower relief panel|1.0|
e.7.4|rosette_sunflower|architecture/reliefs|Terracotta sunflower|.9|mount wall
e.7.5|panel_speed|architecture/reliefs|Bronze speed panel|1.4|a streaking bird and speed lines
e.7.6|plaque_diamond|architecture/reliefs|Nested diamond plaque|1.0|
e.7.7|*panel_antelope|architecture/reliefs|Leaping antelope relief|1.0|
e.8.1|street_tiered_fountain|architecture/street|Three-tier fountain|3.6|wide low basin, water sockets
e.8.2|floor_star|architecture/floors|Star floor in marble and brass|3.0|square tile; each stone colour a layer
e.8.6|block_granite_carved|architecture/walls|Carved granite cornerstone|1.0|
e.8.8,l.8.5|*fountain_wall_deco|architecture/street|Wall fountain|2.6|stepped back, spout mask, two basins; water sockets
l.5.8|wall_marble_lobby|architecture/walls|Limestone block wall|3.0|dark granite foot; wall sockets
l.5.7|wall_chevron_cladding|architecture/walls|Terracotta panel wall|3.0|geometric relief; wall sockets
l.7.5|wall_sunburst_relief|architecture/walls|Garden wall with blind windows|3.0|frieze and three narrow niches; wall sockets
|wall_fluted_pilaster|architecture/walls|Fluted stone wall|3.0|ribbed panels between flat bands; wall sockets
l.5.1|*facade_bay|architecture/walls|Office front, one bay|14.0|shop floor, three storeys of windows between ribbed piers, zigzag spandrels, stepped top; repeats sideways every 4 m
l.5.4|facade_factory_bay|architecture/walls|Factory front, one bay|13.0|steel-framed windows, terracotta spandrels; repeats sideways every 5 m
l.5.6|bay_window|architecture/windows|Bronze bay window, two storeys|5.0|on a flat back; mount wall
l.5.2,l.8.8|*building_corner|architecture/buildings|Corner building|14.0|cut corner with the door, shop windows, three storeys
l.1.2,l.1.3|*skyscraper|architecture/buildings|Setback skyscraper|60|complete tower from street to spire: base, shaft with ribs, three setbacks, crown; modelled life size
l.1.1|*clock_tower|architecture/buildings|Clock tower|30|complete, four clock faces, stepped roof
l.1.8|roof_stepped_crown|architecture/roofs|Tower crown with terracotta ribs|10.0|to set on a tower; flat underside
l.1.5|tech_radio_tower_base|architecture/roofs|Radio mast on a stepped base|14.0|lattice mast, ball on top
l.1.6|water_tower|architecture/utilities|Wooden water tank on a steel frame|12.0|cone lid, hoops, ladder
l.2.1|*house_streamline|architecture/buildings|Streamlined corner house|13.0|rounded glass-block corner, flat roof, tall fin
l.2.2|bungalow_deco|architecture/buildings|Bungalow with a porch|12.0|
l.2.3|street_newsstand_kiosk|architecture/street|Market kiosk with an awning|3.2|empty counter
l.2.4|kiosk_news|architecture/street|Six-sided news kiosk|3.4|dome of copper and glass, hinged counter flap; empty racks
l.2.5|phone_booth|architecture/street|Telephone box|2.4|bronze and glass; door is a part
l.2.6|bandstand|architecture/buildings|Bandstand|7.0|eight sides, tiered roof
l.2.7|*diner|architecture/buildings|Streamlined diner|14.0|rounded steel and glass car, red bands, door
l.2.8|street_ticket_booth|architecture/street|Ticket booth|2.8|glass on three sides, counter with a slot
l.3.1|stairs_grand_deco|architecture/stairs_balconies|Grand stair with bronze rails|4.5|
l.3.2|*stairs_curved_lobby|architecture/stairs_balconies|Curved stair with a stone rail|5.0|half turn round a drum
l.3.3|fire_escape|architecture/stairs_balconies|Iron fire escape, one storey|4.0|landing and flight; repeats upward; mount wall
l.3.4|stairs_spiral_bronze|architecture/stairs_balconies|Spiral stair|4.2|
l.3.5|steps_granite|architecture/stairs_balconies|Granite steps with side blocks|3.0|
l.3.6,l.7.2|walkway_mezzanine_bridge|architecture/bridges|Bronze footbridge|6.0|lattice rails, arched braces; repeats at its ends
l.7.3|skybridge|architecture/bridges|Closed bridge between buildings|10.0|glass roof, arched windows
l.7.6|bridge_stone_deco|architecture/bridges|Stone bridge with an arch|9.0|
l.4.1|stairs_ziggurat_plinth|architecture/monuments|Stepped plinth|3.6|six even steps on all sides
l.4.2|roof_jade_cap_dome|architecture/roofs|Ribbed copper dome|7.0|on a low stone drum
l.4.3|skylight_barrel|architecture/roofs|Barrel skylight|5.0|bronze ribs, curved glass
l.4.4|skylight_tower|architecture/roofs|Square glass lantern|4.0|glass block sides, pyramid top
l.4.6|cooling_tower|architecture/utilities|Rooftop cooling tower|3.4|fan as a spinning part, louvres
l.4.7|tank_roof|architecture/utilities|Rooftop water tank with a walkway|4.5|
l.4.8|penthouse_stair|architecture/utilities|Rooftop stair house|4.0|
l.6.1|*entrance_arch|architecture/doors|Arched entrance with bronze doors|6.0|glazed fan over three doors, two wall lights, stone front with square ends
l.6.2|*street_cinema_marquee|architecture/street|Cinema front with a marquee|10.0|stepped tower fin, blank sign panels, glass doors
l.6.3,l.6.8|entrance_stepped|architecture/doors|Entrance in a stepped stone front|7.0|
l.6.4|arcade_deco|architecture/street|Arcade, one bay|5.0|round arch, blind windows behind; repeats every 3.5 m
l.6.5|portico_deco|architecture/buildings|Portico with fluted columns|8.0|
l.6.6|canopy_fan|architecture/street|Fan glass canopy|4.0|bronze ribs over a doorway; mount wall
l.6.7,l.7.1|street_sunburst_gate|architecture/street|Garden gate arch|5.0|lattice relief between two stepped pylons
l.7.7,l.8.7|street_station_canopy|architecture/street|Platform roof, one bay|5.0|arched green copper roof on stone piers; repeats every 4 m
l.7.8|pier_viaduct|architecture/bridges|Fluted viaduct pier|6.0|with a length of deck; repeats every 6 m
l.8.2|shed_louvred|architecture/utilities|Bronze louvred enclosure|3.0|curved copper roof, three doors
|door_vault_round|architecture/doors|Round bank vault door|3.0|thick stepped steel plug with bolts and a wheel; the door is a part on its hinge; cut circle
|window_porthole_liner|architecture/windows|Porthole window|1.2|chrome ring with bolts; cut circle
|street_statue_plinth|architecture/monuments|Fluted statue plinth|1.4|
""",
"greek": """
p.1.1|*amphora_painted|props/ceramics|Neck amphora with two figures|.45|black glaze, two bold red figures as raised flat shapes, palmettes on the neck
p.1.2|krater_calyx|props/ceramics|Wine-mixing krater|.45|wide flaring mouth, low upturned handles, stemmed foot; leaf bands, no figures
p.1.3|kylix|props/tableware|Shallow drinking cup|.35|thin stem, two loop handles; big eyes on the outside
p.1.4|hydria|props/ceramics|Water jar with three handles|.45|
p.1.5|oinochoe|props/ceramics|Wine jug with a pinched lip|.3|tall handle
p.1.6|skyphos|props/tableware|Deep cup with two side handles|.2|an owl between olive sprigs
p.1.7|lekythos|props/ceramics|Slender oil flask|.32|white body with a meander band
p.1.8|pyxis|props/containers|Round lidded box|.18|loose lid, zigzag bands
p.2.1|kantharos|props/tableware|Cup with high handles|.25|black, handles rising above the rim
p.2.2|flask_pilgrim|props/containers|Round flask on a strap|.3|
p.2.3|alabastron|props/containers|Alabaster perfume flask|.2|cord round the neck
p.2.4|*rhyton_ram|props/tableware|Ram's-head drinking horn|.3|stands on its rim or a small ring
p.2.5|hydria_bronze|props/containers|Bronze jar with lion handles|.45|
p.2.6,p.6.8|phiale|props/religious|Ribbed bronze offering bowl|.25|boss in the middle, no handles
p.2.7|krater_volute|props/ceramics|Krater with scroll handles|.6|scrolls rising over the rim
p.3.1|*tripod_cauldron|props/religious|Bronze tripod with lion paws|1.1|deep bowl, ring handles, ring brace; no coals
p.3.2|table_tripod_bowl|props/furniture|Washing bowl on three legs|.9|triangular brace
p.3.3|lamp_multi_spout|props/lighting|Clay lamp with four spouts|.16|flame sockets, contents oil
p.3.4|lamp_column_bronze|props/lighting|Bronze lamp on a fluted stand|.4|flame socket
p.3.5|*klismos|props/furniture|Klismos chair|.9|sabre legs, curved back board, woven seat
p.3.6|table_round_three|props/furniture|Three-legged round table|.75|deer-shaped legs with hooves
|kline_greek|props/furniture|Banquet couch|2.0|turned and cut-out legs, headrest at one end, striped mattress, three-legged table is not included
p.3.7|thymiaterion|props/religious|Pierced bronze incense burner|.3|loose lid, smoke socket
p.3.8|brazier_clay|props/kitchen|Portable clay stove|.35|coals, fire door, pot rests; fire socket
p.4.1|*lyre_tortoise|props/instruments|Tortoise-shell lyre|.55|two horn arms, seven strings
p.4.2|*kithara|props/instruments|Concert kithara|.8|broad wooden sound box
p.4.3|aulos|props/instruments|Double pipes|.5|
p.4.4|cymbal|props/instruments|Bronze hand cymbal|.2|
p.4.5|scroll_tied|props/writing|Rolled papyrus tied with a cord|.35|
p.4.7|sundial_hemicycle|props/town|Hollow sundial|.6|quarter-sphere cut in a marble block, lion-foot base, bronze pointer
p.4.8|weight_lead|props/market|Lead weight|.25|
p.5.1|*helmet_corinthian|props/arms|Corinthian helmet|.35|one hollow sheet: almond eyes, nose guard, long cheeks
p.5.2|*helmet_attic|props/arms|Crested Attic helmet|.5|open face, hinged cheeks, tall horsehair crest
p.5.3|aspis|props/arms|Round hoplite shield|.9|bowl-shaped, offset rim, arm band and grip on the back; a gorgon-free plain star device
p.5.4|*cuirass_muscle|props/arms|Bronze muscle breastplate|.6|hollow, open neck and arms, shoulder straps
p.5.5|greave|props/arms|Greave|.45|one, shaped to the calf; hollow
p.5.6|xiphos|props/arms|Leaf-bladed sword|.6|
|kopis|props/arms|Kopis, forward-curving sword|.65|bird-headed grip
p.5.7|spear_dory|props/arms|Hoplite spear|2.3|leaf head, square butt spike
p.6.1|louterion|props/bath|Marble wash basin on a column|.9|hollow, water socket
p.6.2|*bust_philosopher|props/statues|Bearded marble bust|.6|
p.6.3|*stele_grave_greek|props/tombs|Grave relief of a standing woman|1.6|in a small temple frame
p.6.4|*statuette_goddess|props/statues|Clay figure of a goddess with a crown|.35|
p.6.5|*statue_athlete|props/statues|Bronze athlete|1.9|weight on one leg, a cloth round the hips, inlaid eyes
|*statue_kore|props/statues|Archaic maiden (kore)|1.7|braids, pleated dress, one hand forward, faint smile; painted border
|*statue_discus|props/statues|Discus thrower|1.7|marble, deep twist, tree-stump support, cloth round the hips
|*statue_owl|props/statues|Marble owl|.6|
p.6.6|herm|props/statues|Herm: a head on a square pillar|1.7|plain shaft, two side stubs
p.6.7|altar_horned|props/religious|Clay altar with corner horns|.7|fire socket, ash bed
p.7.1|mirror_caryatid|props/decor|Bronze mirror held by a figure|.35|stands on a foot
p.7.2|wreath_olive|props/decor|Golden olive wreath|.3|thin leaves and olives, closed ring on a stand
p.7.3|comb_ivory|props/decor|Carved ivory comb|.12|
p.7.4|pruning_knife|props/tools|Vine knife|.25|
p.7.5|scales_standing|props/market|Balance on a column|.5|
p.7.7|pig_bank|props/toys|Clay pig rattle|.15|
p.7.8|fibula|props/decor|Bronze brooch pin|.08|
p.8.1|knucklebone|props/games|Knucklebone|.04|one, smooth and waisted
p.8.1|pouch_leather|props/games|Small leather pouch|.12|drawn shut with a cord
p.8.2|spinning_top|props/toys|Clay spinning top|.12|one, on its point against a small clay stub so that it stands; no dice
p.8.3|loom_weight|props/tools|Loom weight|.12|one clay pyramid with a hole
|loom_upright|props/tools|Upright weighted loom|1.8|half woven cloth, rows of clay weights
p.8.4|sandal|props/clothing|Leather sandal|.28|one, for the left foot; laced straps, no buckles
p.8.6|amphora_stand|props/containers|Iron ring stand for an amphora|1.0|bare, three legs; no jar
p.8.7|mortar_marble|props/kitchen|Marble mortar with a spout|.3|no pestle
p.8.7|pestle_marble|props/kitchen|Marble pestle|.18|thumb-shaped, bent
p.8.8|watering_jug|props/containers|Clay sprinkler jug|.3|pierced spout
|*trireme|props/vehicles|Trireme|14.0|modelled shortened: bronze ram, painted eye, curled stern, three rows of oar holes with one bank of oars, mast with a furled sail
|cart_mule|props/vehicles|Mule cart|2.4|solid crossbar wheels as parts, wicker sides
e.1.1|*capital_doric_greek|architecture/orders|Doric capital|1.0|flat cushion echinus, plain thick abacus, three necking grooves, sharp flutes
e.1.2,e.5.5|*capital_ionic_greek|architecture/orders|Ionic capital with a palmette neck|1.0|sagging channel between the scrolls, palmette band on the neck
e.1.3|*capital_corinthian_greek|architecture/orders|Early Corinthian capital|1.1|one ring of tall leaves, thin stems curling to the corners, much bell showing
e.1.4,e.1.5|column_drum_doric|architecture/orders|Doric column drum|1.0|20 sharp flutes, square dowel hole on top
|column_doric_greek|architecture/orders|Doric column, complete|4.4|no base, strong taper and swelling, five drums, capital
|column_ionic_greek|architecture/orders|Ionic column, complete|4.4|24 flutes with flat ridges, base, capital
e.1.7|base_ionic_greek|architecture/orders|Ionic column base|.9|two rolls with horizontal grooves, no square plinth
|caryatid|architecture/orders|Caryatid|3.0|hero figure of a woman carrying a basket capital; weight on one leg, deep folds
e.2.1,e.2.5|entablature_doric_painted|architecture/entablature|Painted Doric entablature|3.0|blue triglyphs, red bands, plain metopes, guttae; repeats every 3 m
e.2.2|*metope_centaur|architecture/reliefs|Metope: centaur and hero|1.2|
e.2.3|metope_rosette|architecture/reliefs|Metope with a rosette|1.0|
e.2.6|frieze_acanthus|architecture/entablature|Acanthus scroll frieze|1.5|one long stem in S-curves
e.3.3|cornice_lions|architecture/entablature|Gutter cornice with lion heads|3.0|
e.3.4|sima_lion|architecture/roofs|Marble gutter block with a lion spout|1.0|water socket
e.3.5|antefix_greek|architecture/roofs|Painted palmette antefix|.4|red ground, cream leaves
e.3.6|acroterion_greek|architecture/roofs|Corner acroterion|1.0|
e.3.8|*antefix_gorgon|architecture/roofs|Clay antefix with a grinning face|.5|snaky hair
e.4.1,e.4.2|pediment_plain|architecture/temple|Painted pediment|9.0|for three bays of 3 m, blue ground, three acroteria; no figures
e.4.6|bracket_timber|architecture/interior|Timber roof bracket|1.0|mount wall
e.4.7|roof_tiles_greek|architecture/roofs|Clay tile roof section|3.0|flat pans with ridged covers of angular Corinthian shape; repeats; eave with antefixes
e.5.1|coffer_star|architecture/ceilings|Blue coffer with a gold star|1.0|mount ceiling
e.5.3|beam_painted|architecture/ceilings|Painted ceiling beam|3.0|wave scroll on blue
e.5.4,e.7.7|bracket_scroll|architecture/carvings|Scroll bracket (ancon)|.8|S scroll with a leaf; mount wall
e.6.3|frieze_meander|architecture/entablature|Painted key-pattern band|1.5|blue on cream in raised strips; repeats
e.6.7|orthostate|architecture/walls|Wall base block|1.5|
e.6.8|wall_marble_greek|architecture/walls|Isodomic marble wall|3.0|even blocks, tall base course; wall sockets
|post_anta|architecture/posts|Wall-end pier (anta)|3.1|the pack's corner post: post socket, .85 square
|wall_plaster_greek|architecture/walls|House wall|3.0|white plaster over a stone foot, worn corner showing mudbrick; wall sockets
|wall_polygonal|architecture/walls|Polygonal stone wall|3.0|tight many-sided blocks; wall sockets
e.7.1|doorway_greek|architecture/doors|Tapering marble doorway|3.0|brackets under the cornice, rosettes on the frame; cut rect
e.7.8|*door_studded|architecture/doors|Panelled door with bronze bosses|2.6|two leaves as parts in a wooden frame; cut
|window_shutters|architecture/windows|Small shuttered window|1.0|two leaves as parts; cut
e.7.3|*knocker_lion|props/hardware|Lion-head door ring|.3|ring is a part; mount wall
e.8.2|railing_crossed|architecture/stairs|Stone lattice railing|2.0|repeats
e.8.3|railing_meander|architecture/stairs|Key-pattern stone railing|2.0|repeats
e.8.4|floor_pebble|architecture/floors|Pebble mosaic floor|3.0|black ground, white key border, a dolphin
e.8.7|drain_channel|architecture/town|Stone drain with a bronze grate|1.5|
e.8.6|step_blocks|architecture/temple|Temple step corner (crepis)|2.0|three steps turning a corner
|steps_crepis|architecture/temple|Temple steps, straight|3.0|three steps; fits step_blocks
l.1.1,l.1.2|*temple_doric|architecture/buildings|Doric temple|16.0|six by eleven columns, three steps, cella, painted entablature, tiled roof
l.1.4|temple_cutaway_porch|architecture/temple|Temple porch bay|6.0|two columns between wall ends (in antis), door behind, open timber roof
l.2.1|*tholos|architecture/buildings|Round temple (tholos)|10.0|
l.2.4,l.5.6|*monument_choragic|architecture/monuments|Tall round monument on a square base|9.0|six half columns, tripod-crowned roof
l.2.8|*propylon_gate|architecture/gates|Temple gate|7.0|bronze-studded doors as parts, walls either side; wall sockets
l.3.2|stoa_bay|architecture/town|Stoa bay|6.0|front columns, back wall with a door, tiled roof; repeats every 3 m
l.3.1|stoa_two_storey|architecture/buildings|Two-storey stoa|12.0|
l.4.1|theatron_wedge|architecture/theatre|Theatre seating wedge|9.0|eight rows with hollowed fronts, carved front-row chair at one end
l.4.3|skene|architecture/theatre|Stage building|12.0|low stage with columns, three doors, ramps
l.4.8|bleachers_stadium|architecture/theatre|Straight stone seating|5.0|repeats sideways
l.4.2|orchestra_altar|architecture/theatre|Round orchestra with an altar|8.0|flat paved circle with a stone rim, small round altar
l.5.1|*house_two_storey|architecture/buildings|Merchant house|12.0|columned porch below, balcony above
l.6.1,l.6.3|*house_courtyard|architecture/buildings|Courtyard house|13.0|wooden gallery round the court, street door
l.6.7|farm_tower|architecture/buildings|Farmhouse with a tower|13.0|
l.7.1|wall_city_greek|architecture/walls|City wall with battlements|4.0|4 m high walkway wall; wall sockets
l.7.2|tower_square_greek|architecture/buildings|Square tower with a tiled roof|10.0|
l.7.3|tower_round_greek|architecture/buildings|Round tower|9.0|
l.7.4,l.7.6|*gate_city_greek|architecture/gates|City gate between towers|13.0|wall sockets both sides
l.8.2|*lighthouse|architecture/buildings|Harbour lighthouse|14.0|three stages: square, eight-sided, round; fire socket on top
l.8.3|bridge_greek|architecture/bridges|Humped stone bridge|9.0|corbelled pointed arch, paved deck
l.8.4|shipshed|architecture/buildings|Ship shed, one bay|8.0|open timber roof on stone piers over a slipway; repeats sideways
l.8.7|cistern|architecture/town|Open cistern with stairs|6.0|hollow, water socket
l.8.8|quay|architecture/town|Stone quay with mooring posts|6.0|repeats
l.8.1|aqueduct_greek|architecture/town|Low aqueduct bay|4.0|stone pillars, clay pipe channel; repeats every 3 m
|fountain_house|architecture/town|Fountain house|6.0|columned porch, back wall with three lion spouts over a trough; water sockets
""",
"mesopotamian": """
p.1.1|tablet_clay|props/writing|Cuneiform tablet|.12|cushion shape, ruled rows of invented wedge marks, few and deep
p.1.2,p.1.4|seal_cylinder|props/writing|Cylinder seal|.05|dark stone roller with one bold sunk scene, gold caps
p.1.2,p.1.4|*seal_print|props/writing|Clay strip with a seal print|.15|the same bold scene in relief, repeated twice
p.1.5|stylus_reed|props/writing|Reed stylus|.15|cut reed with a square end
p.1.6|weight_duck|props/market|Stone duck weight|.2|sleeping duck, head turned on its back
p.1.7|*weight_lion|props/market|Bronze lion weight|.3|lying lion on a plate, loop handle on the back
p.1.8|tokens_heap|props/market|Heap of clay counting tokens|.2|one solid mound of cones, balls, discs and pyramids; no bowl
p.2.1|*statue_worshipper|props/statues|Praying figure with wide eyes|.7|alabaster, folded hands, square beard, fringed skirt
|*statue_gudea|props/statues|Seated ruler in black stone|1.0|broad hat, robe, hands folded; no writing
p.2.2|*lyre_bull|props/instruments|Bull-headed lyre|1.2|gold and lapis bull head, inlaid sound box, eleven strings drawn as six
p.2.3,p.4.5|stand_offering|props/religious|Bronze offering stand|.6|
p.2.4|bowl_bulls|props/tableware|Stone bowl with a frieze of bulls|.25|
p.2.5|ewer_bronze|props/tableware|Bronze ewer with a long spout|.35|
p.2.6|*plaque_winged|props/religious|Clay plaque of a winged guardian|.4|horned crown, wings down
p.2.7|cone_foundation|props/religious|Painted clay cone|.3|bands of lozenges as shallow relief
p.2.8|*figurine_lamassu|props/statues|Bronze winged bull with a crowned head|.4|
p.3.1|jar_storage_rope|props/containers|Storage jar with rope bands|1.0|
p.3.2|jar_lapis_glazed|props/ceramics|Blue-glazed jar with two handles|.35|
p.3.3|jug_three_feet|props/ceramics|Jug on three feet|.3|
p.3.4|pot_spouted|props/ceramics|Spouted pot with a handle|.25|
p.3.5|jar_chlorite|props/containers|Carved green stone jar|.25|woven pattern; loose lid
p.3.6|bottle_glazed_drip|props/ceramics|Bottle with running glaze|.3|
p.3.7|pot_cooking_feet|props/kitchen|Cooking pot on three feet|.3|sooty foot, two lugs
p.3.8|cauldron_copper|props/kitchen|Copper cauldron|.5|ring handles; stew socket
p.4.1|lamp_shell|props/lighting|Clay oil lamp|.14|open spout, ring handle; flame socket
p.4.3|basket_reed|props/containers|Coiled reed basket|.5|loose lid, two handles
p.4.4|mortar_basalt|props/kitchen|Basalt mortar|.35|on three stub feet, no pestle
p.4.4|pestle_basalt|props/kitchen|Basalt pestle|.18|
p.4.6|goblet_alabaster|props/tableware|Alabaster goblet|.2|
p.4.7|strainer_clay|props/kitchen|Clay strainer|.25|two dozen real holes
p.4.8|bowl_painted|props/tableware|Bowl with a painted rim|.25|
|beer_jar|props/tableware|Beer jar on a stand|.6|tall jar in a ring stand; no straws
|straw_drinking|props/tableware|Long drinking straw|1.0|reed with a pierced bronze tip
p.5.1|*game_ur|props/games|Royal game of twenty squares|.35|two blocks joined by a bridge, inlaid squares with rosettes and dots; bare, no pieces
|gaming_piece|props/games|Round gaming piece|.03|white shell disc with five lapis dots
p.5.2|stool_rush|props/furniture|Rush-seated stool|.45|
p.5.3|chest_carved|props/furniture|Carved chest with bronze corners|.8|lid is a part
p.5.4|table_folding|props/furniture|Round table on crossed legs|.7|
|*throne_assyrian|props/furniture|Throne with bull-head finials|1.3|fringed cushion, pine-cone feet, no footstool
|footstool_assyrian|props/furniture|Footstool with lion paws|.5|
p.5.5|mat_rolled|props/furniture|Rolled reed mat|.6|
p.5.6|box_alabaster|props/containers|Stone box with a sliding lid|.2|lid is a sliding part
p.5.7|bed_reed|props/furniture|Wooden bed with a rush base|1.9|the clay model in the reference, built as the real thing
p.5.8|cart_solid_wheel|props/vehicles|Ox cart with solid wheels|2.4|wheels of three planks, parts
p.8.8|*chariot_war|props/vehicles|War chariot|2.6|high front with empty quiver sleeves, six-spoked wheels as parts, pole with a crescent
|coracle|props/vehicles|Round reed boat (quffa)|2.2|bitumen-black outside, ribs inside, no paddle; mount water
|paddle_reed_boat|props/vehicles|Wooden paddle|1.5|
|*boat_reed|props/vehicles|Reed boat|5.0|bundles tied with rope, high curled ends; mount water
p.6.1|sickle_bronze|props/tools|Bronze sickle|.45|
p.6.2|axe_socket|props/tools|Copper socket axe|.5|
p.6.3|spade_bronze|props/tools|Bronze spade|1.0|
|plough_seed|props/farm|Seed plough|2.0|wooden ard with a funnel, two handles
p.6.4|spindle_whorl|props/tools|Spindle with wool|.3|
p.6.5|fan_palm|props/decor|Woven palm fan|.4|
p.6.6|mirror_copper|props/decor|Copper hand mirror|.25|
p.6.7|quern_saddle|props/kitchen|Saddle quern|.45|loose rubbing stone
p.6.8|wheel_potter|props/tools|Potter's wheel|.6|heavy disc on a stone pivot; the disc is a spinning part
p.7.2|*sword_sickle|props/arms|Sickle sword|.55|
p.7.3|dagger_ur|props/arms|Golden dagger with a lapis hilt|.35|gold studs, pierced sheath as its own part
p.7.4|mace_bronze|props/arms|Mace with a knobbed head|.7|
p.7.5|bow_composite|props/arms|Composite bow|1.2|strung, duck-head tips
p.7.5|quiver_bronze|props/arms|Bronze-bound quiver|.7|empty, strap
p.7.5|arrow_bronze|props/arms|Arrow|.8|three feathers, leaf head
p.7.6|spear_bronze|props/arms|Bronze spear|2.0|
p.7.7|*helmet_assyrian|props/arms|Pointed Assyrian helmet|.4|cheek guards, brow band
|*helmet_wig|props/arms|Golden helmet shaped like hair|.35|waves, bun, ears; hollow
p.7.8|shield_bronze|props/arms|Round bronze shield|.7|
|shield_reed_siege|props/arms|Tall wicker siege shield|1.8|curling over at the top
p.8.1|necklace_leaves|props/jewellery|Gold leaf necklace|.3|closed ring hanging upright, no stand
p.8.2|bracelet_lion|props/jewellery|Bronze bracelet with lion heads|.1|
p.8.6|collar_lapis|props/jewellery|Collar of lapis and carnelian|.3|stands on its lower edge, closed ring
p.8.4|toy_ram_wheels|props/toys|Clay ram on wheels|.2|wheels are parts
p.8.7|bell_bronze|props/instruments|Bronze hand bell|.15|clapper is a part
e.1.1,e.1.3|merlon_stepped|architecture/walls|Battlement with stepped merlons|3.0|to set on top of a wall
e.1.2|merlon_glazed|architecture/walls|Blue-glazed battlement with a rosette|3.0|to set on top of a wall
e.1.4|merlon_corner|architecture/walls|Battlement corner|1.4|fits merlon_stepped
e.1.6|cornice_dentil_brick|architecture/walls|Brick dentil band|3.0|repeats
e.2.1|*panel_lion_glazed|architecture/reliefs|Glazed striding lion|2.2|moulded brick relief: the joints run through the animal; blue ground, yellow and white
e.2.2|*panel_dragon_glazed|architecture/reliefs|Glazed dragon (mushussu)|2.0|snake head, lion front feet, eagle back feet
e.2.3|*panel_bull_glazed|architecture/reliefs|Glazed bull|2.0|
e.2.4|frieze_daisy|architecture/reliefs|Glazed daisy band|1.5|repeats
e.2.5|frieze_rings_glazed|architecture/reliefs|Glazed band of linked rings|1.5|repeats
e.2.6|frieze_lotus_glazed|architecture/reliefs|Glazed palmette band|1.5|repeats
e.2.7|frieze_chevron_glazed|architecture/reliefs|Glazed arrow band|1.5|repeats
e.3.1|pier_niched|architecture/posts|Stepped brick pier|3.1|the pack's corner post: post socket, .85 square
e.3.3|capital_volute_stone|architecture/orders|Palace capital with double scrolls|1.0|
e.3.4|base_bell_black|architecture/orders|Bell-shaped column base|.8|leaf ring, black stone
e.3.5|column_palm_trunk|architecture/orders|Mosaic palm-trunk column|3.0|triangular scale pattern all over
e.3.6|*capital_palm|architecture/orders|Palm-leaf capital|1.0|nine drooping fronds
e.4.1|*relief_lamassu|architecture/reliefs|Winged bull relief slab|2.8|
e.4.2|*relief_genius|architecture/reliefs|Winged guardian relief slab|2.4|cone and bucket in the hands
|*relief_lion_hunt|architecture/reliefs|Charging lion relief slab|2.4|
e.5.6|relief_procession|architecture/reliefs|Row of gift bearers|2.4|four figures; repeats
e.5.7|threshold_rosette|architecture/floors|Carved threshold slab|1.5|big daisy in a lotus border
e.8.2|relief_sacred_tree|architecture/reliefs|Sacred tree panel|1.6|
e.4.3|arch_brick_round|architecture/arches|Round brick arch|3.0|to set over an opening
e.4.4|doorway_pointed_brick|architecture/doors|Pointed brick doorway|2.8|cut pointed
e.4.5|doorway_stone_carved|architecture/doors|Carved stone doorway|3.0|rosette border; cut rect
e.4.6|door_plank_bronze|architecture/doors|Cedar door with bronze bands|2.6|frame with studs, leaf as a part turning in a stone socket; cut
e.6.3|socket_door|architecture/doors|Stone door socket|.5|
e.5.1|wall_niche_stepped|architecture/walls|Wall with a stepped niche|3.0|recessed frames, crow-step head; wall sockets
e.5.3|wall_cone_mosaic|architecture/walls|Wall of clay cone mosaic|3.0|big round cone heads in zigzags of red, black and cream, not hundreds of tiny ones; wall sockets
e.5.5|wall_lozenge_brick|architecture/walls|Brick wall with a lozenge pattern|3.0|wall sockets
|wall_mudbrick|architecture/walls|Plain mudbrick wall|3.0|worn courses, plaster left in patches; wall sockets
|wall_glazed|architecture/walls|Blue-glazed brick wall|3.0|daisy bands top and bottom; wall sockets
e.6.5|window_clay_lattice|architecture/windows|Clay lattice window|1.2|cut rect
e.6.6|window_pointed_lattice|architecture/windows|Pointed lattice window|1.5|cut pointed
e.6.7|window_shutter_wood|architecture/windows|Wooden lattice shutters|1.4|leaves are parts; cut
e.6.8|door_ring|props/hardware|Bronze door ring|.25|ring is a part; mount wall
e.7.1,l.8.5|stairs_brick|architecture/stairs|Brick stairs|3.0|stepped side parapets
e.7.5|pipe_clay|architecture/utilities|Clay drain pipe|.8|flanged end; repeats
e.7.4|channel_clay|architecture/utilities|Clay water channel|1.0|repeats
e.7.6|*spout_dragon|architecture/carvings|Dragon-head water spout|1.0|water socket; mount wall
e.7.8|plinth_corner|architecture/walls|Moulded base corner|1.0|
e.8.1|rosette_glazed|architecture/reliefs|Round glazed rosette|1.0|mount wall
|roof_palm_beams|architecture/roofs|Flat roof with palm beams|3.0|beams, reed mat, mud edge
|floor_brick_mesopotamian|architecture/floors|Paved brick floor|3.0|square bricks with worn edges, bitumen joints
l.1.1,l.1.3|*ziggurat|architecture/buildings|Ziggurat|40|three stages with buttresses, triple stairway, shrine on top; life size
l.1.2|*ziggurat_glazed|architecture/buildings|Ziggurat with a blue shrine|30|two stages, blue temple and battlements, one long stair
l.1.7,l.1.6|*temple_buttressed|architecture/buildings|Temple with niched walls|16.0|platform, deep niches, stepped door
l.1.8|altar_tower|architecture/temple|Open shrine on a stepped base|7.0|four pillars, stair
l.2.1,l.2.4|*gate_ishtar|architecture/gates|Blue-glazed city gate|16.0|two towers, arch, rows of animals simplified to bold reliefs; wall sockets
l.2.2,l.4.6|gate_brick|architecture/gates|Brick city gate|13.0|two towers with niches; wall sockets
l.2.6|*gate_lamassu|architecture/gates|Palace gate with winged bulls|9.0|two five-legged guardians carrying a lintel
|*lamassu|architecture/carvings|Winged bull guardian|4.2|full figure in a block, human head with a horned crown, five legs
l.3.1|*palace_assyrian|architecture/buildings|Throne hall|18.0|terrace, columned porch between guardians
l.3.4|house_porch|architecture/buildings|House with a reed porch|10.0|
l.3.6|house_roof_shelter|architecture/buildings|House with a roof shelter|9.0|
l.6.2,l.6.6|*house_court|architecture/buildings|Courtyard house|12.0|rooms round an open court, roof stair
l.6.4|house_stair|architecture/buildings|Small house with an outside stair|7.0|
l.3.7|wall_relief_long|architecture/walls|Processional wall|4.0|4 m high, relief frieze, battlements; wall sockets
l.4.1|wall_city_mudbrick|architecture/walls|City wall with a buttress|4.0|5 m high, walkway; wall sockets
l.4.2,l.4.4|tower_mudbrick|architecture/buildings|Corner tower|10.0|slightly battered, projecting battlements
l.4.5|embankment|architecture/town|Sloping river wall|5.0|repeats
l.5.1,l.5.8|*garden_terrace|architecture/buildings|Hanging garden terrace, one bay|9.0|two arched storeys stepping back, empty planting troughs; repeats sideways
l.5.3|cistern_vaulted|architecture/town|Vaulted cistern|6.0|three barrel vaults, open front, hollow; water sockets
l.5.5|aqueduct_brick|architecture/town|Brick aqueduct bay|5.0|repeats
l.7.1,l.7.5|arcade_market|architecture/town|Market arcade bay|4.0|repeats, empty
l.7.2|granary_beehive|architecture/buildings|Beehive granary|6.0|corbelled mudbrick rings, small door, projecting stones
l.7.3|*granary_cluster|architecture/buildings|House with four beehive domes|10.0|
l.7.4|warehouse_vaulted|architecture/buildings|Vaulted warehouse|10.0|
l.7.7|kiln_pottery|architecture/buildings|Pottery kiln|5.0|dome, two fire mouths, chimney; fire and smoke sockets
l.8.1,l.8.7|quay_steps|architecture/town|River quay with steps|6.0|repeats
l.8.2|stair_triple|architecture/stairs|Great ramped stairway|9.0|three flights between low walls
l.8.6|well_roofed_mesopotamian|architecture/town|Well with a tiled shelter|3.4|water socket; bucket on a rope as a part
|*house_reed_mudhif|architecture/buildings|Reed hall (mudhif)|12.0|arches of tied reed bundles, lattice end walls
""",
# Chinese and Indian belong to the other run since 24 Dec 2026 (_brief/RUN.md). These lists are a suggestion for it, written
# before "one thing per asset" (_brief/TAGS.md section 0): split pairs and goods first.
"chinese": """
p.1.1|lantern_red_silk|props/lighting|Round red silk lantern|.5|ribbed, gold caps, tassel; mount ceiling
p.1.2,p.1.3|*lantern_palace|props/lighting|Six-sided palace lantern|.8|carved frame with dragon-head corners, silk panes, tassels; mount ceiling
p.1.4|kettle_iron|props/kitchen|Iron kettle with a wrapped handle|.3|raised dots on the body; loose lid; steam socket
p.1.5|teapot_yixing|props/tableware|Red clay teapot|.18|loose lid
p.1.6|bowls_tea|props/tableware|Two porcelain tea bowls|.12|blue leaf bands, stacked or touching
p.1.7|vase_blue_white|props/ceramics|Blue and white vase|.5|one bold lotus scroll in raised blue
p.1.8|vase_celadon_pear|props/ceramics|Pear-shaped celadon vase|.35|
|*vase_dragon|props/ceramics|Large vase with a dragon|.7|a dragon in relief winding round it
p.2.1|bi_jade|props/decor|Jade disc|.25|raised curls; on a small wooden stand
p.2.2|pendant_jade|props/jewellery|Pierced jade pendant|.08|
p.2.3|box_lacquer|props/containers|Red lacquer box|.35|gold corner scrolls, round lock plate; lid is a part
p.2.4,p.2.5|censer_bronze|props/religious|Three-legged incense burner|.35|high ears, lion mask legs, pierced lid; loose lid; smoke socket
p.2.6|bowl_incense|props/religious|Incense bowl with joss sticks|.3|sand and unlit sticks
|*ding_bronze|props/religious|Bronze ritual cauldron (ding)|1.0|square, four legs, bold beast-mask relief
p.2.7,p.2.8|steamer_bamboo|props/kitchen|Bamboo steamer|.3|three tiers, lid tilted aside; loose lid; steam socket
|wok_stove|props/kitchen|Brick stove with two woks|1.6|fire doors, chimney flue; fire sockets
|dumplings_plate|props/food|Plate of dumplings|.28|
|mooncakes|props/food|Moon cakes|.2|flower pattern on top
p.4.1|abacus|props/tools|Abacus|.4|two decks of beads
p.4.2|rack_brushes|props/writing|Brush stand|.3|five hanging brushes, dragon-head ends
p.4.3|inkstone|props/writing|Carved inkstone|.18|
p.4.4,p.4.5|slips_bamboo|props/writing|Bamboo slip book|.35|half unrolled, no writing
p.4.6,p.4.7|fan_folding|props/decor|Folding fan|.35|open, standing on its rivet in a small stand
p.4.8|*rock_scholar|props/garden|Scholar's rock|1.4|limestone full of holes and hollows, on a carved wooden foot
p.5.1|erhu|props/instruments|Erhu fiddle|.8|bow as a loose part
p.5.2|*pipa|props/instruments|Pipa lute|1.0|four pegs, frets, bent-back head
p.5.3|gong_stand|props/instruments|Gong in a red frame|1.2|gong and mallet are parts
p.5.7,p.5.4|*bells_bianzhong|props/instruments|Row of bronze chime bells|1.8|two tiers, almond-shaped bells with studs, lacquered frame
p.5.5|gong_hand|props/instruments|Hand gong|.35|
p.5.6|clapper_wood|props/instruments|Wooden clappers|.25|
p.5.8|drum_red|props/instruments|Red barrel drum|.8|on a stand, brass nails, ring handles; two sticks touching
|guqin|props/instruments|Guqin zither|1.2|seven strings, black lacquer
p.6.2|cabinet_apothecary_chinese|props/furniture|Medicine cabinet with small drawers|1.1|drawers are one part
p.8.5|chest_carved_chinese|props/furniture|Carved chest with a brass lock plate|.9|lid is a part
|*armchair_horseshoe|props/furniture|Horseshoe-back armchair|1.0|round sweeping arm rail, one carved back board
|table_altar|props/furniture|Long altar table with turned-up ends|1.8|
|bed_canopy|props/furniture|Canopy bed|2.2|lattice railings on three sides, carved canopy
|stool_drum|props/furniture|Porcelain garden stool|.45|barrel shape, pierced coin pattern, bosses
|*screen_lacquer|props/furniture|Four-panel lacquer screen|2.0|cranes and pines as bold gold relief
p.8.4|stool_folding|props/furniture|Folding stool|.5|woven seat; one piece
p.6.3|jar_ginger|props/ceramics|Lidded ginger jar|.4|loose lid
p.6.4|bowl_blue_white|props/tableware|Blue and white bowl|.2|with a pair of chopsticks resting on it
p.6.5|sticks_fortune|props/religious|Fortune sticks in a bamboo cup|.25|
p.6.6|lock_box_brass|props/containers|Brass-bound box|.3|lid is a part
p.6.7|knot_tassel|props/decor|Knotted cord with a tassel|.35|one big endless knot
p.6.8|amulet_wood|props/decor|Pierced wooden amulet|.1|
p.7.1|sabre_dao|props/arms|Curved sabre and scabbard|1.0|sword is a loose part in or against the scabbard
|jian|props/arms|Straight sword (jian)|1.0|in its sheath, jade fittings, tassel; the sword is a part
p.7.2|*guandao|props/arms|Crescent-blade polearm|2.2|dragon mouth holding the blade
p.7.3|spear_tassel|props/arms|Spear with a red tassel|2.3|
p.7.4|shield_rattan|props/arms|Woven rattan shield|.8|
p.7.5|*shield_tiger|props/arms|Tiger-face shield|.8|deep relief
p.7.6|dagger_bronze_chinese|props/arms|Dagger with a cloud guard|.4|
p.7.7,p.7.8|bow_quiver_chinese|props/arms|Recurve bow and quiver|1.2|a joined pair
|crossbow_repeating|props/arms|Repeating crossbow|.9|box magazine, lever as a part
|*armour_lamellar|props/arms|Lamellar armour on a stand|1.7|helmet with a plume, lion-mask belt
p.8.1|wheelbarrow_chinese|props/transport|One-wheeled barrow|1.7|big wheel in the middle under the load frame; wheel is a part
|sedan_chair|props/transport|Bridal sedan chair|3.0|red, tiled-roof shape top, two poles
|*junk|props/vehicles|Junk with batten sails|12.0|three masts, high stern, mount water
|sampan|props/vehicles|Sampan with a mat roof|5.0|oar as a loose part; mount water
p.8.2|basket_arched|props/containers|Basket with a high handle|.4|
p.8.3|parasol_paper|props/decor|Oiled paper parasol|.8|open, lying on its rim
p.8.6|gourd_bottle|props/containers|Calabash bottle|.3|red cord, stopper as a loose part
p.8.7|lamp_oil_glass|props/lighting|Brass oil lamp with a chimney|.4|flame socket inside
|firecrackers|props/decor|String of firecrackers|.6|contents gunpowder; mount ceiling
|kite_swallow|props/toys|Swallow kite|1.0|
|bonsai_penjing|props/garden|Miniature tree in a tray|.6|
|mahjong_tiles|props/games|Mahjong tiles|.2|a short wall and a few loose ones touching; dots and bars only
|go_board|props/games|Go board with two bowls|.5|
e.1.1,e.1.5|*ridge_end_dragon|architecture/roofs|Dragon ridge end (chiwen)|1.4|glazed ochre, mouth biting the ridge, curled tail
e.1.2,p.3.1|*ridge_beasts|architecture/roofs|Roof ridge with a file of beasts|1.6|five small beasts behind a rider-less lead bird
e.1.4|ridge_corner_dragon|architecture/roofs|Eave corner with a dragon head|1.0|
e.1.6|finial_pearl|architecture/roofs|Gilt pearl finial for a pointed roof|1.2|
e.1.7,p.3.6|*lion_guardian|props/statues|Stone guardian lion|2.0|paw on a ball, curls, carved block base
|*statue_dragon|props/statues|Bronze dragon|1.8|coiled, one claw raised
|*statue_crane|props/statues|Bronze crane on a tortoise|1.9|
|*statue_buddha_chinese|props/religious|Seated stone Buddha|2.2|calm face, lotus seat, flame-less halo
|*warrior_terracotta|props/statues|Terracotta warrior|1.9|standing in armour, topknot
|*horse_tang|props/statues|Glazed clay horse|.7|three colours running, saddle
e.3.3|tile_tong|architecture/roofs|Half round glazed tile|.4|
e.3.2|tile_end_dragon|architecture/roofs|Eave tile disc with a dragon|.2|
e.3.4|roof_glazed_yellow|architecture/roofs|Yellow glazed roof section|3.0|curved slope, round end discs and drip tiles; repeats sideways
e.3.8,p.3.5|roof_grey_tile|architecture/roofs|Grey tile roof section|3.0|same slope and size as roof_glazed_yellow; repeats sideways
e.1.3|roof_ridge_round|architecture/roofs|Rounded ridge without a crest|3.0|fits the roof sections
e.3.1|*roof_corner_upturned|architecture/roofs|Upswept roof corner|3.2|beasts on the hip, rafters fanning below; fits roof_glazed_yellow
e.3.5,e.5.3|roof_frame_timber|architecture/roofs|Open timber roof frame|3.6|stacked beams on short posts, purlins, curved rafters
e.2.1,p.3.3|*dougong|architecture/brackets|Bracket cluster (dougong)|1.4|three tiers of real interlocking arms and blocks
e.2.4,e.2.2|*dougong_corner|architecture/brackets|Corner bracket cluster|1.4|arms on both walls and the diagonal; fits dougong
e.2.6|bracket_hanging_post|architecture/brackets|Bracket with a hanging lotus post|1.2|
e.2.5,e.5.7|bracket_carved|architecture/brackets|Pierced corner brace (queti)|.9|cloud scrolls; mount wall
e.3.6,e.5.5|beam_painted_chinese|architecture/beams|Painted beam|3.0|blue and green chevron ends, plain red middle, gold lines
e.5.1|*beam_dragon|architecture/beams|Beam end carved as a dragon head|1.6|
e.5.2,e.5.8|valance_carved|architecture/beams|Carved hanging valance|3.0|between two columns
e.4.1|base_lotus|architecture/orders|Lotus column base|.7|drum shape with two rings of petals
e.4.2|base_square_carved|architecture/orders|Square column base with panels|.8|
e.4.3|column_red|architecture/orders|Red column, complete|3.4|stone drum base, gold band below the top
|*column_dragon|architecture/orders|Marble column with a coiling dragon|3.4|deep relief, cloud wisps
e.4.8|column_bronze_shoe|architecture/orders|Timber column in a bronze shoe|3.4|
e.4.6|pedestal_sumeru|architecture/orders|Carved pedestal (sumeru)|1.0|narrow waist, lotus rows
e.6.1|window_lattice_double|architecture/windows|Lattice window with two leaves|1.4|paper behind; leaves are parts; cut
e.6.2|panel_lattice_coins|architecture/windows|Coin-pattern lattice|1.4|cut
e.6.5|window_round_lattice|architecture/windows|Round lattice window|1.4|cut circle
e.6.6|window_octagon_lattice|architecture/windows|Eight-sided lattice window|1.4|cut circle
e.6.3|partition_lattice|architecture/interior|Carved room divider|3.0|open middle between lattice sides
e.6.7,e.6.8|railing_wood_chinese|architecture/stairs|Wooden lattice railing|2.0|repeats
p.6.1|door_lattice_chinese|architecture/doors|Pair of tall lattice doors|2.6|leaves are parts; cut
e.8.3,e.8.2|*door_red_studs|architecture/doors|Red gate doors with brass studs|3.0|two leaves with nine by five studs and lion-mask rings, frame, threshold; leaves are parts; cut
e.8.4|doorframe_red|architecture/doors|Red wooden doorway|2.6|carved transom; cut
e.8.2|knocker_beast|props/hardware|Beast-mask door ring|.35|ring is a part; mount wall
e.8.8|latch_brass_chinese|props/hardware|Brass latch plate|.3|bolt slides; mount wall
e.7.1,p.3.8|railing_marble|architecture/stairs|Marble railing|2.0|cloud-head posts, vase struts; repeats
e.7.2|railing_marble_stair|architecture/stairs|Marble stair railing with a drum end|2.4|fits railing_marble
e.7.6|*drumstone|architecture/doors|Drum stone beside a door|1.0|lion on top, spiral cloud, carved cloth
e.7.4|*relief_dragons|architecture/reliefs|Two dragons and a pearl|2.4|marble panel
e.7.7|floor_dragon_medallion|architecture/floors|Carved floor medallion|2.0|dragon ring, cloud corners
e.8.6|floor_brick_carved|architecture/floors|Grey brick floor with a flower tile|3.0|square tile
e.8.5|wall_brick_grey|architecture/walls|Grey brick wall|3.0|tight joints, stone foot; wall sockets
|wall_plaster_tiled|architecture/walls|White garden wall with a tile cap|3.0|grey tile coping, pierced flower window is not included; wall sockets
|wall_timber_red|architecture/walls|Red timber wall with lattice panels|3.0|wall sockets
|wall_rammed_earth|architecture/walls|Rammed earth wall|3.0|layer lines, straw thatch cap; wall sockets
|post_corner_chinese|architecture/posts|Brick corner pier|3.1|the pack's corner post: post socket, .85 square, tiled cap
l.7.5|wall_gallery_window|architecture/walls|Garden wall with a pierced window|3.0|plum-blossom tracery; wall sockets
e.7.3,l.2.6|*moon_gate|architecture/gates|Moon gate|3.6|round opening in a white wall with a waving green tile cap; wall sockets
e.8.1|*ceiling_caisson|architecture/ceilings|Eight-sided well ceiling|2.4|rings of small brackets stepping up; mount ceiling
l.7.3|*screen_wall|architecture/walls|Spirit screen wall|5.0|carved brick field, yellow tile roof
l.1.1|*pagoda_seven|architecture/buildings|Seven-storey pagoda|34|life size
l.1.2,l.1.7|pagoda_three|architecture/buildings|Three-storey pavilion tower|18|green roofs
l.1.3|*bell_tower|architecture/buildings|Bell tower|14|a bronze bell hangs in the open upper storey as a part
l.1.4|drum_tower|architecture/buildings|Drum tower|14|red masonry base, big drum above
l.1.6,l.2.4|*gate_tower_city|architecture/gates|City gate with a two-storey tower|20|grey battered base, arched passage; wall sockets
l.2.7,l.7.6|wall_great|architecture/walls|Great Wall section|6.0|6 m high, walkway, crenels both sides; wall sockets
l.7.7|*tower_great_wall|architecture/buildings|Great Wall watchtower|11|arched windows, crenels
l.2.1|*paifang_wood|architecture/gates|Painted memorial gate|11|four posts, five little roofs
l.2.2,l.2.3|*paifang_stone|architecture/gates|Marble memorial gate|10|
l.2.5,l.7.2|gate_courtyard|architecture/gates|Courtyard gate with a tiled roof|5.0|red doors as parts; wall sockets
l.3.1,l.3.3|*hall_palace|architecture/buildings|Great palace hall|34|double yellow hip roof on a three-stair marble terrace
l.3.2|hall_side|architecture/buildings|Side hall with a green gable roof|14|
l.3.5|*teahouse|architecture/buildings|Two-storey teahouse|13|grey roofs, wooden gallery
l.3.8|shrine_small|architecture/buildings|Small gate shrine|7.0|
l.7.1|house_courtyard_chinese|architecture/buildings|Grey-roofed brick house|13|lattice windows, red posts
|*tulou|architecture/buildings|Round earth clan house|40|thick earth ring, four wooden galleries inside, one gate
l.4.1,l.4.5|corridor_covered|architecture/garden|Covered walk, one bay|3.6|repeats every 3 m
l.4.2|corridor_corner|architecture/garden|Covered walk, corner|4.0|fits corridor_covered
l.4.8|corridor_stairs|architecture/garden|Covered stair walk|6.0|stepping roof; fits corridor_covered
l.5.1|*pavilion_six|architecture/garden|Six-sided garden pavilion|6.0|yellow pointed roof with upswept corners
l.5.3|pavilion_square_chinese|architecture/garden|Square pavilion with bench rails|5.0|grey roof
l.5.5|*pavilion_lake|architecture/garden|Two-storey lake pavilion|10|stands in water on posts
l.6.1|bridge_moon_marble|architecture/bridges|Marble moon bridge|9.0|high round arch, carved railings, steps
l.6.2,p.8.8|bridge_three_arches|architecture/bridges|Three-arched marble bridge|14|
l.6.4|bridge_zigzag|architecture/bridges|Zigzag garden bridge|7.0|low, on stone piles
l.6.6,l.6.7|*bridge_covered|architecture/bridges|Covered wooden bridge|14|
l.8.1,l.8.2|terrace_marble|architecture/temple|Marble terrace with stairs|12|
l.8.8|terrace_round|architecture/temple|Round marble terrace|10|two rings of railings
l.7.8,l.8.7|stairs_wall|architecture/stairs|Stone stair along a wall|5.0|marble railing
|well_chinese|architecture/town|Stone well with a winch|2.2|eight-sided curb, bucket and winch as parts; water socket
|incense_pagoda|props/religious|Iron paper-burning tower|2.4|pagoda-shaped, three tiers; fire and smoke sockets
""",
"indian": """
p.1.1,p.1.2|lota|props/containers|Brass water pot (lota)|.2|water socket
p.5.7|handi_copper|props/kitchen|Hammered copper cooking pot|.35|tinned rim; stew socket
|matka|props/containers|Clay water pot on a ring|.45|lid cup as a loose part
p.1.3|diya|props/lighting|Clay lamp (diya)|.1|pinched spout; flame socket
p.1.4|diya_five|props/lighting|Five-spout clay lamp|.18|flame sockets
p.3.8,p.7.7|lamp_samai|props/lighting|Standing brass oil lamp|.6|five wick spouts, pointed top; flame sockets
p.3.3|*lamp_tiers|props/lighting|Temple lamp in three tiers|.9|peacock on top; flame sockets at the lowest ring only if eight or fewer
p.7.2|lamp_peacock|props/lighting|Peacock lamp|.35|flame sockets
p.7.6|*lantern_pierced|props/lighting|Pierced brass lantern|.5|domed top, coloured glass, ring; mount ceiling
p.1.5,p.5.2|tiffin|props/tableware|Three-tier lunch tin|.3|steel, clamp handle; loose top tin
p.1.7|spice_box|props/kitchen|Round spice box|.22|seven little bowls with heaped spices, one layer per colour
p.3.2,p.5.6|thali|props/tableware|Thali platter with bowls|.35|empty bowls
p.5.1|ewer_mughal|props/tableware|Long-spouted brass ewer|.35|loose lid
p.5.3|mortar_granite|props/kitchen|Granite mortar|.25|loose pestle
p.5.4|chakla_belan|props/kitchen|Round board and rolling pin|.3|
p.5.5|ladles_brass|props/kitchen|Brass spoons and ladle on a rail|.4|hung in a row so that they hold together
|tandoor|props/kitchen|Clay oven (tandoor)|1.0|fire socket
|samosas|props/food|Plate of samosas|.28|
|flatbreads|props/food|Stack of flatbreads|.3|
|sweets_ladoo|props/food|Pyramid of round sweets|.25|
|mangoes|props/food|Basket of mangoes|.35|
p.5.8|basket_open|props/containers|Shallow bamboo basket|.45|
p.2.1|*tabla|props/instruments|Tabla pair|.5|laced skins, black centre spots, ring cushions
p.2.2|*sitar|props/instruments|Sitar|1.2|two gourds, curved frets
p.2.3|veena|props/instruments|Veena|1.3|dragon-head peg box, two gourds; lies on its gourds
p.2.4|dholak|props/instruments|Two-headed drum|.55|zigzag ropes with rings
p.2.5|harmonium|props/instruments|Harmonium|.6|keys, stops, bellows at the back
p.2.6|bansuri|props/instruments|Bamboo flute|.6|
p.2.7|manjira|props/instruments|Small cymbals|.12|
p.2.8|horn_curved|props/instruments|Curved brass horn|.9|stands on a small foot
p.3.1|bell_temple_indian|props/religious|Hanging temple bell|.5|chain; clapper is a part; mount ceiling
p.8.8|*parasol_royal|props/decor|Royal parasol|2.4|domed, bell fringe, on a pole with a foot
p.3.4|incense_pierced|props/religious|Pierced incense cup|.25|loose lid; smoke socket
p.1.6|dhoop_burner|props/religious|Footed resin burner|.25|coals, smoke socket
p.3.6|kalasha|props/religious|Pot with a coconut and leaves|.4|
p.3.7,p.7.8|wheel_dharma|props/religious|Eight-spoked wheel|.6|gilt bronze on a lotus foot
|singing_bowl|props/religious|Singing bowl on a cushion|.2|mallet as a loose part
p.1.8|finial_lotus_wood|props/decor|Carved lotus bud|.2|
|garland_marigold|props/decor|Marigold garland|.8|hangs in a loop; mount wall
p.6.1,p.6.5|chest_carved_indian|props/furniture|Carved wooden chest|.9|lid is a part
p.6.2|stool_mooda|props/furniture|Cane stool (mooda)|.45|hourglass weave
p.6.3|pouf_embroidered|props/furniture|Embroidered floor cushion|.5|eight wedges, mirror discs
p.6.4|screen_carved_indian|props/furniture|Carved three-panel screen|1.8|arched tops
|charpoy|props/furniture|Rope bed (charpoy)|1.9|turned legs, rope webbing
|*throne_lion_indian|props/furniture|Lion throne|1.6|lion arms, canopy-less high back, red cushion
|*jhoola|props/furniture|Carved swing seat|2.4|hangs on chains from a frame; the seat is a part
|table_low_inlay|props/furniture|Low table with a brass tray top|.6|eight-sided folding legs
p.6.6|box_betel|props/containers|Eight-sided brass box|.25|lid is a part
p.6.7|padlock_brass|props/hardware|Brass padlock with its key|.2|key hangs from the shackle
p.6.8|fan_hand_indian|props/decor|Painted hand fan|.4|
p.7.1|*statue_elephant|props/statues|Brass elephant with a saddle cloth|.35|walking
p.7.3|horse_terracotta|props/statues|Clay votive horse (Bankura)|.6|long neck, upright ears
p.7.5|horse_head_wood|props/statues|Carved horse head|.5|bridle and tassels
|*nandi|props/statues|Kneeling stone bull (Nandi)|1.8|garlands, bells, on a plinth
|*statue_ganesha|props/religious|Stone Ganesha|1.4|seated, trunk to the left, calm; mouse left out
|*statue_nataraja|props/religious|Dancing Shiva in a ring|1.5|bronze; plain ring with stylised flames cast in metal
|*statue_buddha_indian|props/religious|Seated sandstone Buddha|1.8|robe with fine folds, plain round halo
|statue_apsara|props/statues|Dancing temple figure|1.4|sandstone, in a long pleated skirt and jewels
p.8.1|katar|props/arms|Punch dagger|.4|
p.8.2|*talwar|props/arms|Curved sword with a disc pommel|.95|in its sheath; the sword is a part
p.8.3|shield_dhal|props/arms|Round steel shield|.6|four bosses, domed
p.8.4|spear_indian|props/arms|Spear with side lugs|2.2|
p.8.5|*gada|props/arms|Ribbed mace|.9|
p.8.6|axe_tabar|props/arms|Crescent axe|.8|engraved blade as a few deep lines
p.8.7|dagger_curved_indian|props/arms|Curved dagger|.4|
|chakram|props/arms|Throwing rings on a turban cone|.4|three steel rings
|helmet_indian|props/arms|Spiked helmet with a nose bar|.45|mail neck guard as a thick shell
|cart_bullock|props/vehicles|Bullock cart|3.2|wheels are parts
|rickshaw_cycle|props/vehicles|Cycle rickshaw|2.6|folding hood, wheels are parts
|*howdah|props/vehicles|Elephant saddle with a canopy|1.8|silver and gold, stands on its frame
|*rath_chariot|props/vehicles|Temple chariot|9.0|four big wheels as parts, tiered cloth-covered tower
|boat_ganges|props/vehicles|River boat with a canopy|7.0|mount water; oars as a loose part
|chess_elephants|props/games|Chess set with carved pieces|.45|elephants and camels; a few pieces only, on the board
|loom_spinning|props/tools|Spinning wheel (charkha)|.8|the wheel is a part
|hookah|props/decor|Water pipe|.8|coiled hose; smoke socket
|spice_sacks|props/market|Open sacks of spices|1.2|three rolled-down sacks with coloured cones, touching
e.1.1|column_fluted_red|architecture/orders|Red fluted column, complete|3.4|moulded base, bracket-ready plain cap
e.1.2,e.1.7|base_octagon|architecture/orders|Eight-sided column base with pointed leaves|.9|
e.1.3|capital_lotus_marble|architecture/orders|Marble lotus capital|.9|
e.1.4|*capital_elephants|architecture/orders|Capital of four elephant heads|1.0|
e.1.6|column_mughal|architecture/orders|Marble baluster column, complete|3.4|leafy vase base, faceted shaft
e.1.8,e.8.7|capital_brackets|architecture/orders|Capital with four scroll brackets|1.1|carries beams both ways
|*column_ashoka|architecture/monuments|Pillar with four lions|9.0|polished stone, bell capital, wheel frieze
e.1.5,e.8.4|*bracket_peacock|architecture/brackets|Peacock bracket|.9|wood; mount wall
e.3.6,e.8.3,p.4.5|*bracket_elephant|architecture/brackets|Elephant bracket|1.0|red sandstone; mount wall
e.3.8,p.4.1|bracket_wood_carved|architecture/brackets|Carved wooden brace with a hanging bud|.9|mount wall
e.2.1,p.4.4|*doorway_cusped_red|architecture/doors|Cusped arch doorway, red sandstone|3.0|nine lobes, leaf border; cut arch hidden behind the lobes
e.2.2,e.2.3|doorway_marble_pointed|architecture/doors|Marble doorway with a pointed arch|3.0|cut pointed
e.7.1|*door_panelled_indian|architecture/doors|Carved double door with bronze bosses|2.6|leaves are parts; cut
|door_haveli_blue|architecture/doors|Blue painted plank door|2.2|carved frame, chain latch; leaves are parts; cut
e.2.4|jali_star|architecture/windows|Star-pattern stone screen|1.8|red sandstone; repeated cut; cut rect
e.2.5|jali_flower|architecture/windows|Flower-pattern marble screen|1.8|cut rect
e.7.5|window_jali_pointed|architecture/windows|Pointed window with a lattice|1.6|cut pointed
e.5.6,e.7.4|window_shutters_indian|architecture/windows|Carved wooden window|1.5|lattice leaves are parts; cut
e.2.7,l.5.3|*jharokha|architecture/windows|Hanging window box (jharokha)|3.0|domed, three small arches, stepped corbel; mount wall
l.5.6,l.5.1|balcony_long|architecture/balconies|Long covered balcony|5.0|five arches, deep eave, corbels; mount wall
e.2.6,e.5.7|niche_cusped|architecture/interior|Cusped wall niche|1.6|sunk in a frame; mount wall
e.8.8|shrine_wall|architecture/interior|Small domed wall shrine|1.0|mount wall
e.3.2|awning_wood_indian|architecture/windows|Wooden eave on brackets|2.4|mount wall
e.3.4|railing_jali_red|architecture/stairs|Lattice railing, red sandstone|2.0|bud posts; repeats
e.3.5|railing_jali_marble|architecture/stairs|Lotus railing, marble|2.0|repeats
e.3.7|railing_curved_red|architecture/stairs|Bowed balustrade|2.0|for a balcony
e.4.1|finial_kalash|architecture/roofs|Brass finial (kalash)|1.0|
e.4.2,l.2.1|*chhatri|architecture/buildings|Domed kiosk (chhatri)|4.0|red, six columns, deep eave
l.2.2|chhatri_marble|architecture/buildings|Marble kiosk with a ribbed dome|5.0|eight cusped arches
e.4.4|dome_ribbed|architecture/roofs|Pumpkin dome|2.4|on a drum, lotus cap
l.2.5|*dome_marble|architecture/roofs|Great marble onion dome|12|
e.4.5|roof_bangla|architecture/roofs|Curved Bengal roof|3.0|drooping eaves, three finials
e.4.6|finial_lotus_stone|architecture/roofs|Stone lotus finial|1.0|
e.4.3|*roof_temple_tiers|architecture/roofs|Stepped temple hall roof|4.0|many thin tiers
e.4.7|eave_chajja|architecture/roofs|Deep stone eave (chajja)|3.0|sloping slab on small brackets; repeats
e.5.8,e.3.1|cornice_brackets|architecture/entablature|Bracketed cornice|3.0|repeats
e.5.2,e.8.2|frieze_flowers|architecture/entablature|Flower scroll frieze|1.5|repeats
e.5.1,e.8.5|medallion_lotus|architecture/reliefs|Lotus medallion|1.0|mount wall
e.5.3|panel_inlay|architecture/reliefs|Marble panel with inlaid flowers|1.4|one flowering plant; red, green and gold stones as flush raised shapes, a layer each
p.4.6|*panel_peacock|architecture/reliefs|Peacock relief|1.2|
e.6.7|frieze_elephants|architecture/temple|Plinth with a row of elephants|3.0|repeats
e.6.6|*spout_makara|architecture/carvings|Makara water spout|1.0|water socket; mount wall
e.6.1|floor_star_marble|architecture/floors|Star-pattern marble floor|3.0|square tile; two stones, a layer each
e.6.2|floor_sandstone_red|architecture/floors|Red sandstone floor|3.0|square tile
e.6.4|plinth_stepped_red|architecture/temple|Stepped pedestal|1.2|
e.7.2|*knocker_elephant|props/hardware|Elephant-head door ring|.3|ring is a part; mount wall
p.7.4|knocker_lion_indian|props/hardware|Lion-head door ring|.3|ring is a part; mount wall
e.7.6|bolt_brass|props/hardware|Sliding door bolt|.35|bolt is a sliding part; mount wall
e.7.8|bell_bracket|props/hardware|Door bell on a bracket|.5|bell is a part; mount wall
|wall_sandstone_red|architecture/walls|Red sandstone block wall|3.0|moulded base, thin string course; wall sockets
l.4.2|wall_arcaded_blind|architecture/walls|Wall with cusped blind arches|3.0|leaf-shaped battlements; wall sockets
|wall_plaster_blue|architecture/walls|Blue lime-plaster wall|3.0|worn stone foot, small lamp niches; wall sockets
|wall_marble_panelled|architecture/walls|Panelled marble wall|3.0|thin black outlines and a flower band; wall sockets
|post_corner_indian|architecture/posts|Red sandstone corner pier|3.1|the pack's corner post: post socket, .85 square, bud on top
l.4.8|wall_fort_red|architecture/walls|Fort wall with leaf battlements|5.0|6 m high, walkway; wall sockets
l.8.1,l.3.7|tower_fort|architecture/buildings|Round fort bastion|11|
l.1.4,l.8.6|*gate_fort|architecture/gates|Fort gate with spiked doors|13|leaves are parts; wall sockets
l.1.1,l.1.8|*gate_iwan|architecture/gates|Great arched portal|18|deep pointed vault, blind niches, slender corner towers
l.1.7|*gate_chhatris|architecture/gates|Gate with domed kiosks|12|balcony windows, arch
l.1.3,l.3.2|*gopuram|architecture/gates|Temple gate tower (gopuram)|26|seven tiers of small shrines and bold simple figures, barrel top with finials
l.3.1,l.3.5|*temple_nagara|architecture/buildings|Temple with a curved spire|22|clustered spire, ribbed crown stone, porch hall
l.3.8|temple_stepped|architecture/buildings|Temple with a stepped tower|16|
|*taj|architecture/buildings|Domed marble tomb|50|great dome, four kiosks, arched portals, on a terrace; its towers are left to minaret
l.3.4|minaret|architecture/buildings|Minaret|20|three balconies, kiosk on top
l.3.6|lamp_tower|architecture/monuments|Stone lamp tower|9.0|rows of brackets for lamps
|*stupa|architecture/buildings|Great stupa|24|dome, railing, umbrella mast, one carved gate
|torana_gate|architecture/gates|Carved gateway of a stupa|8.0|three curved beams on two posts
l.2.3|*palace_pavilion|architecture/buildings|Two-storey garden palace|14|
l.2.6|pavilion_bangla|architecture/buildings|Pavilion with a curved roof|9.0|
l.6.1,l.6.4|arcade_marble|architecture/town|Marble arcade, one bay|4.0|repeats every 3.5 m
l.6.2,l.6.5|colonnade_red|architecture/town|Red pillared hall, one bay|4.0|heavy brackets, flat eave; repeats every 3 m
l.4.4,l.4.1|*haveli|architecture/buildings|Carved merchant house|13|balconies on two storeys, corner building
l.4.3|facade_haveli_bay|architecture/walls|Courtyard front, one bay|8.0|two storeys of arches; repeats every 3 m
l.7.2,l.7.1|*stepwell_corner|architecture/town|Stepwell corner|9.0|zigzag stairs in tiers; fits stepwell_side; water socket at the bottom
l.7.5|stepwell_side|architecture/town|Stepwell side|9.0|repeats sideways
l.7.4|ghat_steps|architecture/town|River steps (ghat)|6.0|with a small platform; repeats sideways
l.7.7|*ghat_pavilion|architecture/town|Bathing pavilion on the river steps|8.0|
l.8.8|platform_star|architecture/temple|Star-shaped temple platform|8.0|
l.8.2|hall_barrel|architecture/buildings|Pillared hall with a barrel roof|9.0|
|market_stall_indian|props/market|Market stall with a cloth roof|2.6|empty counter with trays, patched canopy on poles
|well_indian|architecture/town|Village well with a pulley|2.4|rope and bucket as a part; water socket
""",
}


def rows(culture):
    for line in TABLE[culture].strip().splitlines():
        cells, tid, cat, name, size, note = line.split("|")
        yield [c for c in cells.split(",") if c], tid.lstrip("*"), tid[0] == "*", cat, name, float(size), note


def spec(culture):
    out = []
    for cells, tid, hero, cat, name, size, note in rows(culture):
        scale = next(s for s in (1, 2, 3, 5, 10, 20) if size*s >= .3 or s == 20)
        L = size*scale
        brief = (f"{NAMES[culture]}: {name[0].lower()+name[1:]}, about {size:g} m at its largest in real life" + (f", modelled {scale} times life size" if scale > 1 else "") + "."
                 + (f" {note[0].upper()+note[1:]}." if note else "") + (f" {KIT[culture]}." if cat.startswith("architecture") else ""))
        out.append({"id": tid, "category": cat, "culture": culture, "name": name, "brief": brief, "max_dim_m": [round(L*.75, 2), round(L*1.35, 2)],
                    "scale": scale, "cells": cells, "hero": hero, "refs": "2026-12-24"})
    assert len({t["id"] for t in out}) == len(out), culture
    return out


def main(*cultures):
    for c in cultures or TABLE:
        (ROOT / c).mkdir(exist_ok=True)
        f = ROOT / c / "types.json"
        old = {t["id"]: t for t in json.loads(f.read_text(encoding="utf-8"))} if f.exists() else {}
        new = spec(c)
        for t in new:
            if t["id"] in old and old[t["id"]]["category"] != t["category"]:   # moved to a better category: its folder goes along
                a, b = ROOT / c / old[t["id"]]["category"] / t["id"], ROOT / c / t["category"] / t["id"]
                if a.exists() and not b.exists(): b.parent.mkdir(parents=True, exist_ok=True); a.rename(b); print("moved", a.relative_to(ROOT), "->", b.relative_to(ROOT))
            d = ROOT / c / t["category"] / t["id"]; (d / "candidates").mkdir(parents=True, exist_ok=True)
            (d / "type.json").write_text(json.dumps(t, indent=1), encoding="utf-8")
        ids = {t["id"] for t in new}; gone = set(RETIRED.get(c, "").split())
        rest = [t for i, t in old.items() if i not in ids and i not in gone]
        f.write_text(json.dumps(new+rest, indent=1), encoding="utf-8")
        print(c, len(new), "types,", sum(t["id"] in old for t in new), "of them old;", "old ones not in the table:", " ".join(t["id"] for t in rest) or "none")


def refs(folder):
    from PIL import Image
    for c, sheets in SHEETS.items():
        out = ROOT / "_scratch/refs" / c; out.mkdir(parents=True, exist_ok=True)
        for k, name in sheets.items():
            im = Image.open(pathlib.Path(folder) / f"{name}.jpeg").convert("RGB"); s = im.width/8
            for r in range(8):
                for q in range(8):
                    im.crop((round(q*s), round(r*s), round((q+1)*s), round((r+1)*s))).resize((512, 512), Image.LANCZOS).save(out / f"{k}.{r+1}.{q+1}.jpg", quality=90)


def redone(t):
    """The promoted piece was made for the new brief: its meta.json names a candidate that has a tags block of its own."""
    d = ROOT / t["culture"] / t["category"] / t["id"]; m = d / "meta.json"
    if not m.exists(): return False
    c = json.loads(m.read_text(encoding="utf-8")).get("candidate") or json.loads(m.read_text(encoding="utf-8")).get("from")
    f = d / "candidates" / f"{c}.json"
    return f.exists() and "tags" in json.loads(f.read_text(encoding="utf-8"))


def left(*cultures):
    for c in cultures or TABLE:
        ts = spec(c); todo = [t for t in ts if not redone(t)]
        print(f"{c}: {len(ts)-len(todo)} of {len(ts)} done")
        for hero in (True, False): print("  " + ("hero: " if hero else "rest: ") + " ".join(f"{t['category']}/{t['id']}" for t in todo if t["hero"] == hero))


if __name__ == "__main__":
    a = sys.argv[1:]
    {"refs": refs, "left": left}[a[0]](*a[1:]) if a and a[0] in ("refs", "left") else main(*a)
