"""How a spec is built, not how it looks. Advisory: prints hints, never fails.
  python tools/construct_check.py spec.json [more.json ...]
A shape is 'redundant' when another shape in the same list is identical except for its position, so one
`repeat` or `mirror` could replace it. A design with no such shapes scores 0 redundancy: nothing is demanded
of a genuinely asymmetric object. Cuts and intersections are counted, not required."""
import json, sys, collections, itertools


def flat(spec):
    out = list(spec.get("shapes", []))
    for l in spec.get("layers", []): out += l.get("shapes", [])
    return out


def sig(s):
    if "from" in s:
        d = [b - a for a, b in zip(s["from"], s["to"])]
        if d < [-x for x in d]: d = [-x for x in d]
        geo = ("fromto", tuple(round(x, 3) for x in d), s.get("radius"))
    else:
        sz = s.get("size", 1)
        geo = ("at", tuple(round(x, 3) for x in (sz if isinstance(sz, list) else [sz] * 3)), tuple(s.get("rotate", [])), s.get("axis"))
    keep = {k: s[k] for k in ("brush", "preset", "mode", "round", "bevel", "thickness", "cone", "star", "points", "color", "profile", "blend") if k in s}
    return json.dumps([geo, keep], sort_keys=True)


def pos(s):
    p = s.get("at") or [(a + b) / 2 for a, b in zip(s.get("from", [0, 0, 0]), s.get("to", [0, 0, 0]))]
    return tuple(round(x, 3) for x in p)


def analyse(shapes, st, path=""):
    groups = collections.defaultdict(list)
    for s in shapes:
        st["n"] += 1
        m = s.get("mode", "add")
        if m != "add": st[m] += 1
        for k in ("mirror", "repeat"):
            if s.get(k): st[k] += 1
        if s.get("children"):
            st["groups"] += 1
            analyse(s["children"], st, path + "/" + s.get("name", "group"))
        elif not s.get("mirror") and not s.get("repeat"):
            groups[sig(s)].append(s)
    for g in groups.values():
        if len(g) < 2: continue
        names = [s.get("name", "?") for s in g]
        ps = {pos(s) for s in g}
        pairs = [(p, (-p[0], p[1], p[2])) for p in ps if p[0] > 0 and (-p[0], p[1], p[2]) in ps]
        pairs += [(p, (p[0], p[1], -p[2])) for p in ps if p[2] > 0 and (p[0], p[1], -p[2]) in ps]
        if pairs:
            st["mirror_hint"] += len(pairs); st["redundant"] += len(pairs)
            st["hints"].append(f"{path}: {len(pairs)} mirrored pair(s) placed twice, e.g. {names[0]}: use mirror")
        rest = len(g) - 2 * len(pairs)
        if rest >= 3:
            st["repeat_hint"] += rest - 1; st["redundant"] += rest - 1
            st["hints"].append(f"{path}: {rest} identical shapes placed one by one, e.g. {names[0]}: use repeat (centred on `at`) or a group")


def check(path):
    spec = json.load(open(path))
    st = collections.Counter(); st["hints"] = []
    analyse(flat(spec), st)
    n = st["n"]
    ops = {k: st[k] for k in ("sub", "intersect", "emboss", "deboss", "shell", "mirror", "repeat") if st[k]}
    print(f"{path}: {n} shapes, {st['groups']} groups, ops {ops or 'none'}; redundant {st['redundant']} ({100 * st['redundant'] // max(n, 1)}%), effective {n - st['redundant']}")
    for h in st["hints"][:12]: print("  hint:", h)
    if not st["sub"] and not st["intersect"] and n > 8:
        print("  note: no cut or intersection; fine if nothing here is recessed, hollow, arched or rounded off")
    return n, st["redundant"]


if __name__ == "__main__":
    for p in sys.argv[1:]: check(p)
