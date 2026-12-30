#!/bin/bash
# claim one open sheet of _brief/GROW.md: tools/run/claim.sh 14   (pushes the claim, then makes the type folders)
cd "$(dirname "$0")/../.."; git pull -q --no-rebase --no-edit || exit 1
python - "$1" "$(LC_ALL=C date '+%-d %b %Y')" <<'P' || exit 1
import sys
n,day=sys.argv[1:]; p='_brief/GROW.md'; s=open(p,encoding='utf8').read(); i=s.index(f'\n## {n}. '); j=s.index('Claim:',i); e=s.index('\n',j)
if s[j:e].strip()!='Claim: open.': sys.exit('not open: '+s[j:e])
open(p,'w',encoding='utf8',newline='\n').write(s[:j]+f"Claim: the library's machine (4 Sonnet builders, judged by Opus), {day}."+s[e:])
P
git add _brief/GROW.md; git commit -qm "Grow sheet $1 claimed by the library's machine

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
git push -q || { echo "PUSH REFUSED: pull and look"; exit 1; }
python tools/grow.py init "$1"; echo claimed "$1"
