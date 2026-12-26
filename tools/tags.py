"""Asset tags: what a maker knows and the shape cannot tell. Format: _brief/TAGS.md, words: vocab.json.

  python tools/tags.py                 check every library asset; exit 1 on a wrong tag (untagged ones are only counted)
  python tools/tags.py DIR|SPEC ...    check these only; untagged is an error
  python tools/tags.py page            _scratch/tags.html: every tagged asset's picture beside its tags
  python tools/tags.py test            self-check"""
import html, json, os, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
VOCAB = json.loads((ROOT / "vocab.json").read_text(encoding="utf-8"))
WORD = re.compile(r"[a-z][a-z0-9_]*$")
KEYS = {"schema", "is", "depicts", "aka", "style", "setting", "mount", "contents", "scale", "layers", "parts", "sockets", "cut", "fused"}
LAYER_KEYS = {"material", "finish", "condition", "hollow", "mixed"}
PART_KEYS = {"layers", "joint", "pivot", "axis", "on"}
EFFECT_KEYS, JOINT_KEYS = {"for", "at", "dir", "size"}, {"joins", "at", "dir"}
SPOT_KEYS = {"takes", "fits", "at", "size", "up", "front"}
LEAFY_KEYS, LEAVES = {"leafy", "land", "places"}, ("oaktwig", "mapletwig", "birchtwig", "bough", "pinepad", "acaciapad", "frond", "tuft", "curtain", "blossom")
LANDS = ("snow", "tundra", "forest", "meadow", "savanna", "desert", "badlands", "swamp", "isles", "caverns")
CUT_KEYS = {"shape", "at", "size", "rise"}
CUT_SHAPES = ("rect", "arch", "pointed", "circle")


def load(p):
    return json.loads(pathlib.Path(p).read_text(encoding="utf-8"))


def xyz(v):
    return isinstance(v, list) and len(v) == 3 and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v)


