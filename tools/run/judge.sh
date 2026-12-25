#!/bin/bash
# Judge a redo batch: gates for all, and picture | front three-quarter | front | side of each candidate in OUT_1.png, OUT_2.png ... (six a sheet)
# bash tools/run/judge.sh OUT dir:cNN ...
out=$1; shift
python tools/gates.py "$@" | tail -20 &
python - "$out" "$@" <<'P' &
import sys, json, pathlib
from PIL import Image, ImageDraw, ImageFont
out, S, f = sys.argv[1], 440, ImageFont.load_default(20)
items = sys.argv[2:]
for n in range(0, len(items), 6):
    part = items[n:n+6]; im = Image.new("RGB", (S*4+20, (S+30)*len(part)), (10, 12, 16)); g = ImageDraw.Draw(im)
    for i, it in enumerate(part):
        d, c = it.rsplit(":", 1); p = pathlib.PurePosixPath(d); y = i*(S+30); g.text((6, y+3), f"{p.name} {c}", fill="white", font=f)
        r = pathlib.Path("_scratch/refs")/p.parts[0]/f"{p.name}.jpg"
        if r.exists(): im.paste(Image.open(r).convert("RGB").resize((S, S)), (0, y+28))
        a = Image.open(f"{d}/img/{c}_color.png").convert("RGB"); w = a.width//4
        for k in range(3): im.paste(a.crop((k*w, 0, k*w+w, a.height)).resize((S, S), Image.LANCZOS), ((k+1)*(S+6), y+28))
    im.save(f"{out}_{n//6+1}.png")
P
wait
