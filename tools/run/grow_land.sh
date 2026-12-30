#!/bin/bash
# grow_land.sh "message" id ... : promote judged things of _brief/GROW.md, commit, merge origin/main, push
set -e; cd "$(dirname "$0")/../.."; msg="$1"; shift
until mkdir _scratch/landing 2>/dev/null; do sleep 3; done; trap "rmdir _scratch/landing" EXIT   # one landing at a time
python tools/grow.py land "$@"
python tools/tags.py test | tail -1
git add tools _brief vocab.json everyday/types.json food/types.json vehicles/types.json
python - "$@" <<'P' | tr -d '\r' | xargs git add
import sys; sys.path[:0] = ["tools"]
from grow import where, ROOT
for i in sys.argv[1:]:
    if (where(i) / "asset.sdf").exists(): print(where(i).relative_to(ROOT).as_posix())
P
git commit -qm "$msg

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
for try in 1 2 3 4; do   # another machine may push in between
  git fetch -q; git merge-base --is-ancestor origin/main HEAD || git merge -q --no-edit origin/main
  if git push -q origin HEAD:main; then break; fi
done; git status -sb | head -1; git log --oneline -1
