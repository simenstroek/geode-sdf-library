# Worker instructions: build three asset types

Repo E:\SdfLibrary. Read AGENTS.md, _brief/GUIDE.md, _brief/JUDGING.md and _brief/TAGS.md first. Before you write a design, read _brief/CONSTRUCTION.md: write the construction plan, then open every recipe in its index whose technique fits any part of your object (adapt it, do not paste it). Geode: set GEODE_EXE=E:/_Noiser/target/release/geode.exe.

For each of your three types (folder <culture>/<category>/<id>/ with type.json):
1. Decide the layers (one material each, moving parts apart) and write the `tags` block, both from _brief/TAGS.md. Write ONE strong design as a Python function producing the spec (helpers: tools/med_lib.py, tools/hand_batch4.py; example: tools/hand_med1.py). Put your script in tools/designs/<first_type_id>.py. Write it to candidates/c01.json (or the next free number), plus a second variant c02 only if it is cheap (a parameter change that reads visibly different).
2. `python tools/lib.py build <dir>`; all gates must pass.
3. LOOK at img/cNN_color.png. Check it against the judge's rules. At most two revision rounds.
4. `python tools/lib.py promote <dir> cNN`.
Then make one sheet: `python tools/sheet.py _scratch/batch_NN.png <dir1>:cNN <dir2>:cNN <dir3>:cNN` (NN is given to you).
Sharpness: Geode shapes default to a soft blend and round (about 0.02 and 0.1). Set both explicitly: blend 0 between distinct parts, small round (0 to 0.02) on hard edges.
Do not touch other type folders, do not commit, do not run elo.py, run one render at a time. Be economical: read only what you need.
Report in at most 5 lines: the three candidates promoted, what is still weak, and any `missing word:` for vocab.json.
