"""Settles a merge where two machines both added types at the end of <pack>/types.json: theirs, plus ours they do not have yet.
python tools/run/merge_types.py    during a merge; stops with an error when anything else is in conflict"""
import json, subprocess, sys
git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, encoding="utf-8", check=True).stdout
open_ = [f for f in git("diff", "--name-only", "--diff-filter=U").split("\n") if f]
other = [f for f in open_ if not f.endswith("/types.json")]
if other: sys.exit(f"IN CONFLICT, settle by hand: {other}")
for f in open_:
    ours, theirs = json.loads(git("show", f":2:{f}")), git("show", f":3:{f}"); have = {t["id"] for t in json.loads(theirs)}
    new = [t for t in ours if t["id"] not in have]
    text = theirs.rstrip().rstrip("]").rstrip() + "".join(",\n " + json.dumps(t) for t in new) + "\n]\n"
    assert len(json.loads(text)) == len(have) + len(new)
    open(f, "w", encoding="utf-8", newline="\n").write(text); git("add", f); print(f"{f}: theirs and {len(new)} of ours")
