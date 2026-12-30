"""The things of _brief/GROW.md (tools/grow_kit.py builds them).
  python tools/grow.py refs DIR          cut the contact sheets in DIR into _scratch/refs/<pack>/<id>.jpg
  python tools/grow.py init SHEET ...    make the type folders of these sheets; prints what was listed in the meantime and is left alone
  python tools/grow.py ids SHEET [ROW ROW]   the ids of a sheet with what the picture shows
  python tools/grow.py look OUT id ...   the judge's picture: reference, iso, front and back of each
  python tools/grow.py land id ...       promote, and write the types with their real size into <pack>/types.json"""
import csv, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
ROWS = list(csv.DictReader((ROOT / "_brief/grow.tsv").read_text(encoding="utf-8").splitlines(), delimiter="\t"))
def tid(name):
    i = re.sub(r"[^a-z0-9]+", "_", name.lower().replace("'", "")).strip("_")
    return {"3d_glasses": "glasses_3d", "3d_printer": "printer_3d"}.get(i, i)
def sheet(n): return [r for r in ROWS if r["cell"].split(".")[0] == str(n)]
def pack(r): return r["folder"].split("/")[0]
def listed(): return {t["id"]: t for p in ("everyday", "food", "vehicles") for t in json.loads((ROOT / p / "types.json").read_text(encoding="utf-8"))}


def cut(job):
    import numpy as np
    from PIL import Image
    from everyday_refs import edges
    src, n = job; im = Image.open(src).convert("RGB"); g = np.asarray(im.convert("L")).astype(int); full = np.abs(g-np.median(g[:8])) > 28
    ys, xs = edges(full.sum(1), im.height), edges(full.sum(0), im.width)
    for r in sheet(n):
        _, y, x = map(int, r["cell"].split(".")); c = im.crop((xs[x-1], ys[y-1], xs[x], ys[y])); m = max(c.size)
        sq = Image.new("RGB", (m, m), im.getpixel((4, 4))); sq.paste(c, ((m-c.width)//2, (m-c.height)//2))
        d = ROOT / "_scratch/refs" / pack(r); d.mkdir(parents=True, exist_ok=True); sq.resize((512, 512), Image.LANCZOS).save(d / f"{tid(r['name'])}.jpg", quality=92)
    return src.name


def refs(folder):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(6) as ex:
        for n in ex.map(cut, [(p, int(p.name.split("_")[1])) for p in sorted(pathlib.Path(folder).glob("grow_*.jp*g"))]): print(n)


def init(*sheets):
    have = listed()
    for n in sheets:
        for r in sheet(n):
            i, f = tid(r["name"]), r["folder"]
            if i in have: print("already listed:", r["cell"], i); continue
            d = ROOT / f / i; d.mkdir(parents=True, exist_ok=True)
            if (d / "type.json").exists(): continue
            say = r["how the picture shows it"] or r["name"]
            t = {"id": i, "category": f.split("/", 1)[1], "culture": pack(r), "name": r["name"][0].upper() + r["name"][1:], "brief": say[0].upper() + say[1:] + ".", "batch": f"Grow {n}",
                 "is": i, "aka": [x.strip() for x in r["other names"].split(",") if x.strip()], "grow": r["cell"]}
            (d / "type.json").write_text(json.dumps(t, indent=1), encoding="utf-8")


def where(i): return next(ROOT / r["folder"] / i for r in ROWS if tid(r["name"]) == i)


def ids(n, a=1, b=8):
    for r in sheet(n):
        if int(a) <= int(r["cell"].split(".")[1]) <= int(b): print(tid(r["name"]), "|", r["how the picture shows it"] or r["name"], "|", r["other names"])


def land(*names):
    import subprocess
    from concurrent.futures import ThreadPoolExecutor
    def one(i):
        d = where(i); q = subprocess.run([sys.executable, str(ROOT / "tools/lib.py"), "promote", str(d.relative_to(ROOT)).replace("\\", "/"), "c01"], capture_output=True, text=True, cwd=ROOT); return i, q.returncode, (q.stdout+q.stderr).strip()
    from grow_kit import gentle; gentle()
    with ThreadPoolExecutor(4 if (__import__("os").cpu_count() or 1) >= 16 else 2) as ex: res = list(ex.map(one, names))
    for i, bad, msg in res:
        if bad: print("NOT PROMOTED", i, msg[-300:])
    good = [i for i, bad, _ in res if not bad]
    for p in ("everyday", "food", "vehicles"):
        new = []
        for i in good:
            d = where(i)
            if d.relative_to(ROOT).parts[0] != p: continue
            t = json.loads((d / "type.json").read_text(encoding="utf-8")); m = max(json.loads((d / "status.json").read_text(encoding="utf-8"))["c01"]["dims"])
            t["max_dim_m"] = [round(.8*m, 4), round(1.25*m, 4)]; (d / "type.json").write_text(json.dumps(t, indent=1), encoding="utf-8"); new.append(t)
        f = ROOT / p / "types.json"; s = f.read_text(encoding="utf-8"); old = {t["id"] for t in json.loads(s)}; new = [t for t in new if t["id"] not in old]
        if new:   # added at the end as text, so two machines that add to the file can be merged
            f.write_text(s.rstrip().rstrip("]").rstrip() + ",\n" + ",\n".join(" " + json.dumps(t) for t in new) + "\n]\n", encoding="utf-8", newline="\n"); json.loads(f.read_text(encoding="utf-8"))
    print(len(good), "of", len(names), "landed")


if __name__ == "__main__":
    sys.path[:0] = [str(ROOT / "tools")]
    if sys.argv[1] == "look":
        from grow_kit import look; out = sys.argv[2]; print(look(pathlib.Path(out).resolve(), [where(i) for i in sys.argv[3:]], S=250))
    else: {"refs": refs, "init": init, "ids": ids, "land": land}[sys.argv[1]](*sys.argv[2:])
