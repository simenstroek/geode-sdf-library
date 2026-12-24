"""Extra types that fill gaps in the culture packs, designed without reference sheets (user, 24 Dec 2026: "keep expanding these sets using your best judgment").
  python tools/expansion_types.py    add them to <culture>/types.json and create the type folders (types already there are left alone)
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
eagle_perched|animals|Perched eagle|1.0|on a dead branch, wings half folded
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
kiwi_bird|animals|Kiwi|.45|probing the ground with its bill
tuatara_rock|animals|Tuatara on a rock|.6|spiny crest, resting
kaka_parrot|animals|Kaka parrot|.45|on a branch with one foot raised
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
*orca_leaping|animals|Leaping orca|3.0|arched body, tall fin, on a low rock-like base
raven_perched|animals|Raven on a post|.8|glossy, beak half open, shaggy throat
salmon_fresh|animals|Salmon|.8|spawning male, hooked jaw, red flanks
beaver_lodge|animals|Beaver on its lodge|1.6|pile of branches and mud, one beaver on top
sea_otter|animals|Sea otter with a shell|1.0|on its back, paws on its chest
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
*warrior_zulu|people|Zulu warrior|1.8|standing with shield and spear, fur bands, headband
*drummer_djembe|people|Djembe drummer|1.7|standing, drum between the knees, patterned robe
*woman_water_jar|people|Woman with a water jar|1.9|jar on her head, wrapped bright cloth, beads
*lion_resting|animals|Resting lion|2.2|lying, head up, full mane
*elephant_walking|animals|Elephant|4.0|walking, ears spread, tusks
*canoe_market|vehicles|Market canoe|4.5|dugout loaded with baskets, jars and cloth
giraffe_standing|animals|Giraffe|4.5|patterned coat, long legs, gentle bend of the neck
zebra_standing|animals|Zebra|2.2|bold stripes, short mane
crocodile_basking|animals|Crocodile|3.0|flat on its belly, jaws open, ridged back
camel_loaded|animals|Loaded camel|2.8|salt slabs and rugs on a wooden saddle, tassels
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
*warrior_eagle|people|Eagle warrior|1.8|beak helmet framing the face, feather suit, club and shield
*mariachi_guitar|people|Mariachi guitarist|1.8|big sombrero, studded suit, playing a guitar
*woman_andean_llama|people|Andean woman with spindle|1.6|layered skirt, bowler hat, striped carrying cloth
*llama_loaded|animals|Loaded llama|1.8|ear tassels, striped saddlebags
*skeleton_catrina|statues|Elegant skeleton lady (Catrina)|1.7|flowered hat, long dress, painted skull
*boat_reed|vehicles|Reed boat|4.5|bundled reeds, upturned ends, puma head at the bow
jaguar_prowling|animals|Prowling jaguar|2.0|low, spotted, one paw forward
macaw_perched|animals|Scarlet macaw|.9|on a branch, long tail
condor_wings|animals|Condor|2.6|on a rock with wings open, white ruff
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
*seer_volva|people|Seeress with a staff|1.7|hooded blue cloak, catskin gloves, iron staff
*ship_longship|vehicles|Longship|12|clinker hull, dragon prow, row of shields, furled striped sail, oars
*wolf_howling|animals|Howling wolf|1.6|sitting on a rock, head thrown back
raven_pair|animals|Two ravens on a branch|.9|one calling, one watching
horse_fjord|animals|Fjord horse|2.1|stocky, short standing mane, braided halter
reindeer_standing|animals|Reindeer|2.0|wide antlers, thick neck fur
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
*warrior_woad|people|Painted Celtic warrior|1.8|limed spiky hair, blue body paint, torc, long shield, sword
*druid_staff|people|Druid|1.75|hooded white robe, oak staff, golden sickle
*queen_chariot|people|Warrior queen|1.75|long red hair, tartan cloak, spear and torc
*chariot_war|vehicles|War chariot|3.0|light open wicker sides, two spoked wheels, pole and yoke
*stag_antlered|animals|Red stag|2.2|great antlers, head turned
*horse_chalk_rearing|animals|Rearing horse|2.4|plaited mane, bronze harness discs
hound_wolfhound|animals|Irish wolfhound|1.2|rough coat, standing alert, bronze collar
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


def main():
    for c, text in T.items():
        f = ROOT / c / "types.json"
        ts = json.loads(f.read_text(encoding="utf-8")); have = {t["id"] for t in ts}; n = 0
        for line in text.strip().splitlines():
            i, cat, name, size, note = line.split("|"); hero = i[0] == "*"; i = i.lstrip("*"); size = float(size)
            if i in have: print("already there:", c, i); continue
            scale = next(s for s in (1, 2, 3, 5, 10, 20) if size*s >= .3 or s == 20); L = size*scale
            t = {"id": i, "category": cat if cat.startswith("architecture/") else "props/"+cat, "culture": c, "name": name,
                 "brief": f"{c.replace('_', ' ').title()}: {name[0].lower()+name[1:]}, about {size:g} m at its largest in real life" + (f", modelled {scale} times life size" if scale > 1 else "") + f". {note[0].upper()+note[1:]}.",
                 "max_dim_m": [round(L*.7, 2), round(L*1.4, 2)], "scale": scale, "cells": [], "hero": hero}
            ts.append(t); n += 1
            d = ROOT / c / t["category"] / i; (d / "candidates").mkdir(parents=True, exist_ok=True)
            (d / "type.json").write_text(json.dumps(t, indent=1), encoding="utf-8")
        f.write_text(json.dumps(ts, indent=1), encoding="utf-8"); print(c, "+", n, "=", len(ts))


if __name__ == "__main__": main()
