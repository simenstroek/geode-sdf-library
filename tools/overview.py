"""One sheet of every promoted asset in a culture: python overview.py roman"""
from render import ROOT
import json, pathlib, sys
from PIL import Image, ImageDraw
root = ROOT / sys.argv[1]
metas = sorted(root.rglob("meta.json"), key=lambda p: p.as_posix())
cols, s = 8, 300
g = Image.new("RGB", (cols * s, (len(metas) + cols - 1) // cols * s), (24, 28, 36))
for i, m in enumerate(metas):
    tile = Image.open(m.parent / "thumb.png").convert("RGB").resize((s, s))
    ImageDraw.Draw(tile).text((6, 6), m.parent.name, fill=(255, 255, 255))
    g.paste(tile, ((i % cols) * s, (i // cols) * s))
out = ROOT / "_scratch" / f"{sys.argv[1]}_overview.png"
g.save(out)
print(out, len(metas), "assets; oversize or missing files:", [m.parent.name for m in metas if not (m.parent / "asset.sdf").exists()])