def check(tags, layers, legacy=False):
    """Problems in a tags block for an asset with these layer names. legacy allows `mixed`, `fused` and layers of liquid, gas or flame."""
    if not isinstance(tags, dict):
        return ["no tags block"]
    bad = []

    def keys(where, d, allowed):
        bad.extend(f"{where}: unknown key {k}" for k in d if k not in allowed)

    def words(where, v, allowed=None):
        if not isinstance(v, list) or not v or not all(isinstance(w, str) for w in v):
            return bad.append(f"{where}: needs a list of words")
        bad.extend(f"{where}: {w!r} is not in vocab.json" for w in v if allowed is not None and w not in allowed)

    keys("tags", tags, KEYS)
    if tags.get("schema") != 1:
        bad.append("schema: must be 1")
    for k in ("is", "depicts"):
        if (k == "is" or k in tags) and not (isinstance(tags.get(k), str) and WORD.match(tags[k])):
            bad.append(f"{k}: one noun in lower_snake_case")
    if not isinstance(tags.get("mount"), str) or tags["mount"] not in VOCAB["mount"]:
        bad.append(f"mount: one of {', '.join(VOCAB['mount'])}")
    if "aka" in tags:
        words("aka", tags["aka"])
    for k, allowed in (("style", VOCAB["style"]), ("setting", VOCAB["setting"]), ("contents", VOCAB["materials"])):
        if k in tags:
            words(k, tags[k], allowed)
    s = tags.get("scale", 1)
    if isinstance(s, bool) or not isinstance(s, (int, float)) or s <= 0:
        bad.append("scale: a number above 0")

    if len(set(layers)) != len(layers) or not all(layers):
        bad.append(f"spec: every layer needs its own name, got {layers}")
    ls = tags.get("layers")
    if not isinstance(ls, dict):
        return bad + ["layers: missing"]
    if set(ls) != set(layers):
        bad.append(f"layers: tagged {sorted(ls)} but the spec has {sorted(map(str, layers))}")
    for n, l in ls.items():
        if not isinstance(l, dict):
            bad.append(f"layer {n}: needs an object")
            continue
        keys(f"layer {n}", l, LAYER_KEYS)
        if not isinstance(l.get("material"), str) or l["material"] not in VOCAB["materials"]:
            bad.append(f"layer {n}: material {l.get('material')!r} is not in vocab.json")
        elif effect(l["material"]) and not legacy:
            bad.append(f"layer {n}: {l['material']} is not modelled; leave it out and add a socket")
        for k in ("finish", "condition"):
            if k in l:
                words(f"layer {n} {k}", l[k], VOCAB[k])
        if l.get("hollow", True) is not True:
            bad.append(f"layer {n}: hollow is true or left out")
        if "mixed" in l:
            words(f"layer {n} mixed", l["mixed"], VOCAB["materials"])
            if not legacy:
                bad.append(f"layer {n}: mixed is for old assets; split the layer")

    if "fused" in tags:
        words("fused", tags["fused"])
        if not legacy:
            bad.append("fused: is for old assets; give the moving part its own layers")
    parts = tags.get("parts", {})
    if not isinstance(parts, dict):
        return bad + ["parts: needs an object"]
    used = {}
    for n, p in parts.items():
        if not isinstance(p, dict):
            bad.append(f"part {n}: needs an object")
            continue
        keys(f"part {n}", p, PART_KEYS)
        words(f"part {n} layers", p.get("layers"), ls)
        for l in p["layers"] if isinstance(p.get("layers"), list) else []:
            if used.setdefault(str(l), n) != n:
                bad.append(f"layer {l}: in two parts, {used[str(l)]} and {n}")
        if not isinstance(p.get("joint"), str) or p["joint"] not in VOCAB["joint"]:
            bad.append(f"part {n}: joint is one of {', '.join(VOCAB['joint'])}")
        elif p["joint"] == "ball":
            if not xyz(p.get("pivot")) or "axis" in p:
                bad.append(f"part {n}: a ball needs a pivot [x, y, z] and no axis")
        elif p["joint"] != "loose" and not (xyz(p.get("pivot")) and xyz(p.get("axis")) and any(p["axis"])):
            bad.append(f"part {n}: a {p['joint']} needs pivot and axis, each [x, y, z]")
        chain, at = {n}, p
        while "on" in at:
            o = at["on"]
            if not isinstance(o, str) or o in chain or not isinstance(parts.get(o), dict):
                bad.append(f"part {n}: on names another part, and never leads back to itself")
                break
            chain.add(o)
            at = parts[o]
    sockets = tags.get("sockets", {})
    if not isinstance(sockets, dict):
        return bad + ["sockets: needs an object"]
    for n, s in sockets.items():
        if not isinstance(s, dict):
            bad.append(f"socket {n}: needs an object")
            continue
        if "leafy" in s:
            keys(f"socket {n}", s, LEAFY_KEYS)
            if s["leafy"] not in LEAVES or s.get("land") not in LANDS:
                bad.append(f"socket {n}: leafy is one of {', '.join(LEAVES)}; land one of {', '.join(LANDS)}")
            places = s.get("places")
            if not isinstance(places, list) or not places or not all(isinstance(p, list) and len(p) == 7 and xyz(p[:3]) and xyz(p[3:6]) and any(p[3:6]) and positive(p[6]) for p in places):
                bad.append(f"socket {n}: places is a list of [x, y, z, direction x, y, z, size]")
            continue
        joint, spot = "joins" in s, "takes" in s or "fits" in s
        keys(f"socket {n}", s, SPOT_KEYS if spot else JOINT_KEYS if joint else EFFECT_KEYS)
        if not WORD.match(n):
            bad.append(f"socket {n}: name it in lower_snake_case")
        if spot:
            if ("takes" in s) == ("fits" in s) or s.get("takes", s.get("fits")) not in list(VOCAB["spots"]):
                bad.append(f"socket {n}: takes (a body) or fits (what it gets), one of {', '.join(VOCAB['spots'])}")
            up, front = s.get("up", [0, 1, 0]), s.get("front", [0, 0, 1])
            if not (xyz(up) and xyz(front) and any(up) and any(front)) or abs(sum(a * b for a, b in zip(up, front))) > .3 * (sum(a * a for a in up) * sum(a * a for a in front)) ** .5:
                bad.append(f"socket {n}: up and front are directions [x, y, z], square to each other")
        elif joint:
            if not isinstance(s["joins"], str) or s["joins"] not in VOCAB["joins"]:
                bad.append(f"socket {n}: joins is one of {', '.join(VOCAB['joins'])}")
        elif not isinstance(s.get("for"), str) or s["for"] not in VOCAB["materials"] or not effect(s["for"]):
            bad.append(f"socket {n}: for is a liquid, gas or energy from vocab.json")
        if not xyz(s.get("at")):
            bad.append(f"socket {n}: at is a point [x, y, z]")
        if "dir" in s and not (xyz(s["dir"]) and any(s["dir"])):
            bad.append(f"socket {n}: dir is a direction [x, y, z]")
        if not joint and not positive(s.get("size")):
            bad.append(f"socket {n}: size is a width above 0")
    if "cut" in tags:
        bad += check_cut(tags["cut"])
        if tags.get("mount") != "opening":
            bad.append("cut: only for mount opening")
    elif tags.get("mount") == "opening" and not legacy:
        bad.append("cut: mount opening needs the hole it makes in the wall")
    return bad


