"""Weights of promoted things, from measures.json (tools/index.py makes it).
  python tools/run/weights.py id ...                  per layer: material, (h) for hollow, kg
  python tools/run/weights.py id+Layer id-Layer ...   make a layer hollow (+) or solid (-) in meta.json and the newest candidate, and print old and new weight; id+* takes all metal layers, id+** also glass, plastic and rubber (vehicles); id@old=new gives every layer of material old the material new"""
import hashlib, json, pathlib, re, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1])]
import index as I, tags as T
ms = json.loads((I.ROOT / "measures.json").read_text(encoding="utf-8")); where = {p.parent.name: p.parent for k in ("everyday", "food", "vehicles") for p in (I.ROOT / k).glob("*/*/*/meta.json")}
METAL = {"steel", "stainless_steel", "iron", "aluminium", "brass", "copper", "silver", "bronze"}
jobs = {}
for a in sys.argv[1:]:
    i, s, l = re.match(r"([a-z0-9_]+)([+@-]?)(.*)", a).groups(); jobs.setdefault(i, []).append((s, l))
for i, todo in jobs.items():
    d = where[i]; x = ms[hashlib.sha256((d / "asset.sdf").read_bytes()).hexdigest()]; f = d / "meta.json"; m = json.loads(f.read_text(encoding="utf-8")); a = I.weigh(m["tags"], x)[0]
    def fix(t):
        for s, l in todo:
            for n, q in t["layers"].items():
                if s == "@":
                    if q["material"] == l.split("=")[0]: q["material"] = l.split("=")[1]
                    continue
                if s and (n == l or l == "*" and q["material"] in METAL or l == "**" and q["material"] in METAL | {"clear_glass", "glass", "plastic", "rubber"}): q.update(hollow=True) if s == "+" else q.pop("hollow", None)
    if todo[0][0]:
        for g in (f, sorted((d / "candidates").glob("c*.json"))[-1]):
            s = g.read_text(encoding="utf-8"); o = json.loads(s); fix(o["tags"]); k = re.match(r"\{\n( +)", s)
            g.write_text(json.dumps(o, indent=len(k[1]) if k else None, ensure_ascii="\\u" in s) + ("\n" if s.endswith("\n") else ""), encoding="utf-8", newline="\n")
        fix(m["tags"]); assert not T.check(m["tags"], m["layers"], legacy=True); print(f"{i} {a:.4g} -> {I.weigh(m['tags'], x)[0]:.4g}")
    else:
        print(i, f"{a:.4g} |", "  ".join(f"{l['name']}:{q['material']}{'(h)' if q.get('hollow') else ''} {(min(l['net_volume'], l['area']*T.nearest(q['material'], 'wall')) if q.get('hollow') else l['net_volume'])*T.nearest(q['material'], 'density'):.3g}" for l in x["layers"] for q in [m["tags"]["layers"][l["name"]]]))
