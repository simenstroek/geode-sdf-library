"""Cut the everyday sheets into one picture per type: python tools/everyday_refs.py DIR

DIR is "GeodeLibrary/Reference/Everyday" on the shared Google Drive. The pictures land in _scratch/refs/<pack>/<id>.jpg (never in git);
_brief/EVERYDAY_SHEETS.md says which type is in which cell. tools/review.py finds them. Sheets that are not on an even grid are cut along their real gaps."""
import pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parents[1]


def edges(busy, n, cells=8):
    """The cells of one direction: each inner line moves to the middle of the emptiest stretch near the even grid."""
    s, out = n/cells, [0]
    for k in range(1, cells):
        a = round(k*s-.3*s); part = busy[a:a+round(.6*s)]; low = min(part)
        runs, start = [], None
        for i, v in enumerate([*part, None]):
            if v is not None and v <= low+1:
                start = i if start is None else start
            elif start is not None: runs.append((i-start, a+(start+i-1)//2)); start = None
        out.append(min(runs, key=lambda r: abs(r[1]-k*s)-r[0])[1])
    return [*out, n]


def cut(job):
    import numpy as np
    from PIL import Image
    src, rows = job
    im = Image.open(src).convert("RGB"); g = np.asarray(im.convert("L")).astype(int); full = np.abs(g-np.median(g[:8])) > 28
    ys, xs, n = edges(full.sum(1), im.height, len(rows)), edges(full.sum(0), im.width, max(map(len, rows))), 0
    for r, row in enumerate(rows):
        for q, (pack, i) in enumerate(row):
            c = im.crop((xs[q], ys[r], xs[q+1], ys[r+1])); m = max(c.size); sq = Image.new("RGB", (m, m), im.getpixel((4, 4))); sq.paste(c, ((m-c.width)//2, (m-c.height)//2))
            d = ROOT / "_scratch/refs" / pack; d.mkdir(parents=True, exist_ok=True); sq.resize((512, 512), Image.LANCZOS).save(d / f"{i}.jpg", quality=92); n += 1
    return src.name, n


def main(folder):
    pack = {f.parent.name: f.relative_to(ROOT).parts[0] for p in ("everyday", "food", "vehicles") for f in (ROOT / p).rglob("type.json")}   # an id with no type yet goes in "new"
    text = (ROOT / "_brief/EVERYDAY_SHEETS.md").read_text(encoding="utf-8"); jobs = []
    for name, rows in re.findall(r"^## \d+\. (\S+\.jpeg)$(?:(?!^## ).)*?^Types by row: (.*?)$", text, re.M | re.S):
        if not (pathlib.Path(folder) / name).exists(): print("not there yet:", name); continue
        jobs.append((pathlib.Path(folder) / name, [[(pack.get(i.strip(), "new"), i.strip()) for i in r.split(",")] for r in rows.split(" / ")]))
    with ProcessPoolExecutor(5) as ex:
        for name, n in ex.map(cut, jobs): print(name, n)


if __name__ == "__main__": main(sys.argv[1])
