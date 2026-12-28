"""Library pipeline. A type folder is <culture>/<category>/<id>/ with type.json and candidates/cNN.json.

  python tools/lib.py init <culture>/types.json   create the type folders
  python tools/lib.py build DIR [cNN ...]         build, validate, gate (tags too, see _brief/TAGS.md) and render every candidate (or those named, colour only) -> status.json
  python tools/lib.py contact DIR                 one labelled sheet of all candidates -> DIR/contact.png
  python tools/lib.py promote DIR cNN             make cNN the library asset (asset.sdf, spec.json, thumb.png, meta.json)"""
import datetime, json, math, pathlib, re, shutil, subprocess, sys
from PIL import Image, ImageChops, ImageDraw
import tags as asset_tags
from render import GEODE, ROOT, render


def init(types):
    for t in json.load(open(types)):
        d = ROOT / t["culture"] / t["category"] / t["id"]
        (d / "candidates").mkdir(parents=True, exist_ok=True)
        json.dump(t, open(d / "type.json", "w"), indent=1)
        print(d.relative_to(ROOT).as_posix())


def untagged(d, n):
    """The candidate's spec file as Geode takes it (it refuses a `tags` key), and the asset's tags with their problems."""
    src = d / "candidates" / f"{n}.json"
    spec = asset_tags.load(src)
    tags, why = asset_tags.resolve(d, n, spec)
    if "tags" in spec:
        del spec["tags"]
        src = d / "build" / f"{n}.spec.json"
        src.write_text(json.dumps(spec), encoding="utf-8")
    return src, tags, why


def points(s, m=1):
    """What a shape costs the game: 1, or 7 for each stretch of a spline, for every copy of it. See _brief/GUIDE.md, "How many shapes"."""
    r = s.get("repeat") or {}
    m *= math.prod(r["linear"]) if "linear" in r else r.get("radial", 1)
    if "children" in s:
        return sum(points(k, m * 2 ** len(s.get("mirror") or "")) for k in s["children"])
    return 7 * m * max(len(s["points"]) - 1, 1) if isinstance(s.get("points"), list) else m


def build(d, *only):
    d = pathlib.Path(d)
    t = json.load(open(d / "type.json"))
    st = json.load(open(d / "status.json")) if only and (d / "status.json").exists() else {}
    for spec in sorted((d / "candidates").glob("c*.json")):
        if only and spec.stem not in only:
            continue
        n, sdf = spec.stem, d / "build" / f"{spec.stem}.sdf"
        sdf.parent.mkdir(exist_ok=True)
        src, _, bad_tags = untagged(d, n)
        b = subprocess.run([str(GEODE), "--build", str(src), str(sdf)], capture_output=True, text=True)
        if b.returncode:
            st[n] = {"ok": False, "why": "build: " + (b.stderr or b.stdout).strip().replace(str(ROOT), ".")[:200]}
            continue
        v = subprocess.run([str(GEODE), "--validate", str(sdf)], capture_output=True, text=True)
        txt = v.stdout + v.stderr
        why = ["validate failed"] if v.returncode else []
        if "separate pieces" in txt:
            why.append("floating parts")
        m = re.search(r"size ([\d.]+) x ([\d.]+) x ([\d.]+)", txt)
        dims = [float(x) for x in m.groups()] if m else None
        lo_hi = t.get("max_dim_m")  # allowed range of the LARGEST dimension
        if dims and lo_hi and not lo_hi[0] <= max(dims) <= lo_hi[1]:
            why.append(f"size {max(dims):.2f} m outside {lo_hi}")
        st[n] = {"ok": not why, "why": "; ".join(why), "tags": bad_tags, "dims": dims, "warn": [l for l in txt.splitlines() if l.startswith("warning")]}
        n_points = sum(points(s) for l in json.loads(src.read_text(encoding="utf-8")).get("layers", []) for s in l["shapes"])
        print(n, n_points, "points" + (": more than 2,000 is slow in the game, see _brief/GUIDE.md" if n_points > 2000 else ""))
        render(sdf, d / "img", clay=not only)
    json.dump(st, open(d / "status.json", "w"), indent=1)
    for n, v in st.items():
        if not v["ok"]:
            print(n, v["why"])
        if v.get("tags"):
            print(n, "tags:", "; ".join(v["tags"]))
    print(d.name, sum(v["ok"] and not v.get("tags") for v in st.values()), "of", len(st), "pass gates")


def contact(d):
    d = pathlib.Path(d)
    st = json.load(open(d / "status.json"))
    names = [n for n in sorted(st) if (d / "img" / f"{n}_color.png").exists()]
    g = Image.new("RGB", (5 * 300, (len(names) + 4) // 5 * 300), (24, 28, 36))
    for i, n in enumerate(names):
        im = Image.open(d / "img" / f"{n}_color.png")
        tile = im.crop((0, 0, im.width // 4, im.height)).resize((300, 300))
        ImageDraw.Draw(tile).text((6, 6), n + ("" if st[n]["ok"] else "  GATE FAIL"), fill=(255, 255, 255))
        g.paste(tile, ((i % 5) * 300, (i // 5) * 300))
    g.save(d / "contact.png")
    print(d / "contact.png")


def clipped(im):
    bg = Image.new("RGB", im.size, im.getpixel((2, 2)))
    b = ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > 12 else 0).getbbox()
    return bool(b) and (b[0] <= 0 or b[1] <= 0 or b[2] >= im.width or b[3] >= im.height)


def thumb(d, im):
    """thumb.png from the iso panel; an asset that touches the frame is rendered again smaller."""
    tile = im.crop((0, 0, im.width // 4, im.height)).convert("RGB")
    for zoom in (0.72, 0.6, 0.48):
        if not clipped(tile):
            break
        out = render(d / "asset.sdf", d / "build" / "thumb", zoom=zoom)[1]
        im = Image.open(out)
        tile = im.crop((0, 0, im.width // 4, im.height)).convert("RGB")
    tile.resize((512, 512)).save(d / "thumb.png")


def promote(d, best):
    d = pathlib.Path(d)
    t, st = json.load(open(d / "type.json")), json.load(open(d / "status.json"))
    if not st[best]["ok"]:
        sys.exit(f"{best} fails a gate: {st[best]['why']}")
    src, tags, bad_tags = untagged(d, best)
    if bad_tags:  # built before tags were a gate, or meta.json changed since
        sys.exit(f"{best} tags: " + "; ".join(bad_tags))
    shutil.copy(d / "build" / f"{best}.sdf", d / "asset.sdf")
    shutil.copy(src, d / "spec.json")
    im = Image.open(d / "img" / f"{best}_color.png")
    thumb(d, im)
    spec = json.load(open(d / "spec.json"))
    meta = {"id": t["id"], "name": t["name"], "culture": t["culture"], "category": t["category"], "brief": t["brief"],
            "layers": [l.get("name") for l in spec.get("layers", [])], "dims_m": st[best]["dims"], "candidate": best,
            "made": datetime.date.today().isoformat(), "human_checked": False, "tags": tags}
    json.dump(meta, open(d / "meta.json", "w"), indent=1)
    print(d.name, "->", best)


if __name__ == "__main__":
    {"init": init, "build": build, "contact": contact, "promote": promote}[sys.argv[1]](*sys.argv[2:])
