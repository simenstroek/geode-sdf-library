#!/bin/bash
# land.sh "message" dir:cNN ...  : promote (4 at a time), tag self-check alongside, redraw touched sheets in parallel, commit, merge origin/main, push
set -e
cd "$(dirname "$0")/../.."   # GEODE_EXE, or a Geode clone next to this repo (tools/render.py)
msg="$1"; shift; T=_scratch/land_$$; mkdir -p $T; rm -f $T/ok_*   # a process id can come back: no names of an earlier landing
python tools/tags.py test > $T/tags.txt 2>&1 & tags=$!
printf '%s\n' "$@" | xargs -P 4 -I{} bash -c 'it="{}"; if python tools/lib.py promote "${it%:*}" "${it##*:}"; then echo "${it%:*}" > "'$T'/ok_$(echo "${it%:*}" | tr / _)"; else echo "NOT PROMOTED $it"; fi' || true
wait $tags || { echo "TAG SELF-CHECK FAILED"; cat $T/tags.txt; exit 1; }
cat $T/tags.txt
ok=$(cat $T/ok_* 2>/dev/null || true); [ -n "$ok" ] || { echo "nothing promoted"; exit 1; }
cults=$(echo "$ok" | cut -d/ -f1 | sort -u)
pids=""; for c in $cults; do [ -f contact_sheets/$c.png ] || [ ! -f $c/types.json ] || case $c in everyday|food|vehicles) continue;; esac   # hundreds of pieces: a sheet of these would swell the repo at every landing
  python tools/contact_sheets.py $c & pids="$pids $!"; done
for p in $pids; do wait $p; done
python - $ok <<'P'
import pathlib, re, sys   # a promoted piece is no longer waiting for its redo (_brief/REDO.md)
for d in sys.argv[1:]:
    q = pathlib.Path(d, "type.json"); s = q.read_text(encoding="utf-8"); n = re.sub(r',\s*"redo": "[^"]*"', "", s)
    if n != s: q.write_text(n, encoding="utf-8", newline="\n")
P
git add $ok tools _brief vocab.json AGENTS.md README.md; for c in $cults; do [ ! -f contact_sheets/$c.png ] || git add contact_sheets/$c.png; done
git commit -q -m "$msg

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
# never stash or rebase: builders have half-written files in this tree. A merge leaves uncommitted files alone.
git fetch -q; git merge-base --is-ancestor origin/main HEAD || git merge -q --no-edit origin/main
git push -q
echo "landed $(echo "$ok" | wc -l)"; git status -sb | head -1; git log --oneline -1
