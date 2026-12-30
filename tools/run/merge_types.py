"""Both machines add types at the end of <pack>/types.json: when a merge stops there, keep both sides (all of theirs, then ours that are new)."""
import json, subprocess, sys
git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, encoding="utf-8", check=True).stdout
bad = git("diff", "--name-only", "--diff-filter=U").split()
if not bad or any(not f.endswith("/types.json") for f in bad): sys.exit(f"by hand: {bad}")
for f in bad:
    base, ours, theirs = (json.loads(git("show", f":{k}:{f}")) for k in (1, 2, 3)); b, o = ({t["id"]: t for t in x} for x in (base, ours)); t_ids = {t["id"] for t in theirs}
    both = [t["id"] for t in ours if t["id"] in t_ids and t["id"] not in b]; changed = [i for i in b if o.get(i) != b[i]]
    if both or changed: sys.exit(f"{f}: added on both sides {both}, changed or removed here {changed}")
    s = git("show", f":3:{f}"); new = [t for t in ours if t["id"] not in t_ids]
    out = s.rstrip().rstrip("]").rstrip() + ",\n" + ",\n".join(" " + json.dumps(t) for t in new) + "\n]\n"
    n = len(json.loads(out)); open(f, "w", encoding="utf-8", newline="\n").write(out); git("add", f); print(f, "theirs", len(theirs), "+ ours", len(new), "=", n)
git("commit", "--no-edit"); print("merged")
