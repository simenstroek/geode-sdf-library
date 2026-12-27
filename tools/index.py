"""index.json: every tagged asset with what can be searched for without opening its .sdf: words, materials, behaviour, size, weight.

  python tools/index.py          measure what changed (slow the first time), then write index.json
  python tools/index.py test     self-check

measures.json keeps what Geode measured, by the .sdf's hash: a new density or tag needs no new measuring. Both files are generated; do not edit them."""
import hashlib, json, subprocess, sys

import tags as T

ROOT = T.ROOT
MEASURES, INDEX = ROOT / "measures.json", ROOT / "index.json"


def measure(assets):
    """{sha of asset.sdf: geode --measure} for these folders, measuring only the new ones."""
    from render import GEODE
    old = T.load(MEASURES) if MEASURES.exists() else {}
    sha = {d: hashlib.sha256((d / "asset.sdf").read_bytes()).hexdigest() for d in assets}
    out = {h: old[h] for h in sha.values() if h in old}
    todo = [d for d in assets if sha[d] not in out]
    for i in range(0, len(todo), 20):
        part = todo[i:i + 20]
        r = subprocess.run([str(GEODE), "--measure", *(str(d / "asset.sdf") for d in part)], capture_output=True, text=True, encoding="utf-8")
        lines = r.stdout.splitlines()
        for d, line in zip(part, lines):
            m = json.loads(line)
            del m["file"]
            out[sha[d]] = m
        MEASURES.write_text(json.dumps(out), encoding="utf-8")
        if r.returncode or len(lines) != len(part):
            sys.exit(f"geode --measure failed: {r.stderr.strip()}")
        print(f"measured {i + len(part)} of {len(todo)}")
    MEASURES.write_text(json.dumps(out), encoding="utf-8")
    return {d: out[sha[d]] for d in assets}


def weigh(tags, m):
    """Mass, outside volume and centre of mass in real units, from the tags and one measurement."""
    s = tags.get("scale", 1)
    pieces, room, outside = [], [], 0.0  # (kg, centre), (empty volume, centre)
    for l in m["layers"]:
        t = tags["layers"][l["name"]]
        volume = solid = l["net_volume"] / s**3
        if t.get("hollow"):
            solid = min(volume, l["area"] / s**2 * T.nearest(t["material"], "wall"))
            room.append((volume - solid, l["center"]))
        pieces.append((solid * T.nearest(t["material"], "density"), l["center"]))
        if not {"gas", "energy"} & set(lineage(t["material"])):
            outside += volume
    # shortcut: contents fill every hollow layer to the top and share it equally, until an asset needs a half-full one
    inside = tags.get("contents", [])
    pieces += [(v / len(inside) * T.nearest(c, "density"), at) for c in inside for v, at in room]
    pieces = [(kg, at) for kg, at in pieces if kg]
    mass = sum(kg for kg, _ in pieces)
    return mass, outside, [sum(kg * at[a] for kg, at in pieces) / mass / s for a in range(3)] if mass else None


def lineage(material):
    out = []
    while material is not None:
        out.append(material)
        material = T.VOCAB["materials"][material]["parent"]
    return out


def entry(d, meta, m):
    t = meta["tags"]
    mass, outside, centre = weigh(t, m)
    used = [x for l in t["layers"].values() for x in [l["material"], *l.get("mixed", [])]] + t.get("contents", [])
    lo, hi = m["bounds"]
    e = {"path": d.relative_to(ROOT).as_posix(), "name": meta["name"], "pack": meta["culture"], "category": meta["category"]}
    e.update({k: t[k] for k in ("is", "depicts", "aka", "style", "setting", "mount", "contents") if k in t})
    e["materials"] = sorted({a for x in used for a in lineage(x)})
    e["behaviours"] = sorted({b for x in used for b in T.behaviours(x)})
    e["parts"] = sorted(t.get("parts", {}))
    k = t.get("scale", 1)
    e["sockets"] = {n: {**s, "at": [round(x / k, 4) for x in s["at"]], **({"size": round(s["size"] / k, 4)} if "size" in s else {})} for n, s in t.get("sockets", {}).items() if "at" in s}  # life size, like the rest
    if "cut" in t:
        e["cut"] = {a: [round(x / k, 4) for x in v] if isinstance(v, list) else round(v / k, 4) if a == "rise" else v for a, v in t["cut"].items()}
    e["size_m"] = [round((b - a) / t.get("scale", 1), 4) for a, b in zip(lo, hi)]
    e["symmetry"] = m["symmetry"]  # mirror planes through the origin, as Geode's Remesh and Quad Mesh name them
    r, s = m["roll"], t.get("scale", 1)  # as a wheel; smoothness is 1 for a circle, 0.71 for a square
    e["rolls"] = {"axis": r["axis"], "smoothness": round(r["smoothness"], 3), "radius_m": round(r["radius"] / s, 4), "center": [round(x / s, 4) for x in r["center"]]}
    e["mass_kg"] = float(f"{mass:.4g}")
    e["center_of_mass"] = [round(x, 4) for x in centre] if centre else None
    e["density"] = float(f"{mass / outside:.4g}") if outside else None
    e["floats"] = bool(outside) and mass / outside < T.nearest("water", "density")
    if "fused" in t or any("mixed" in l for l in t["layers"].values()):
        e["rough"] = True  # an old asset still to be split: weight and behaviour are guesses
    return e


def main():
    assets, skipped = {}, 0
    for p in T.library():
        meta = T.load(p)
        if "tags" not in meta:
            skipped += 1
            continue
        bad = T.check(meta["tags"], meta["layers"], legacy=True)
        if bad:
            sys.exit(f"{p}: {'; '.join(bad)}")
        assets[p.parent] = meta
    ms = measure(list(assets))
    rows = [entry(d, meta, ms[d]) for d, meta in assets.items()]
    INDEX.write_text("[\n" + ",\n".join(json.dumps(r) for r in rows) + "\n]\n", encoding="utf-8")
    print(f"{INDEX}: {len(rows)} assets, {skipped} untagged left out")


def test():
    def one(material, scale=1, contents=(), **layer):
        tags = {"layers": {"A": {"material": material, **layer}}, "scale": scale, "contents": list(contents)}
        k = scale
        return weigh(tags, {"layers": [{"name": "A", "net_volume": k**3, "area": 6 * k**2, "center": [k, 0, 0]}]})  # a 1 m cube at x = 1

    near = lambda a, b: abs(a - b) < 1e-6 * abs(b)
    assert near(one("oak")[0], 720) and one("oak")[2] == [1, 0, 0]
    assert near(one("oak", scale=5)[0], 720) and near(one("oak", scale=5)[2][0], 1)
    shell = one("steel", hollow=True)
    assert near(shell[0], 6 * 0.003 * 7850) and shell[0] / shell[1] < 1000 < one("steel")[0] / one("steel")[1]  # a hull floats, a block sinks
    assert near(one("steel", hollow=True, contents=["water"])[0], shell[0] + (1 - 0.018) * 1000)
    assert one("fire")[1] == 0
    assert lineage("oak") == ["oak", "lumber", "wood"]
    print("ok")


if __name__ == "__main__":
    test() if sys.argv[1:] == ["test"] else main()
