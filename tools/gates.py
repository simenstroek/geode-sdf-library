"""Says which candidates of a batch really pass: python tools/gates.py <type dir>:cNN ...  Builds nothing, reads status.json."""
import json, pathlib, sys

bad = 0
for item in sys.argv[1:]:
    path, c = item.rsplit(":", 1)
    d = pathlib.Path(path); cand = d / "candidates" / f"{c}.json"; st = d / "status.json"
    s = json.loads(st.read_text(encoding="utf-8")).get(c) if st.exists() else None
    if not cand.exists(): why = "no such candidate"
    elif not s: why = "not built"
    elif cand.stat().st_mtime > st.stat().st_mtime: why = "changed after its last build"
    elif not s["ok"] or s.get("tags"): why = "; ".join([s["why"], *map(str, s.get("tags") or [])]).strip("; ")
    else: continue
    bad += 1; print("FAIL", item, why)
print(f"{len(sys.argv)-1-bad} of {len(sys.argv)-1} pass"); sys.exit(bool(bad))
