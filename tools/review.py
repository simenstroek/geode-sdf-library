"""Judging sheet: per asset its reference cell, then its render from iso, front and back.
Usage: python tools/review.py OUT.png <type dir>:cNN [<type dir>:cNN ...]"""
import json, pathlib, sys
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[1]
S, LABEL = 300, 18


def main(out, *items):
    cols = 2 if len(items) > 1 else 1
    sheet = Image.new("RGB", (cols*(4*S+12), (len(items)+cols-1)//cols*(S+LABEL)), (10, 12, 16))
    d = ImageDraw.Draw(sheet)
    for i, item in enumerate(items):
        path, c = item.rsplit(":", 1)
        path = pathlib.Path(path)
        t = json.loads((path / "type.json").read_text(encoding="utf-8"))
        x, y = i % cols*(4*S+12), i//cols*(S+LABEL)
        d.text((x+4, y+3), f"{t['culture']}/{t['id']} {c}", fill=(255, 255, 255))
        ref = ROOT / "_scratch/refs" / t["culture"] / f"{t['cells'][0] if t.get('cells') else t['id']}.jpg"   # everyday packs: a picture per id (tools/everyday_refs.py)
        if ref and ref.exists():
            sheet.paste(Image.open(ref).resize((S, S)), (x, y+LABEL))
        im = Image.open(path / "img" / f"{c}_color.png").convert("RGB")
        w = im.width//4
        for k, panel in enumerate((0, 1, 3)):
            sheet.paste(im.crop((panel*w, 0, (panel+1)*w, im.height)).resize((S, S), Image.LANCZOS), (x+(k+1)*S, y+LABEL))
    pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:])
