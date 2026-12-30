#!/bin/bash
# grow_land.sh "message" id ... : promote judged things of _brief/GROW.md, commit, merge origin/main, push, and check that they arrived
set -eo pipefail; cd "$(dirname "$0")/../.."; msg="$1"; shift
until mkdir _scratch/landing 2>/dev/null; do sleep 3; done; trap 'rmdir _scratch/landing' EXIT   # one landing at a time
trap 'echo "LANDING FAILED at line $LINENO: $msg"' ERR
[ ! -e .git/MERGE_HEAD ] || { echo "LANDING FAILED: a merge is unfinished"; exit 1; }
python tools/grow.py land "$@"
python tools/tags.py test | tail -1
git add tools _brief vocab.json everyday/types.json food/types.json vehicles/types.json 2>/dev/null
python - "$@" <<'P' | tr -d '\r' | xargs git add 2>/dev/null
import sys; sys.path[:0] = ["tools"]
from grow import where, ROOT
for i in sys.argv[1:]:
    if (where(i) / "asset.sdf").exists(): print(where(i).relative_to(ROOT).as_posix())
P
git diff --cached --quiet || git commit -qm "$msg

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
ok=
for try in 1 2 3 4 5; do   # another machine may push in between
  git fetch -q
  git merge-base --is-ancestor origin/main HEAD || git merge -q --no-edit origin/main >/dev/null 2>&1 || { python tools/run/merge_types.py; git commit -q --no-edit; }
  if git push -q origin HEAD:main 2>/dev/null; then ok=1; break; fi
done
[ -n "$ok" ] || { echo "LANDING FAILED: could not push: $msg"; exit 1; }
git fetch -q
python - "$@" <<'P'
import subprocess, sys; sys.path[:0] = ["tools"]
from grow import where, ROOT
there = set(subprocess.run(["git", "ls-tree", "-r", "--name-only", "origin/main"], capture_output=True, text=True).stdout.split("\n"))
lost = [i for i in sys.argv[1:] if where(i).relative_to(ROOT).as_posix() + "/asset.sdf" not in there]
print(f"ON GITHUB: {len(sys.argv)-1-len(lost)} of {len(sys.argv)-1}" + (f"  MISSING: {lost}" if lost else "")); sys.exit(bool(lost))
P
