"""python tools/run/sheet_done.py 14 15 ...   marks sheets of _brief/GROW.md as done, when every thing on them has a promoted asset"""
import sys, datetime; sys.path[:0] = ["tools"]
import grow
p = grow.ROOT / "_brief/GROW.md"; s = p.read_text(encoding="utf-8")
for n in sys.argv[1:]:
    left = [grow.tid(r["name"]) for r in grow.sheet(n) if not (grow.where(grow.tid(r["name"])) / "asset.sdf").exists()]
    if left: print(n, "not done:", left); continue
    i = s.index(f"\n## {n}. "); j = s.index("Claim:", i); e = s.index("\n", j); d = datetime.date.today()
    s = s[:j] + f"Claim: done, the library's machine, {d.day} {d:%b %Y}." + s[e:]; print(n, "done")
p.write_text(s, encoding="utf-8", newline="\n")
