"""What is left of my redo list, split by builder: python tools/run/next.py [N]  (types named in _scratch/running.txt are left out)"""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[2]; n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
run = set((R/"_scratch/running.txt").read_text().split()) if (R/"_scratch/running.txt").exists() else set()
left = [t for t in (R/"_brief/redo_first_559.txt").read_text().split() if json.loads((R/t/"type.json").read_text(encoding="utf-8")).get("redo") and t.rsplit("/", 1)[1] not in run]
opus = lambda t: any(k in t for k in ("/animals/", "/clothing/", "/people/", "/statues/")) or t.endswith("_figure") or t.rsplit("/", 1)[1] in ("rag_doll", "puppet", "unicorn", "pizza", "popcorn", "cookie", "oak_tree", "cloud")
for name, L in (("OPUS", [t for t in left if opus(t)]), ("SONNET", [t for t in left if not opus(t)])):
    print(f"{name}: {len(L)} left")
    for t in L[:n]:
        d = json.loads((R/t/"type.json").read_text(encoding="utf-8")); print(" ", t, d.get("max_dim_m"), d.get("brief", "")[:170])
