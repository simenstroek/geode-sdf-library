"""Cut the reference sheets of the ten culture packs into cells: python tools/refs.py DIR [OUT]

DIR is the folder "GeodeLibrary/Reference/Cultures" on the shared Google Drive. The sheets and the cells stay out of git.
OUT is _scratch/refs by default (ignored by git); the cells land in OUT/<culture>/, 512 px each:
  p.<row>.<col>.jpg   props (chinese, indian)      <row>.<col>.jpg   props (the other eight)
  e.<row>.<col>.jpg   building elements            l.<row>.<col>.jpg large architecture
These are the names in `cells` in each type.json. Stops if a sheet is missing; prints sheets in DIR that belong to no pack here."""
import pathlib, sys
from concurrent.futures import ProcessPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parents[1]
FILE = {"korean": "korean", "native_american": "nativeamerican", "maori": "maori", "first_nations": "firstnation", "african": "african",
        "latin_american": "latinamerican", "norse": "norse", "celtic": "celtic", "chinese": "chinese", "indian": "indian"}
KIND = {"e": "architecturalelements", "l": "architecturelarge"}


def plain(name):
    """File names differ in spaces, capitals and one plural (firstnation / firstnations)."""
    return name.lower().replace(" ", "").replace("firstnations", "firstnation")


def cut(job):
    from PIL import Image
    src, out, pre = job
    im = Image.open(src).convert("RGB"); s = im.width/8
    for r in range(8):
        for q in range(8):
            im.crop((round(q*s), round(r*s), round((q+1)*s), round((r+1)*s))).resize((512, 512), Image.LANCZOS).save(out / f"{pre}{r+1}.{q+1}.jpg", quality=90)


def main(folder, out=ROOT / "_scratch/refs"):
    have = {plain(p.stem): p for p in pathlib.Path(folder).glob("*.jp*g")}; jobs = []; lost = []
    for c, name in FILE.items():
        d = pathlib.Path(out) / c; d.mkdir(parents=True, exist_ok=True)
        for pre, key in (("p." if c in ("chinese", "indian") else "", name+"props"), *((k+".", name+v) for k, v in KIND.items())):
            src = have.pop(key, None)
            if src: jobs.append((src, d, pre))
            else: lost.append(key)
    if lost: sys.exit("no sheet for: " + ", ".join(lost))
    with ProcessPoolExecutor(6) as ex: list(ex.map(cut, jobs))
    print(len(jobs), "sheets cut into", out); print("not cut (other packs, or new):", ", ".join(sorted(p.name for p in have.values())) or "none")


if __name__ == "__main__": main(*sys.argv[1:])
