#!/bin/bash
# land judged things of _brief/GROW.md: tools/run/grow_land.sh "message" id ...   (promote c01, list the types, commit, merge, push)
cd "$(dirname "$0")/../.."; msg="$1"; shift
python tools/grow.py land "$@" || exit 1
for i in "$@"; do git add $(python -c "
import sys;sys.path.insert(0,'tools')
import grow;print(grow.where('$i').relative_to(grow.ROOT).as_posix())"); done
git add tools vocab.json everyday/types.json food/types.json vehicles/types.json
python tools/tags.py test | tail -1
git commit -qm "$msg

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
git pull -q --no-rebase --no-edit && git push -q; git status -sb | head -1; git log --oneline -1
