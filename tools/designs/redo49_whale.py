"""REDO 49: the approved whale (c02, calf size) drawn at the size of a grown humpback, 12.5 m, as c03: python tools/designs/redo49_whale.py"""
import json, pathlib
D = pathlib.Path(__file__).resolve().parents[2] / "everyday/props/animals/whale/candidates"
K = 3.125
c = json.loads((D / "c02.json").read_text(encoding="utf-8"))
for l in c["layers"]:
    for g in l["shapes"]:
        assert g["at"] == [0, 0, 0] and "size" in g
        g["size"] = round(g["size"] * K, 4)
for s in c["tags"]["sockets"].values():
    s["at"] = [round(v * K, 4) for v in s["at"]]; s["size"] = round(s["size"] * K, 4)
c["about"] = c["about"].replace("the size of a calf (4.3 m), drawn a little larger inside a shrunk group,", "a grown one at life size (about 12.5 m),")
(D / "c03.json").write_text(json.dumps(c, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
