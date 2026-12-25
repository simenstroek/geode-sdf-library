"""Head spots drawn on the front and side picture, to check them by eye: python tools/run/headspot.py OUT.png TYPE_DIR[:cNN] ...
The line is `size` wide at the height of `at`: it must run just above the eyes, from side to side of the head without ears, in the side view over the middle of the head."""
import json, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import subprocess
from render import GEODE


def one(it):
    d, _, c = it.partition(":"); d = pathlib.Path(d)
    m = json.loads((d/"meta.json").read_text(encoding="utf8")) if (d/"meta.json").exists() else {}
    tags = json.loads((d/"candidates"/f"{c}.json").read_text(encoding="utf8")).get("tags", {}) if c else m["tags"]; c = c or m["candidate"]
    s = next((v for v in tags.get("sockets", {}).values() if "head" in (v.get("takes"), v.get("fits"))), None)
    sdf = d/"build"/f"{c}.sdf"; sdf = sdf if sdf.exists() else d/"asset.sdf"
    box = json.loads(subprocess.run([str(GEODE), "--measure", str(sdf)], capture_output=True, text=True).stdout.splitlines()[0])["bounds"]
    im = Image.open(d/"img"/f"{c}_color.png").convert("RGB"); S = im.height; out = Image.new("RGB", (820, 430)); g = ImageDraw.Draw(out)
    g.text((4, 2), f"{d.name} {c}  {s and [s['at'], s['size'], s.get('front')]}", fill="white", font=ImageFont.load_default(16))
    for k, ax in ((1, 0), (2, 2)):
        v = im.crop((k*S, 0, (k+1)*S, S)); a = np.asarray(v).astype(int); f = abs(a-a[4, S//2]).sum(2) > 9; f[int(S*.8):, :S//5] = False; f[int(S*.92):] = False
        ys, xs = np.where(f); p = (ys.max()+1-ys.min())/(box[1][1]-box[0][1])
        X = lambda q: xs.min()+(q-box[0][0])*p if ax == 0 else xs.min()+(box[1][2]-q)*p
        if s:
            y = ys.min()+(box[1][1]-s["at"][1])*p; x = X(s["at"][ax]); h = s["size"]*p/2; q = ImageDraw.Draw(v); q.line((x-h, y, x+h, y), fill=(0, 255, 255), width=2); q.ellipse((x-3, y-3, x+3, y+3), fill=(255, 0, 255))
            r = max(h*2.4, 40); v = v.crop((int(x-r), int(y-r), int(x+r), int(y+r)))
        out.paste(v.resize((405, 405)), ((k-1)*410, 24))
    return out


if __name__ == "__main__":
    L = sys.argv[2:]
    with ThreadPoolExecutor(6) as ex: P = list(ex.map(one, L))
    im = Image.new("RGB", (820*3, 430*((len(P)+2)//3)))
    for i, p in enumerate(P): im.paste(p, (i % 3*820, i//3*430))
    im.save(sys.argv[1])
