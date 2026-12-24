#!/bin/bash
# post.sh <culture> <post dir>: enter a landed corner post in vocab.json, test, commit, push
set -e; cd "$(dirname "$0")/../.."; test -f "$2/meta.json"
python - "$1" "$2" <<'P'
import sys,re,json,pathlib
q=pathlib.Path('vocab.json'); s=q.read_text(encoding='utf-8'); c,p=sys.argv[1:]
d=json.loads(s)['corner_posts']; d[c]=p
s=re.sub(r' "corner_posts": \{.*?\n \}', lambda m:' "corner_posts": {\n'+',\n'.join(f'  "{k}": "{d[k]}"' for k in sorted(d))+'\n }', s, count=1, flags=re.S)
json.loads(s); q.write_text(s,encoding='utf-8',newline='\n')
P
python tools/tags.py test; git add vocab.json; git commit -q -m "Corner post for $1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"; git push -q; git status -sb | head -1; git diff HEAD~1 --stat | tail -2
