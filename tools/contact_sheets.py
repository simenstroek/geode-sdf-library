"""Write contact_sheets/<culture>.png: every promoted asset's thumbnail, labelled by id. Run from the repo root.
Usage: python tools/contact_sheets.py [culture ...]   (none named: all)"""
import glob, math, os, sys
from PIL import Image, ImageDraw

S, COLS, LABEL = 256, 10, 18
os.makedirs("contact_sheets", exist_ok=True)
for types in sorted(glob.glob("*/types.json")):
    cul = os.path.dirname(types)
    if sys.argv[1:] and cul not in sys.argv[1:]:
        continue
    thumbs = sorted(glob.glob(f"{cul}/*/*/*/thumb.png"))
    if not thumbs:
        continue
    rows = math.ceil(len(thumbs) / COLS)
    sheet = Image.new("RGB", (COLS * S, rows * (S + LABEL)), (23, 27, 36))
    d = ImageDraw.Draw(sheet)
    for i, p in enumerate(thumbs):
        x, y = (i % COLS) * S, (i // COLS) * (S + LABEL)
        sheet.paste(Image.open(p).convert("RGB").resize((S, S)), (x, y + LABEL))
        d.text((x + 4, y + 3), os.path.basename(os.path.dirname(p))[:36], fill=(220, 220, 220))
    sheet.save(f"contact_sheets/{cul}.png", optimize=True)
    print(cul, len(thumbs))
