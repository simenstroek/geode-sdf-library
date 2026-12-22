"""Judging sheet: one row per asset, iso large, then front, side, back.  python tools/judge_sheet.py OUT.png <type dir>:cNN ..."""
import json, pathlib, sys
from PIL import Image, ImageDraw


def count(shapes):
    return sum(1 + count(s.get("children", [])) for s in shapes)


rows = []
for a in sys.argv[2:]:
    d, c = a.rsplit(":", 1)
    d = pathlib.Path(d)
    im = Image.open(d / "img" / f"{c}_color.png").convert("RGB")
    w = im.width // 4
    row = Image.new("RGB", (640 + 3 * 400, 640), (24, 28, 36))
    row.paste(im.crop((0, 0, w, im.height)).resize((640, 640)), (0, 0))
    for i in (1, 2, 3):
        row.paste(im.crop((i * w, 0, i * w + w, im.height)).resize((400, 400)), (640 + (i - 1) * 400, 120))
    spec = json.load(open(d / "candidates" / f"{c}.json", encoding="utf8"))
    ImageDraw.Draw(row).text((8, 8), f"{d.name} {c}  {sum(count(l['shapes']) for l in spec['layers'])} primitives", fill=(255, 255, 255), font_size=20)
    rows.append(row)
g = Image.new("RGB", (rows[0].width, 640 * len(rows)))
for i, r in enumerate(rows):
    g.paste(r, (0, 640 * i))
g.save(sys.argv[1])
