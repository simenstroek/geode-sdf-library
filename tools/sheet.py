"""Iso views side by side: python tools/sheet.py OUT.png <type dir>:cNN ..."""
import pathlib, sys
from PIL import Image

ims = []
for a in sys.argv[2:]:
    d, c = a.rsplit(":", 1)
    im = Image.open(pathlib.Path(d) / "img" / f"{c}_color.png")
    ims.append(im.crop((0, 0, im.width // 4, im.height)).resize((800, 800)))
g = Image.new("RGB", (800 * min(3, len(ims)), 800 * ((len(ims) + 2) // 3)), (24, 28, 36))
for i, im in enumerate(ims):
    g.paste(im, ((i % 3) * 800, (i // 3) * 800))
g.save(sys.argv[1])
