"""Prompts for reference sheets (8 x 8 things) of the everyday, food and vehicles types that wait for a redo.
Writes _brief/EVERYDAY_SHEETS.md, which also says which type is in which cell. Do not run it again once sheets exist: cells would move."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
STYLE = """One square image, 2048 x 2048: a contact sheet of exactly 64 separate {what} in an even grid of 8 columns and 8 rows, plain flat dark grey background (#333333). Each object is whole, alone and centred in its own cell with clear space around it, about the same size as the others, seen from the front and slightly above at a three-quarter angle.
Style, the same for all: high-quality realistic 3D product render, true proportions, real materials and believable construction, clean crisp shapes with clear large, medium and small detail, soft even studio light, no cast shadows on the background.
No text, letters, numbers, labels, logos or brands anywhere, no grid lines, no people unless listed, no scenery.{extra}
The objects, row by row from left to right:"""
GROUPS = [("animals", "animals", "lifelike animals", " Every animal is an adult standing or sitting calmly in its natural coat and colours, whole body visible.", ["everyday/props/animals"]),
          ("food", "food", "foods and drinks", " Appetising, no faces, plates only where the food needs one.", ["food/props/food"]),
          ("vehicles_buildings", "vehicles and buildings", "vehicles and whole buildings", " Vehicles and buildings are generic designs of no real maker; buildings stand free, without ground.", ["vehicles/props/vehicles", "everyday/architecture/buildings"]),
          ("things", "things", "everyday objects", " Clothes are empty, on a hanger or stand. Figures are painted figurines.", [])]

# Where the name alone would give the wrong picture.
SAY = {"dog_labrador": "Labrador dog", "dog_dalmatian": "Dalmatian dog", "dog_chihuahua": "Chihuahua dog", "bug": "Ladybug", "chick": "Baby chick", "bat": "Bat with spread wings (animal)", "mouse": "Mouse (animal)",
       "football": "American football", "toy_blaster": "Bright toy water pistol", "stop_sign": "Red octagonal road sign without text", "bugle": "Bugle", "well": "Stone water well with roof", "ufo": "Flying saucer",
       "seal": "Seal (sea animal)", "crown": "Golden royal crown", "ring": "Ring with a gem", "plug": "Electric plug with cord", "star": "Yellow five-pointed star", "heart": "Red heart shape", "fig": "Fig cut open beside a whole one",
       "cooked_meat": "Roast piece of meat on the bone", "bone": "Dog bone", "branch": "Tree branch with leaves", "moon": "Crescent moon with craters", "sun": "Smooth golden sun with rays", "planet": "Planet with rings",
       "checkers": "Checkers board with pieces", "store": "Small corner shop", "newspaper": "Folded newspaper with pictures and grey lines", "soda_can": "Plain red soda can", "clover": "Four-leaf clover", "fireworks_rocket": "Fireworks rocket on a stick"}


def main():
    order = (ROOT / "_brief/redo_order.txt").read_text(encoding="utf-8").split()
    taken = [p for g in GROUPS for p in g[4]]
    out = ["# Reference sheets for the everyday, food and vehicles packs", "",
           "Made by `tools/everyday_sheets.py`. One prompt per sheet for an image generator. Save each picture under the name in its heading in `GeodeLibrary/Reference/Everyday` on the shared Google Drive, never in git. Cell 3.5 is the fifth picture of row 3.", ""]
    n, spare = 0, []
    for key, title, what, extra, places in GROUPS:
        types = [d for d in order if (d.rsplit("/", 1)[0] in places if places else d.rsplit("/", 1)[0] not in taken)]
        if key == "things": types.sort(key=lambda d: d.rsplit("/", 1)[0])  # stable: most wanted first within a place
        types += spare if key == "things" else []
        if 0 < len(types) % 64 < 8: types, spare = types[:-(len(types) % 64)], types[-(len(types) % 64):]  # no sheet for a handful
        for s in range(0, len(types), 64):
            some = types[s:s+64]; n += 1; name = f"everyday_{key}_{s//64+1}"
            count = STYLE.replace("exactly 64", f"exactly {len(some)}") if len(some) == 64 else STYLE.replace("exactly 64 separate {what} in an even grid of 8 columns and 8 rows", f"exactly {len(some)} separate {{what}} in an even grid of 8 columns and 8 rows (the last cells stay empty)")
            rows = []
            for r in range(0, len(some), 8):
                rows.append(f"Row {r//8+1}: " + "; ".join(SAY.get(d.rsplit("/", 1)[1]) or json.loads((ROOT / d / "type.json").read_text(encoding="utf-8"))["name"] for d in some[r:r+8]) + ".")
            out += [f"## {n}. {name}.jpeg", "", "```text", count.format(what=what, extra=extra), *rows, "```", "", "Types by row: " + " / ".join(", ".join(d.rsplit("/", 1)[1] for d in some[r:r+8]) for r in range(0, len(some), 8)), ""]
            print(name, len(some))
    (ROOT / "_brief/EVERYDAY_SHEETS.md").write_text("\n".join(out), encoding="utf-8", newline="\n")


if __name__ == "__main__": main()
