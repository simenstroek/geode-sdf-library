"""Extra types that fill gaps in the culture packs, designed without reference sheets (user, 24 Dec 2026: "keep expanding these sets using your best judgment").
  python tools/expansion_types.py    add them to <culture>/types.json and create the type folders (types already there are left alone)
No living people or animals, statues only (user, 24 Dec 2026).
One line per type: id | category (props/ is added unless it starts with architecture/) | name | real size in metres (largest side) | note. * = hero."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
T = {
"korean": """
*warrior_armoured|people|Joseon armoured guard|1.8|standing with a spear, brass-studded coat, plumed helmet
*woman_hanbok|people|Woman in hanbok|1.65|short jacket, full bell skirt, braided bun with hairpin
*tiger_sitting|animals|Folk-painting tiger|1.3|sitting, round eyes, bold stripes, friendly face
*palanquin|vehicles|Palanquin (gama)|2.6|lattice windows, curved roof with tassels, two carrying poles
*ship_turtle|vehicles|Turtle ship|9|spiked plank roof, dragon head, oars, gun ports
throne_folding_screen|furniture|Royal throne|2.4|red and gold carved seat on a stepped platform
desk_writing_low|furniture|Low scholar's desk|.8|upturned ends, two small drawers
bookcase_open|furniture|Open bookshelf (sabang takja)|1.5|four open shelves on slim posts, books bound with thread
bow_horn|weapons|Horn bow and quiver|1.2|strong recurve, painted limbs, quiver with arrows
sword_ring_pommel|weapons|Ring-pommel sword|1.0|dragon in the ring, scabbard beside it
polearm_woldo|weapons|Crescent polearm (woldo)|2.4|broad curved blade with a dragon mouth collar
kimchi_dish|food|Kimchi dish|.16|folded cabbage leaves with red pepper in a small bowl
rice_cakes_plate|food|Plate of rice cakes|.25|songpyeon and layered tteok on a footed wooden plate
table_feast|food|Set meal table|.9|soban table with rice, soup bowls, side dishes, spoon and chopsticks
kite_shield|toys|Shield kite with reel|.6|hole in the middle, painted, wooden reel
pole_village_guardian|monuments|Village guardian pole pair (jangseung)|2.6|two carved grimacing faces with hats
well_stone|garden|Stone village well|1.4|square stone curb, wooden frame, bucket on a rope; water socket
carrier_jige|travel|A-frame carrier (jige)|1.3|forked wood frame with straw straps, load of firewood
""",
"native_american": """
*warrior_plains|people|Plains warrior|1.8|standing, feather bonnet, beaded shirt, lance
*woman_weaver|people|Weaver at her loom|1.5|kneeling, upright loom with a half-finished striped rug
*bison_standing|animals|Bison|3.0|heavy hump, shaggy head and beard, short horns
*horse_painted|animals|Painted war horse|2.4|standing, painted hand and ring marks, feather in the mane, hide saddle pad
loom_upright|workshop|Upright rug loom|2.0|two posts, patterned rug half woven, comb and shuttle
bonnet_feather|clothing|Feather bonnet on a stand|1.2|fan of feathers, beaded brow band, long trail
drum_powwow|instruments|Large powwow drum|1.0|low drum on a frame with four posts, beaters on top
travois|vehicles|Travois|3.4|two crossed poles, netted platform, tied bundles
corn_ears_braided|food|Braided coloured corn|.7|hanging braid of ears in blue, red, white and yellow
corn_bean_squash|food|Corn, beans and squash|.6|harvest pile in a shallow basket
rack_meat_drying|camp|Meat drying rack|2.0|pole frame with thin strips of meat
fire_camp_ring|camp|Camp fire ring|1.0|stones, laid logs, forked stick; fire socket
backrest_willow|furniture|Willow backrest|1.4|rods strung together, leaning on a tripod, hide draped over it
doll_corn_husk|toys|Corn husk doll|.2|no face, husk dress, little basket
lacrosse_stick|toys|Lacrosse stick and ball|1.1|curled wooden hoop with net, hide ball
trail_marker_cairn|monuments|Stone cairn|1.2|balanced flat stones
petroglyph_rock|monuments|Rock with carvings|1.6|boulder with pecked spirals, sheep and hands
""",
"maori": """
*warrior_haka|people|Warrior in haka pose|1.8|wide stance, tongue out, flax skirt, taiaha in hand
*woman_cloak|people|Woman in a feather cloak|1.7|standing, cloak with patterned border, huia feathers in her hair
*waka_whole|vehicles|War canoe|9|complete hull with carved prow and tall stern post, thwarts, lashed side strakes
*moa_standing|animals|Moa|2.6|giant flightless bird, thick legs, long neck
hangi_oven|kitchen|Earth oven (hangi)|1.4|hot stones, baskets of food, mats and earth pushed aside; steam socket
kumara_basket|food|Basket of kumara|.45|purple and red sweet potatoes in a flax basket
fish_dried_line|food|Dried fish on a line|1.4|split fish and eels on a pole between two posts
shellfish_pile|food|Paua and mussels in a kete|.4|open shells with blue-green inside
cloak_feather|clothing|Feather cloak on a stand|1.4|dense feather rows, geometric taniko border
skirt_piupiu|clothing|Flax skirt (piupiu)|.8|rolled strands with dark bands, hanging from a woven belt
poi_pair|toys|Pair of poi|.4|flax balls on plaited cords
kite_bird|toys|Bird kite (manu)|2.0|reed frame, bark cloth wings, carved mask head
tattoo_chisel_set|tools|Tattoo chisel set|.3|bone combs on handles, small mallet, pigment pot
loom_weaving_pegs|workshop|Cloak weaving pegs|1.2|two carved pegs with a half-woven cloak hanging between
fern_tree|plants|Silver fern tree|3.0|scaly trunk, crown of arching fronds
""",
"first_nations": """
*fisher_harpoon|people|Harpoon fisher|1.8|standing with a raised harpoon, cedar hat and cape
*woman_basket|people|Woman weaving a basket|1.2|sitting, cedar bark strips around her
*bear_salmon|animals|Bear with a salmon|2.0|standing in a fishing stance, fish in its jaws
chest_carved_chief|furniture|Carved chief's seat|1.6|bentwood settle with painted crest back and sides
bowl_feast_large|kitchen|Great feast dish|1.8|wolf-shaped trough on low feet with two ladles
box_cooking_stones|kitchen|Cooking box with hot stones|.7|bentwood box, tongs, stones; steam socket
salmon_smoked_bundle|food|Smoked salmon bundle|.5|split sides tied with cedar cord
berries_basket|food|Basket of berries|.3|salal and salmonberries in a cedar basket
cloak_cedar|clothing|Cedar bark cape on a stand|1.0|twined rows, fur edge
staff_talking|ceremonial|Speaker's staff|1.8|carved figures up the shaft, copper band
canoe_adzing|workshop|Half-carved canoe log|4.0|log with one end shaped, wedges, adze and chips
loom_chilkat|workshop|Fringed blanket loom|1.6|two posts and a beam, half-woven curved design, warp hanging free
cedar_tree_stump|plants|Giant cedar stump|2.6|flared roots, springboard notches, young tree growing on top
""",
"african": """
*drummer_djembe|people|Djembe drummer|1.7|standing, drum between the knees, patterned robe
*lion_resting|animals|Resting lion|2.2|lying, head up, full mane
*elephant_walking|animals|Elephant|4.0|walking, ears spread, tusks
*canoe_market|vehicles|Market canoe|4.5|dugout loaded with baskets, jars and cloth
tree_baobab|plants|Baobab tree|7.0|huge swollen trunk, stubby crown of branches with small leaf tufts
stall_market|trade|Market stall|2.6|pole frame, cloth roof, baskets of peppers, grain and yams
hive_beekeeper|farming|Log beehive in a fork|1.4|hollow log with bark cover hung on a forked post
termite_mound|nature|Termite mound|2.4|ribbed red earth towers
bowl_injera|food|Shared injera platter|.6|flat bread with heaps of stew on a woven table
yams_bundle|food|Bundle of yams|.6|tied tubers with rough skin
stool_king_golden|furniture|Gilded royal stool|.7|curved seat, pierced middle, small bells on the side
umbrella_royal|ceremonial|Royal umbrella|2.6|wide velvet top with fringed edge, gold finial figure
""",
"latin_american": """
*llama_loaded|animals|Loaded llama|1.8|ear tassels, striped saddlebags
*skeleton_catrina|statues|Elegant skeleton lady (Catrina)|1.7|flowered hat, long dress, painted skull
*boat_reed|vehicles|Reed boat|4.5|bundled reeds, upturned ends, puma head at the bow
cactus_agave|plants|Agave plant|1.6|thick spined leaves in a rosette
cactus_nopal|plants|Prickly pear|2.0|flat pads with red fruit and flowers
altar_ofrenda|religious|Day of the Dead altar|2.0|three steps, marigold arch, sugar skulls, bread, candles; flame sockets
skull_sugar|decor|Painted sugar skull|.2|icing flowers and dots
pinata_star|toys|Star pinata|.9|paper-fringed ball with five cones and streamers
tacos_plate|food|Plate of tacos|.3|three folded tortillas, filling, lime wedge
tamales_steamer|food|Pot of tamales|.4|husk-wrapped bundles standing in a clay pot
bench_park_iron|furniture|Plaza bench|1.8|cast iron scrolls and wooden slats
hammock_woven|furniture|Hammock on posts|3.0|striped cloth with fringe between two posts
""",
"norse": """
*warrior_viking|people|Viking warrior|1.85|mail shirt, round shield, axe, braided beard
*shieldmaiden|people|Shield-maiden|1.75|sword drawn, braids, fur collar, painted shield
*ship_longship|vehicles|Longship|12|clinker hull, dragon prow, row of shields, furled striped sail, oars
*wolf_howling|animals|Howling wolf|1.6|sitting on a rock, head thrown back
goat_yule_straw|decor|Straw yule goat|1.0|bound straw, red ribbons, curled horns
throne_bear_hide|furniture|Bench with bear hide|1.8|heavy carved bench, whole hide with head draped over it
bed_box_carved|furniture|Carved ship bed|2.1|crossed animal-head posts, furs
table_feast_long|furniture|Feast table|2.6|trestle table with roast, bread, horns and candles; flame sockets
roast_boar_spit|food|Boar on a spit|1.8|on forked irons over laid logs; fire socket
bread_flat_stack|food|Flatbreads and cheese|.4|round breads with a hole, cheese wedge on a board
fish_stockfish_rack|food|Stockfish rack|2.6|A-frame with rows of dried cod
hnefatafl_board|toys|Hnefatafl game|.45|square board, king and guards of amber and bone
anvil_stump|workshop|Anvil on a stump|.9|small Norse anvil, hammer and tongs leaning
barrow_burial|monuments|Ship-shaped stone setting|6.0|standing stones in a pointed oval on grass
""",
"celtic": """
*chariot_war|vehicles|War chariot|3.0|light open wicker sides, two spoked wheels, pole and yoke
*stag_antlered|animals|Red stag|2.2|great antlers, head turned
*horse_chalk_rearing|animals|Rearing horse|2.4|plaited mane, bronze harness discs
boar_bronze|statues|Bronze boar figure|.6|high bristle crest, patterned flanks
salmon_knowledge|statues|Carved salmon stone|.9|curled fish in low relief with spirals
currach_boat|vehicles|Hide boat (currach)|3.6|tarred hide over ribs, bench, two oars
tree_oak_mistletoe|plants|Old oak with mistletoe|6.0|thick gnarled trunk, wide crown, pale balls of mistletoe
tree_clootie|plants|Wishing thorn tree|3.0|bent hawthorn hung with cloth strips
well_holy|garden|Stone holy well|2.0|small corbelled well house, steps, offerings; water socket
wicker_figure|monuments|Wicker figure|4.0|tall woven man of willow on a wooden frame
feast_joint_platter|food|Roast joint on a platter|.5|bone-in pork, apples, herbs
bread_soda|food|Soda bread and butter|.35|round loaf cut with a cross, butter dish
loom_warp_weighted|workshop|Warp-weighted loom|2.0|leaning posts, checked cloth, ring weights
mask_antlered_god|masks|Antlered god mask|.8|bronze face, torc, stag antlers
""",
}


# Round 2: objects, buildings, plants and statues
T2 = {
"korean": """
*statue_buddha_seated|statues|Seated stone Buddha|2.4|calm face, robe folds, lotus throne, halo behind
*pagoda_stone|architecture/buildings|Three-storey stone pagoda|6.0|stepped eaves, reliefs on the base, tall finial
*gate_palace|architecture/buildings|Palace gate tower|9.0|stone base with an arched passage, two-tiered painted wooden pavilion
statue_guardian_official|statues|Stone tomb official|2.2|standing figure in a court hat holding a tablet, simple block carving, mossy
totem_sotdae_birds|monuments|Village bird poles (sotdae)|3.6|slim poles with carved wooden ducks on top
shop_potter_kiln|workshop|Climbing kiln|5.0|row of clay domes up a slope, fire mouth, side doors, jars outside; fire and smoke sockets
stand_jars_jangdokdae|garden|Terrace of onggi jars|2.6|stone platform with nine jars of three sizes, lids, one straw rope
tree_pine_twisted|plants|Twisted red pine|4.5|bent orange trunk, flat cloud-like needle pads
tree_plum_blossom|plants|Plum tree in blossom|3.0|dark angular branches, small pink flowers
swing_wooden|toys|Tall rope swing|4.0|two poles with a crossbar, coloured cloth, footboard
board_yutnori|toys|Yut sticks and board|.5|four half-round sticks, cloth board with dots and pieces
drum_big_stand|instruments|Great court drum on a stand|2.6|painted barrel in a red and gold frame with dragon heads
bells_pyeonjong|instruments|Rack of bronze bells|2.8|two rows of eight bells, carved stand with ducks and lions
cart_ox_korean|vehicles|Ox cart|3.2|two solid wheels, plank bed, load of rice sacks, no ox
tea_set|tableware|Celadon tea set|.5|teapot, cooling bowl and four cups on a wooden tray
bibimbap_stone|food|Stone bowl of bibimbap|.22|rice topped with sorted vegetables, beef and a fried egg
""",
"native_american": """
*totem_serpent_mound|monuments|Feathered serpent stone|2.2|upright carved slab with a coiled horned serpent
*house_earth_lodge|architecture/buildings|Earth lodge|7.0|domed sod roof, log entrance passage, smoke hole; smoke socket
*cliff_dwelling|architecture/buildings|Cliff dwelling|8.0|square and round stone rooms under a rock overhang, ladders, small T doors
hogan_log|architecture/buildings|Log hogan|5.0|cribbed eight-sided logs, mud dome, blanket door
sweat_lodge|architecture/buildings|Sweat lodge|2.6|low willow dome under hides, stone pit in front; fire and steam sockets
tower_grain_chickee|architecture/buildings|Open palm-thatch platform house|4.5|cypress posts, raised floor, steep palmetto roof
carving_eagle_wood|statues|Carved wooden eagle|1.2|spread wings, feather rows cut with a gouge, on a stump
figurine_storyteller|ceramics|Clay storyteller figurine|.3|seated clay figure with small ones on its lap, painted in black and terracotta
fetish_bear_stone|statues|Stone bear fetish|.12|small turquoise bear with an inlaid arrow line and a tied bundle
trading_post_counter|trade|Trading post counter|2.2|plank counter with beads, kettles, blankets and a scale
cactus_saguaro|plants|Saguaro cactus|4.5|ribbed trunk with three arms, white flowers on the tips
tree_cottonwood_burial|plants|Old cottonwood|5.5|thick furrowed trunk, spreading crown of small leaves
tumbleweed|plants|Tumbleweed|.7|ball of fine tangled branches
corn_grinding_bin|kitchen|Row of grinding bins|2.0|three slab-lined bins with metates, manos and corn meal baskets
fry_bread_plate|food|Fry bread and berries|.3|golden puffed bread on a plate, berry preserve as a thick spread
""",
"maori": """
*statue_tiki_large|statues|Standing tiki figure|2.2|carved ancestor, hands on the belly, spiral thighs, paua eyes, on a post
*pa_terraced_hill|architecture/buildings|Fortified hill village (model)|9.0|terraced hill with palisades, small houses and a gateway
*bridge_carved|architecture/bridges|Carved footbridge|5.0|log beams, plank deck, carved posts at both ends
statue_whale_rider|statues|Carved whale with rider|1.8|wooden gable carving of a figure on a whale, spiral eyes
carving_manaia_door|statues|Carved manaia panel|1.4|bird-headed figure in profile, pierced, deep spirals
storage_pit_kumara|architecture/buildings|Kumara storage pit|3.0|sunken store with a low earth-covered gable roof and a tiny door
cooking_house|architecture/buildings|Open cooking shelter|3.6|log walls, thatch, stacked firewood; smoke socket
stone_mauri_garden|garden|Garden stone figure|.7|rough volcanic stone with a simple carved face, half in the soil
garden_kumara_mounds|farming|Kumara garden mounds|2.8|rows of little mounds with leafy vines, low wind fence
tree_kauri|plants|Kauri tree|8.0|huge straight pale trunk, crown high up on thick branches
tree_pohutukawa|plants|Pohutukawa in flower|5.0|gnarled leaning trunk, dark leaves, red brush flowers
bush_flax_harakeke|plants|Flax bush|2.0|fan of long sword leaves, tall flower stalks
driftwood_log|nature|Driftwood log|2.6|bleached, twisted, with a root plate and shells
gong_war_pahu|instruments|Hanging wooden gong (pahu)|2.2|long hollowed slab hung from a frame, with a beater
drum_canoe_anchor|fishing|Stone anchor with rope|.8|grooved boulder in plaited lashing, coil of rope
bread_rewena|food|Rewena bread and butter|.35|round potato bread, cut, on a flax mat
""",
"first_nations": """
*house_longhouse_painted_big|architecture/buildings|Great feast house|9.0|six-beam front, painted thunderbird over the whole gable, two corner figures
*pole_mortuary|monuments|Memorial pole with box|6.0|carved pole that carries a painted chest front at the top
*statue_bear_mother|statues|Carved argillite bear group|.4|black slate carving of a bear holding a small figure, polished
*canoe_grave_house|monuments|Small carved grave house|2.4|low plank house with a painted front and a standing carved raven
statue_orca_carved|statues|Carved cedar orca|1.6|leaping whale with a pierced fin, painted in black, red and white, on a post
statue_watchmen|statues|Three watchmen figures|1.4|small carved men with tall ringed hats sitting side by side on a beam
weir_fish|fishing|Fish weir|4.0|stakes and woven panels in a V with a trap box at the point
rake_eulachon|fishing|Herring rake|1.8|long paddle with a row of bone teeth
house_pit_interior|architecture/buildings|Pit house|6.0|earth-covered low cone, notched log ladder through the smoke hole
inukshuk_stone|monuments|Stone marker figure|2.0|stacked flat stones in the shape of a person
igloo_snow|architecture/buildings|Snow house|3.6|spiral snow blocks, entrance tunnel, ice window
sled_dog_loaded|vehicles|Loaded dog sled|2.8|runners, handlebar, lashed furs and boxes, no dogs
kayak_skin|vehicles|Skin kayak|4.6|slim hull with seams, cockpit ring, paddle and harpoon on deck
lamp_stone_oil|lighting|Stone oil lamp|.5|half-moon soapstone bowl, moss wick; flame socket
tree_cedar_giant|plants|Giant red cedar|8.0|flared fluted trunk, drooping flat branches
bannock_pan|food|Bannock in a pan|.35|round pan bread cut in wedges, small dish of berries
""",
"african": """
*statue_nok_head|statues|Terracotta head|.5|hollow clay head with triangle eyes, hair buns, chipped edge
*statue_leopard_bronze|statues|Bronze leopard|.8|standing, punched ring spots, collar, royal casting
*obelisk_aksum|monuments|Carved stele|9.0|tall granite slab carved like a many-storeyed house with a false door
*church_rock_hewn|architecture/buildings|Rock-hewn church|7.0|cross-shaped block standing in its pit, windows, steps
*great_wall_zimbabwe|architecture/buildings|Curved granite enclosure with tower|8.0|dry stone wall with chevron band, conical tower inside
pyramid_nubian|architecture/buildings|Steep Nubian pyramid|7.0|steep steps, offering chapel with pylon in front
statue_zimbabwe_bird|statues|Soapstone bird on a column|1.6|upright bird, plain planes, zigzag collar
statue_colon_figure|statues|Painted wooden figure|.6|carved man in a hat and shirt, flat bright paint, square base
house_painted_ndebele|architecture/buildings|Painted homestead|6.0|white walls with bold black-lined colour shapes, courtyard gate
canoe_dugout_plain|vehicles|River dugout and paddle|4.0|adzed hull, seat plank, fish basket
bellows_furnace|workshop|Clay iron furnace|1.8|tall clay shaft with pot bellows and air pipes; fire and smoke sockets
dye_pits|workshop|Indigo dye pits|2.8|three round clay rims, poles, hanging blue cloths; dye sockets
well_desert|garden|Desert well|2.4|forked posts with a pulley, stone rim, leather bucket; water socket
tree_acacia_umbrella|plants|Umbrella acacia|5.0|slim forked trunk, wide flat crown
tree_banana|plants|Banana plant|3.0|torn broad leaves, hanging bunch with its purple bud
couscous_tagine|food|Tagine with couscous|.4|open clay pot, vegetables and meat on grain, cone lid beside it
""",
"latin_american": """
*statue_moai|statues|Moai|5.0|long stone head and torso, heavy brow, red topknot
*head_olmec|statues|Colossal stone head|2.6|round basalt face, broad nose, tight helmet with bands
*statue_chacmool|statues|Reclining offering figure (chacmool)|1.5|leaning back on its elbows, knees up, head turned, bowl on the belly
*church_colonial|architecture/buildings|Whitewashed village church|8.0|two bell towers, carved stone portal, dome
*ballcourt_ring|architecture/buildings|Ball court wall with ring|5.0|sloping wall, carved stone ring high up, relief panels
statue_atlante|statues|Warrior column figure|4.0|four stacked drums, feather headdress, butterfly breastplate
calendar_stele|monuments|Carved stele with altar|3.2|ruler in high relief, invented signs, round altar in front
chinampa_garden|farming|Floating garden plot|3.2|reed-edged bed with maize, squash and flowers, willow stakes
trapiche_mill|workshop|Sugar cane mill|2.6|three upright wooden rollers, long turning beam, cane bundle
still_mezcal|workshop|Copper still|2.0|copper pot and coil in a brick stove, clay jars; fire socket
kiosk_plaza|architecture/buildings|Plaza bandstand|6.0|eight-sided raised floor, iron columns, curved roof
house_colourful|architecture/buildings|Painted colonial house front|6.0|coloured plaster, tiled roof, balcony, tall door, flower pots
cross_roadside|religious|Roadside shrine|1.8|small tiled niche on a post, flowers, candles; flame sockets
tree_ceiba|plants|Ceiba tree|7.0|spined trunk with great buttress roots, layered crown
palm_coconut|plants|Coconut palm|5.5|curved ringed trunk, long fronds, coconuts
churros_chocolate|food|Churros with chocolate|.3|ridged sugared sticks in paper, a clay cup; chocolate socket
""",
"norse": """
*statue_odin_throne|statues|Wooden Odin on his seat|2.6|one-eyed carved god with spear and two carved ravens, dark wood
*statue_thor_goats|statues|Bronze Thor figure|.4|seated casting holding his hammer with both hands, cone hat
*hall_mead|architecture/buildings|Chieftain's mead hall|10.0|high shingled roof, carved gables with dragons, wide door with posts
*boathouse_naust|architecture/buildings|Boathouse|7.0|low stone walls, turf roof, open gable to the slipway
smithy_forge|workshop|Forge with hood|2.2|stone hearth, bellows, water trough, tool rack; fire and smoke sockets
house_storage_stabbur|architecture/buildings|Raised storehouse (stabbur)|4.5|log house on stone-capped posts, overhanging carved upper floor
bridge_log|architecture/bridges|Log bridge|5.0|three trunks, plank deck, rough rails, stone ends
well_sweep|garden|Well with sweep pole|4.0|forked post, long balanced pole with a stone, plank curb; water socket
statue_serpent_wood|statues|Carved world serpent|1.6|coiled wooden snake biting its tail, scale pattern
stone_troll|statues|Troll turned to stone|2.6|hunched mossy boulder with a big-nosed face and folded arms
rune_staff_hanging|decor|Woven wall hanging|1.8|long narrow tapestry of ships and trees on a rod, fringe
cart_oseberg|vehicles|Carved ceremonial wagon|3.4|boat-shaped body on carved cradles with heads, four wheels, shaft
ski_pair_poles|travel|Wooden skis with pole|2.0|long pointed skis, leather bindings, one pole
drinking_horn_stand|tableware|Horn on an iron stand|.4|silver rim and tip, twisted stand; ale socket
tree_spruce_snow|plants|Snow-laden spruce|5.0|layered drooping branches with thick snow pads
porridge_bowl|food|Bowl of porridge with butter|.25|wooden bowl, thick barley porridge, butter eye, spoon standing in it
""",
"celtic": """
*statue_warrior_stone|statues|Stone warrior|2.0|carved pillar figure with torc, moustache and arms crossed over a sword
*statue_janus|statues|Two-faced stone figure|1.0|back-to-back heads with pointed chins on one block, crossed arms
*cauldron_gundestrup|statues|Silver relief cauldron|.7|panels with gods and beasts in high relief, own design
*passage_tomb|architecture/buildings|Passage tomb|9.0|round grass mound with a white quartz front, carved entrance stone, roof box
*abbey_ruin|architecture/buildings|Ruined abbey window wall|8.0|tall pointed window with broken tracery, ivy, fallen blocks
statue_head_three_faced|statues|Three-faced stone head|.4|one round head with three faces, slit mouths
clochan_beehive|architecture/buildings|Beehive stone hut|3.6|corbelled dry stone dome, low square door
castle_tower_house|architecture/buildings|Tower house|9.0|narrow stone keep, corner turrets, small windows, crow-stepped gable
stile_wall|architecture/walls|Dry stone stile|3.0|field wall with stepping stones through it, wooden gate beside; wall sockets; 2.6 m kit thickness .5
kiln_corn_drying|farming|Corn-drying kiln|2.4|stone bowl with a flue and straw cover; fire socket
haystack_rick|farming|Roped hay rick|2.8|rounded stack on a stone base, ropes with stones
peat_stack|farming|Peat stack and spade|2.0|turf bricks in a herringbone pile, winged spade, creel basket
cup_hoard_gold|decor|Gold hoard in a pot|.6|torcs, coins, cups and a small golden boat spilling from a jar
tree_yew_ancient|plants|Ancient hollow yew|5.0|split red-brown trunk you can look through, dark crown, red berries
rowan_berries|plants|Rowan tree with berries|3.6|slim stems, feathered leaves, red clusters
oatcakes_honey|food|Oatcakes with honey|.35|stack of cakes, comb of honey, wooden dipper
""",
}


def main():
    for c, text in [*T.items(), *T2.items()]:
        f = ROOT / c / "types.json"
        ts = json.loads(f.read_text(encoding="utf-8")); have = {t["id"] for t in ts}; n = 0
        for line in text.strip().splitlines():
            i, cat, name, size, note = line.split("|"); hero = i[0] == "*"; i = i.lstrip("*"); size = float(size)
            if i in have: continue
            scale = next(s for s in (1, 2, 3, 5, 10, 20) if size*s >= .3 or s == 20); L = size*scale
            t = {"id": i, "category": cat if cat.startswith("architecture/") else "props/"+cat, "culture": c, "name": name,
                 "brief": f"{c.replace('_', ' ').title()}: {name[0].lower()+name[1:]}, about {size:g} m at its largest in real life" + (f", modelled {scale} times life size" if scale > 1 else "") + f". {note[0].upper()+note[1:]}.",
                 "max_dim_m": [round(L*.7, 2), round(L*1.4, 2)], "scale": scale, "cells": [], "hero": hero}
            ts.append(t); n += 1
            d = ROOT / c / t["category"] / i; (d / "candidates").mkdir(parents=True, exist_ok=True)
            (d / "type.json").write_text(json.dumps(t, indent=1), encoding="utf-8")
        f.write_text(json.dumps(ts, indent=1), encoding="utf-8"); print(c, "+", n, "=", len(ts))


if __name__ == "__main__": main()
