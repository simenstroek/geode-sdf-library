"""Old and new beside the picture, for judging a redo: python tools/run/compare.py OUT TYPE_DIR ...
One row a type: the picture, then every built candidate (c01 is the old one) from the iso side, with a front view in the corner."""
import json, pathlib, sys
from PIL import Image, ImageDraw, ImageFont

ROOT, S = pathlib.Path(__file__).resolve().parents[2], 460


def main(out, *dirs):
    rows = []
    for d in dirs:
        d = pathlib.Path(d); t = json.loads((d / "type.json").read_text(encoding="utf-8"))
        rows.append((t, ROOT / "_scratch/refs" / t["culture"] / f"{t['id']}.jpg", sorted((d / "img").glob("c??_color.png"))))
    n = 1+max(len(r[2]) for r in rows); im = Image.new("RGB", (n*(S+6), len(rows)*(S+30)), (10, 12, 16)); g = ImageDraw.Draw(im); font = ImageFont.load_default(18)
    for y, (t, ref, cs) in enumerate(rows):
        Y = y*(S+30); g.text((6, Y+4), t["name"]+": picture", fill="white", font=font)
        if ref.exists(): im.paste(Image.open(ref).resize((S, S)), (0, Y+28))
        for x, c in enumerate(cs, 1):
            p = Image.open(c).convert("RGB"); w = p.width//4; X = x*(S+6)
            g.text((X+6, Y+4), c.name[:3]+(" (now in the library)" if c.name[:3] == json.loads((c.parents[1] / "meta.json").read_text(encoding="utf-8")).get("candidate", "c01") else " (earlier)" if c.name[:3] < json.loads((c.parents[1] / "meta.json").read_text(encoding="utf-8")).get("candidate", "c01") else " new"), fill="white", font=font)
            im.paste(p.crop((0, 0, w, p.height)).resize((S, S), Image.LANCZOS), (X, Y+28)); im.paste(p.crop((w, 0, 2*w, p.height)).resize((S//4, S//4), Image.LANCZOS), (X+S-S//4, Y+28))
    im.save(out)


if __name__ == "__main__": main(*sys.argv[1:])
