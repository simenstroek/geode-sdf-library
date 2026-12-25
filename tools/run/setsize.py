"""Correct a type's allowed size in type.json and in <pack>/types.json: python tools/run/setsize.py TYPE_DIR MIN MAX (metres)"""
import json, pathlib, re, sys
d, lo, hi = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
i = json.loads((d / "type.json").read_text(encoding="utf-8"))["id"]
for p in (d / "type.json", pathlib.Path(d.parts[0]) / "types.json"):
    b = p.read_bytes().decode("utf-8"); m = re.search(r'"id":\s*"%s"' % re.escape(i), b)
    if not m: print("not in", p); continue
    n, k = re.subn(r'("max_dim_m":\s*\[\s*)[\d.]+(\s*,\s*)[\d.]+', rf'\g<1>{lo}\g<2>{hi}', b[m.start():], count=1)
    p.write_bytes((b[:m.start()]+n).encode("utf-8")); print(p, k)
