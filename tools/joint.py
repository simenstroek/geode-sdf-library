"""See how a wall, post, door or window meets its neighbours: python tools/joint.py ASSET_DIR [cNN] [--wall DIR]

Reads the `tags` and writes ASSET_DIR/img/joint.png: a wall in a row and round a corner with the pack's post, a post on a
corner, a door or window cut into a wall. --wall is the neighbour to use, by default fantasy's plain stone wall."""
import copy, json, math, pathlib, subprocess, sys, tempfile

from PIL import Image

import tags as T
from render import GEODE

WALL = "fantasy/architecture/walls/wall_stone"
Q = math.pi / 2  # rotations in a .sdf are radians


def run(*args):
    r = subprocess.run([str(GEODE), *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        sys.exit((r.stderr or r.stdout).strip())


def hole(cut, tmp):
    """The cut as one node of a .sdf assembly, 6 m deep: more than any wall is thick."""
    (x, y, z), (w, h), a = cut["at"], cut["size"], cut["size"][0] / 2
    box = lambda n, lo, hi, **k: {"name": n, "brush": "cube", "at": [x, y + (lo + hi) / 2, z], "size": [w, hi - lo, 6], "round": 0, "blend": 0, **k}
    disc = lambda n, cx, cy, r, **k: {"name": n, "brush": "cylinder", "axis": "z", "at": [x + cx, y + cy, z], "size": [2 * r, 6, 2 * r], "round": 0, "blend": 0, **k}
    rise = {"arch": a, "pointed": cut.get("rise")}.get(cut["shape"], 0)
    foot = -.5 if y <= 0 and cut["shape"] != "circle" else 0  # a door goes on through the foot of the wall, or a skin is left at y = 0
    if cut["shape"] == "circle":
        kids = [disc("disc", 0, a, a)]
    elif cut["shape"] == "pointed":  # two arcs from the springing line that meet at the top
        r = (a * a + rise * rise) / (2 * a)
        head = [disc("l", a - r, h - rise, r), disc("r", r - a, h - rise, r, mode="intersect"), box("top", h - rise, h, mode="intersect")]
        kids = [{"name": "head", "children": head, "blend": 0}] + ([box("body", foot, h - rise + .01)] if h > rise else [])
    else:
        kids = [box("body", foot, h - rise)] if h > rise else []
        kids += [disc("head", 0, h - rise, a)] if rise else []
    # a lone "sub" would be built as a solid, so it gets something to cut
    spec = {"shapes": [box("base", 0, h), {"name": "cut", "mode": "sub", "blend": 0, "children": kids}]}
    (tmp / "cut.json").write_text(json.dumps(spec))
    run("--build", tmp / "cut.json", tmp / "cut.sdf")
    return T.load(tmp / "cut.sdf")["assemblies"][0]["shapes"][-1]


def turn(p, q):
    return [p[0] * math.cos(q) + p[2] * math.sin(q), p[1], p[2] * math.cos(q) - p[0] * math.sin(q)]


def place(sdf, at, q=0.0, point=(0, 0, 0)):
    """The asset turned by q about y, with its own point `at` on `point`."""
    return sdf, [b - a for a, b in zip(turn(at, q), point)], q


def scene(placed, tmp, view="iso", cut=None):
    out = {**placed[0][0], "assemblies": [], "layers": []}
    for i, (sdf, pos, q) in enumerate(placed):
        sdf, n = copy.deepcopy(sdf), len(out["assemblies"])
        if cut and i:  # the first one is the door itself; its neighbours are not turned
            for a in sdf["assemblies"]:
                c = copy.deepcopy(cut)
                c["position"] = [x - p for x, p in zip(c["position"], pos)]
                a["shapes"].append(c)
        out["assemblies"] += sdf["assemblies"]
        out["layers"] += [{**l, "name": f"{l['name']}_{i}", "assembly": l["assembly"] + n, "position": pos, "rotation": [0, q, 0]} for l in sdf["layers"]]
    (tmp / "s.sdf").write_text(json.dumps(out))
    run("--preview", tmp / "s.sdf", tmp / "s.png", "--size", 640, "--view", view, "--color")
    return Image.open(tmp / "s.png").convert("RGB")


def ends(tags):
    e = [s for s in tags.get("sockets", {}).values() if "joins" in s and "dir" in s]
    return sorted(e, key=lambda s: s["dir"][0])  # left, right


def main(d, n=None, wall=WALL):
    d = pathlib.Path(d)
    if n:
        _, t, bad = T.resolve(d, n, T.load(d / "candidates" / f"{n}.json"))
        if bad:
            sys.exit("; ".join(bad))
        me = T.load(d / "build" / f"{n}.sdf")
    else:
        t, me = T.load(d / "meta.json")["tags"], T.load(d / "asset.sdf")
    sdf = lambda p: T.load(T.ROOT / p / "asset.sdf")
    other, joints = sdf(wall), [s for s in t.get("sockets", {}).values() if "joins" in s]
    wl, wr = ends(T.load(T.ROOT / wall / "meta.json")["tags"])
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        if "cut" in t:
            span = wr["at"][0] - wl["at"][0]
            walls = [(other, [x, 0, 0], 0.0) for x in (0, -span, span)]
            c, me = hole(t["cut"], tmp), (me, [0, 0, 0], 0.0)
            pics = [scene([me, walls[0]], tmp, v, c) for v in ("iso", "back")] + [scene([me, *walls], tmp, "front", c)]
        elif any("dir" not in s for s in joints):
            post = place(me, next(s for s in joints if "dir" not in s)["at"])
            corner = lambda a, b: [place(other, a["at"]), place(other, b["at"], Q), post]
            pics = [scene(corner(wr, wl), tmp), scene(corner(wl, wr), tmp)]
        elif [s["dir"] for s in ends(t)] == [[-1, 0, 0], [1, 0, 0]]:
            l, r = ends(t)
            pack = d.resolve().relative_to(T.ROOT).parts[0]
            p = T.VOCAB["corner_posts"].get(pack) or T.VOCAB["corner_posts"]["fantasy"]
            post = place(sdf(p), next(s for s in T.load(T.ROOT / p / "meta.json")["tags"]["sockets"].values() if "joins" in s)["at"])
            pics = [scene([place(me, r["at"]), place(me, l["at"]), place(other, wl["at"], 0.0, [r["at"][0] - l["at"][0], 0, 0])], tmp),
                    scene([place(me, r["at"]), place(me, l["at"], Q), post], tmp), scene([place(me, l["at"]), place(me, r["at"], Q), post], tmp)]
        else:
            sys.exit(f"{d}: needs a cut, a post, or a wall end at -x and one at +x in its tags")
    out = Image.new("RGB", (640 * len(pics), 640))
    for i, p in enumerate(pics):
        out.paste(p.resize((640, 640)), (640 * i, 0))
    (d / "img").mkdir(exist_ok=True)
    out.save(d / "img" / "joint.png")
    print(d / "img" / "joint.png")


if __name__ == "__main__":
    a = sys.argv[1:]
    w = a.pop(a.index("--wall") + 1) if "--wall" in a else WALL
    a = [x for x in a if x != "--wall"]
    main(*a[:2], wall=w)