def positive(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and x > 0


def check_cut(c):
    if not isinstance(c, dict):
        return ["cut: needs an object"]
    bad = [f"cut: unknown key {k}" for k in c if k not in CUT_KEYS]
    if not xyz(c.get("at")):
        bad.append("cut: at is a point [x, y, z], the bottom middle of the hole")
    size, shape = c.get("size"), c.get("shape")
    if shape not in CUT_SHAPES:
        bad.append(f"cut: shape is one of {', '.join(CUT_SHAPES)}")
    if not (isinstance(size, list) and len(size) == 2 and all(map(positive, size))):
        return bad + ["cut: size is [width, height]"]
    w, h = size
    if shape == "circle" and w != h:
        bad.append("cut: a circle is as wide as it is high")
    if shape == "arch" and h < w / 2:
        bad.append("cut: a round arch is at least half as high as it is wide")
    if shape == "pointed" and not (positive(c.get("rise")) and w / 2 < c["rise"] <= h):
        bad.append("cut: pointed needs rise, the height of its curved top: more than half the width, at most the height")
    if shape != "pointed" and "rise" in c:
        bad.append("cut: rise is for pointed")
    return bad


def layer_names(spec):
    return [l.get("name") for l in spec.get("layers", [])]


def resolve(d, n, spec):
    """(tags, problems) for candidate spec n: its own tags, else the ones in the asset's meta.json if they still fit."""
    if "tags" in spec:
        return spec["tags"], check(spec["tags"], layer_names(spec))
    meta = pathlib.Path(d) / "meta.json"
    meta = load(meta) if meta.exists() else {}
    old = meta.get("tags")
    if old is None:
        return None, ["no tags block, see _brief/TAGS.md"]
    if meta["candidate"] == n:
        return old, check(old, layer_names(spec), legacy=True)
    if {"parts", "sockets", "cut"} & set(old):  # these belong to the shape they were measured on
        return None, ["no tags block, and the parts, sockets or cut in meta.json belong to " + meta["candidate"]]
    return old, check(old, layer_names(spec))


def effect(material):
    """Whether the game draws this (liquid, gas, flame) instead of the asset having it as a layer."""
    if {"liquid", "gas"} & set(behaviours(material)):  # stew is food, and a liquid
        return True
    while material not in (None, "energy"):
        if VOCAB["materials"][material].get("solid"):
            return False
        material = VOCAB["materials"][material]["parent"]
    return material == "energy"


def behaviours(material):
    out = set()
    while material is not None:
        out |= set(VOCAB["materials"][material].get("tags", []))
        material = VOCAB["materials"][material]["parent"]
    return sorted(out)


def nearest(material, key):
    """The material's own value for `density` or `wall`, else its closest parent's."""
    while key not in VOCAB["materials"][material]:
        material = VOCAB["materials"][material]["parent"]
    return VOCAB["materials"][material][key]


def page():
    def row(k, v, cls=""):
        return f'<tr class="{cls}"><th>{html.escape(k)}</th><td>{html.escape(v)}</td></tr>'

    out, cards = ROOT / "_scratch" / "tags.html", []
    index = {a["path"]: a for a in load(ROOT / "index.json")} if (ROOT / "index.json").exists() else {}
    for p in library():
        m = load(p)
        t = m.get("tags")
        if t is None or check(t, m["layers"], legacy=True):
            continue
        rows = [row(k, ", ".join(map(str, v)) if isinstance(v, list) else str(v), "debt" if k == "fused" else "")
                for k, v in t.items() if k not in ("schema", "layers", "parts", "sockets", "cut")]
        for n, l in t["layers"].items():
            extra = l.get("finish", []) + l.get("condition", []) + (["hollow"] if l.get("hollow") else [])
            rows.append(row(f"layer {n}", ", ".join([l["material"], *extra]) + "  \u2192 " + (" ".join(behaviours(l["material"])) or "-")))
            if "mixed" in l:
                rows.append(row("mixed with", ", ".join(l["mixed"]), "debt"))
        rows += [row(f"part {n}", f"{q['joint']}" + (f" on {q['on']}" if "on" in q else "") + f": {', '.join(q['layers'])}") for n, q in t.get("parts", {}).items()]
        rows += [row(f"socket {n}", f"{len(s['places'])} {s['leafy']}, {s['land']}" if "leafy" in s else f"{'takes' if 'takes' in s else 'fits'} {s.get('takes', s.get('fits'))}, {s['size']} m wide" if "takes" in s or "fits" in s else f"joins {s['joins']}" + ("" if "dir" in s else " (post)") if "joins" in s else f"{s['for']}, {s['size']} m wide") for n, s in t.get("sockets", {}).items()]
        if "cut" in t:
            rows.append(row("cuts a hole", f"{t['cut']['shape']}, {t['cut']['size'][0]} x {t['cut']['size'][1]} m"))
        a = index.get(p.parent.relative_to(ROOT).as_posix())
        if a:
            rows.append(row("weight", f"{a['mass_kg']:,.{0 if a['mass_kg'] >= 10 else 2}f} kg"))
            rows.append(row("size", " x ".join(f"{x:.2f}" for x in a["size_m"]) + " m" + (", floats" if a["floats"] else "")))
            rows.append(row("symmetry", a["symmetry"]))
            rows.append(row("as a wheel", f"{a['rolls']['smoothness']:.0%} smooth about {a['rolls']['axis']}, radius {a['rolls']['radius_m']:.2f} m"))
        src = html.escape(pathlib.Path(os.path.relpath(p.parent, out.parent)).as_posix())
        cards.append(f'<article><img src="{src}/thumb.png" alt="" loading="lazy"><h2>{html.escape(m["name"])}</h2>'
                     f'<a href="{src}/meta.json">{html.escape(p.parent.relative_to(ROOT).as_posix())}</a><table>{"".join(rows)}</table></article>')
    out.parent.mkdir(exist_ok=True)
    out.write_text(f"""<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Asset tags</title><style>
body{{background:#181c24;color:#e6e6e6;font:14px system-ui;margin:20px}} main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:16px}}
article{{background:#222834;border-radius:8px;padding:12px}} img{{width:100%;border-radius:6px}} h2{{font-size:17px;margin:8px 0 2px}} a{{color:#8fb8ff;overflow-wrap:anywhere}}
table{{margin-top:8px;border-collapse:collapse}} th{{text-align:left;color:#a9b4c6;font-weight:500;padding:2px 10px 2px 0;vertical-align:top;white-space:nowrap}} td{{padding:2px 0}} .debt th,.debt td{{color:#ffb35c}}
</style><h1>Asset tags</h1><p>{len(cards)} tagged assets. After the arrow: behaviour inherited from the material. Orange: has to be split when redone.</p><main>{"".join(cards)}</main></html>""", encoding="utf-8")
    print(out, len(cards), "assets")


def library():
    return sorted(d for t in ROOT.glob("*/types.json") for d in t.parent.rglob("meta.json"))


def main(args):
    everything = not args
    paths = [pathlib.Path(a) for a in args] or library()
    untagged = mixed = fused = wrong = 0
    for p in paths:
        p = p / "meta.json" if p.is_dir() else p
        m = load(p)
        legacy = p.name == "meta.json"
        t = m.get("tags")
        if t is None and everything:
            untagged += 1
            continue
        bad = check(t, m["layers"] if legacy else layer_names(m), legacy)
        wrong += bool(bad)
        for b in bad:
            print(f"{p}: {b}")
        if not bad:
            mixed += any("mixed" in l for l in t["layers"].values())
            fused += "fused" in t
    print(f"{len(paths)} checked, {wrong} wrong, {untagged} untagged; old assets to split: {mixed} with mixed layers, {fused} with fused parts")
    return 1 if wrong else 0


def test():
    mats, known = VOCAB["materials"], set(VOCAB["behaviours"])
    for n, m in mats.items():
        assert WORD.match(n) and set(m.get("tags", [])) <= known, n
        assert m["parent"] or {"density", "wall"} <= set(m), f"root {n} needs density and wall"
        seen = set()
        while n is not None:
            assert n in mats and n not in seen, f"broken parent chain at {n}"
            seen.add(n)
            n = mats[n]["parent"]
    assert behaviours("oak") == ["flammable"] and nearest("oak", "density") == 720 and nearest("oak", "wall") == nearest("wood", "wall")
    ok = {"schema": 1, "is": "door", "mount": "opening", "layers": {"Stone": {"material": "marble"}, "Wood_leaf": {"material": "oak"}},
          "parts": {"leaf": {"layers": ["Wood_leaf"], "joint": "hinge", "pivot": [-0.5, 0, 0], "axis": [0, 1, 0]}}}
    ok["cut"] = {"shape": "arch", "at": [0, 0, 0], "size": [1.6, 2.58]}
    names = ["Stone", "Wood_leaf"]
    assert check(ok, names) == []

    def fails(**change):
        return check({**ok, **change}, names)
    assert fails(mount="sky") and fails(**{"is": "Big Door"}) and fails(colour="red") and fails(scale=0) and fails(contents=["dreams"])
    assert check(ok, ["Stone"]) and check(None, names)
    assert fails(layers={**ok["layers"], "Stone": {"material": "marbel"}})
    assert fails(parts={"leaf": {"layers": ["Wood_leaf"], "joint": "hinge"}}) and fails(parts={"leaf": {"layers": ["Nope"], "joint": "loose"}})
    leaf, knob = ok["parts"]["leaf"], {"layers": ["Stone"], "joint": "ball", "pivot": [0, 1, 0], "on": "leaf"}
    assert not fails(parts={"leaf": leaf, "knob": knob})
    for wrong in ({"on": "nope"}, {"on": "knob"}, {"on": []}, {"axis": [0, 1, 0]}, {"pivot": None}):
        assert fails(parts={"leaf": leaf, "knob": {**knob, **wrong}}), wrong
    assert fails(parts={"leaf": {**leaf, "on": "knob"}, "knob": knob})
    assert [m for m in ("fire", "water", "steam", "magic", "gas", "stew", "embers", "lamp", "oak", "ice") if m in mats and effect(m)] == ["fire", "water", "steam", "magic", "gas", "stew"]
    wet = {**ok["layers"], "Stone": {"material": "water"}}
    assert fails(layers=wet) and not check({**ok, "layers": wet}, names, legacy=True)
    flame = {"for": "fire", "at": [0, 1, 0], "size": 0.1}
    assert not fails(sockets={"head": {"takes": "head", "at": [0, 1, 0], "size": .1}, "worn": {"fits": "head", "at": [0, 0, 0], "size": .1, "up": [0, 1, .1]}})
    assert fails(sockets={"head": {"takes": "tail", "at": [0, 1, 0], "size": .1}}) and fails(sockets={"head": {"takes": "head", "at": [0, 1, 0], "size": .1, "up": [0, 0, 1]}})
    leaves = {"leafy": "oaktwig", "land": "forest", "places": [[0, 1, 0, 0, 1, 0, 1.1]]}
    assert not fails(sockets={"leaves": leaves})
    for wrong in ({"leafy": "salad"}, {"land": "moon"}, {"places": []}, {"places": [[0, 1, 0, 0, 0, 0, 1]]}, {"at": [0, 1, 0]}):
        assert fails(sockets={"leaves": {**leaves, **wrong}}), wrong
    assert not fails(sockets={"flame": flame, "spout": {**flame, "for": "water", "dir": [0, 0, 1]}})
    for wrong in ({"for": "oak"}, {"for": "embers"}, {"for": []}, {"at": [0, 1]}, {"dir": [0, 0, 0]}, {"size": 0}, {"color": "red"}):
        assert fails(sockets={"flame": {**flame, **wrong}}), wrong
    end = {"joins": "wall", "at": [1.5, 0, 0], "dir": [1, 0, 0]}
    assert not fails(sockets={"right": end, "post": {"joins": "wall", "at": [0, 0, 0]}})
    for wrong in ({"joins": "sky"}, {"joins": []}, {"at": 1}, {"dir": [0, 0, 0]}, {"size": 1}, {"for": "fire"}):
        assert fails(sockets={"right": {**end, **wrong}}), wrong
    bare = {k: v for k, v in ok.items() if k != "cut"}
    assert check(bare, names) and not check(bare, names, legacy=True) and fails(mount="wall") and not check({**bare, "mount": "wall"}, names)
    assert not fails(cut={"shape": "pointed", "at": [0, 0.1, 0], "size": [1.36, 2.58], "rise": 1.0}) and not fails(cut={"shape": "circle", "at": [0, 0, 0], "size": [1, 1]})
    for wrong in ({"shape": "star"}, {"shape": []}, {"at": None}, {"size": 2}, {"size": [1, -1]}, {"size": [1.6, 0.5]}, {"shape": "circle"}, {"shape": "pointed"}, {"rise": 1}, {"deep": 1}):
        assert fails(cut={**ok["cut"], **wrong}), wrong
    assert fails(cut=[])
    for pack, post in VOCAB["corner_posts"].items():
        t = load(ROOT / post / "meta.json")["tags"]
        assert any("joins" in s and "dir" not in s for s in t["sockets"].values()), f"{pack}: {post} has no post socket"
    assert fails(sockets=[]) and fails(sockets={"flame": 1}) and fails(sockets={"Flame 1": flame})
    debt = {**ok, "fused": ["knob"]}
    assert check(debt, names) and not check(debt, names, legacy=True)
    for junk in ([], "x", {"layers": []}, {"layers": {"Stone": 3}, "parts": []}, {"mount": [], "layers": {"Stone": {"material": []}}, "parts": {"a": 1}}):
        assert check(junk, names)
    print("ok")


if __name__ == "__main__":
    sys.exit({"test": test, "page": page}[sys.argv[1]]() if sys.argv[1:] in (["test"], ["page"]) else main(sys.argv[1:]))
