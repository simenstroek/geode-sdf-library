"""python tools/run/weigh_sheet.py 16 17   the weights in index.json of what is promoted from these sheets (run tools/index.py first)"""
import json, sys; sys.path[:0] = ["tools"]
import grow
ix = {r["path"].split("/")[-1]: r for r in json.load(open("index.json", encoding="utf-8"))}
for n in sys.argv[1:]: print(n, " ".join(f"{i}={ix[i]['mass_kg']:.3g}" for i in (grow.tid(r["name"]) for r in grow.sheet(n)) if i in ix))
