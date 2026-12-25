"""Pictures of types joined, four a row: python tools/run/refsheet.py OUT.png id ...  (also prints size and brief, notes ids as running)"""
import json, pathlib, sys
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[2]; L = sys.argv[2:]
T = {t.rsplit("/", 1)[1]: t for t in (R/"_brief/redo_first_559.txt").read_text().split()}
im = Image.new("RGB", (1600, 400*((len(L)+3)//4)))
for i, k in enumerate(L):
    t = T[k]; d = json.loads((R/t/"type.json").read_text(encoding="utf-8")); r = R/"_scratch/refs"/t.split("/")[0]/f"{k}.jpg"
    if r.exists(): im.paste(Image.open(r).convert("RGB").resize((400, 400)), (i % 4*400, i//4*400))
    print(t, d.get("max_dim_m"), d.get("brief", ""))
im.save(sys.argv[1])
with open(R/"_scratch/running.txt", "a") as f: f.write(" "+" ".join(L)+"\n")
