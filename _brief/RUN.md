# Unattended run: culture packs (since 23 Dec 2026; replaces the older rules below)

**On hold since 25 Dec 2026, 03:40 (user): the everyday, food and vehicles redo comes first, `REDO.md`. Usage limits, number of workers and judging below hold for it too.**
**Everyday redo, workers (user, 25 Dec 2026): 4 Sonnet builders (about 12 simple types each) and 1 Opus builder (about 7: animals, clothes, people, figures) at once. Unattended: never stop to ask the user, decide and note it.** Common part of every builder prompt: `_brief/BUILDER.md`. What is left: `python tools/run/next.py`.

**Where the culture run stands, the next batches and how to set up a new machine: `HANDOFF.md`.**

Goal: every type of the ten packs. The user is away: do not ask, note problems and go on.

**Only these ten cultures (user, 24 Dec 2026):** Korean, Native American, Maori, First Nations, African, Latin American, Norse, Celtic, Chinese, Indian. Another agent reworks the older packs: do not touch them.

**No living people or animals, only statues (user, 24 Dec 2026).** Applies to every new type list and batch.

- **Usage:** pause at 90% of the 5-hour window (stop builders, resume them after the reset). Start no new batch above 80%, so running ones can finish. The weekly limit does not matter.
- **Workers (user, 23 Dec):** fewer agents, larger batches: at most 2 Sonnet builders with about 20 types each and 1 Opus builder with hero types (lowered by the user on 24 Dec) (`hero` in types.json). The 5-hour window runs out anyway and reading the briefs is a big fixed cost per agent, so save tokens per asset. Second rounds go to the same agent, in one message. Brief: `_brief/CULTURES.md`.
- **Geode:** set `GEODE_EXE` to your build (`HANDOFF.md`). Never start it without arguments.
- **Judging:** the manager looks at every piece on a `tools/review.py` sheet (reference beside render). Approve and promote, or send it back once with notes. Still weak after that: leave it unpromoted and list it in `HANDOFF.md` under "Redo".
- **After each batch:** add missing words to `vocab.json`, `python tools/tags.py test`, promote, `python tools/contact_sheets.py`, commit and push to main.
- **State:** STATE.md (not in git) is the running log of one machine. `HANDOFF.md` has what another machine needs: update it at the end of a round.

---

# Older run (16 to 23 Dec 2026), for reference

Started 2026-12-16 by the user's request. Runs for days. NEVER ask the user a question; if something needs permission or fails twice, skip it, note it in STATE.md, go on.

## Usage (check with get_usage before each batch)
- Do not start a batch if the 5-hour window is above 80% (wait for reset) or the weekly is above 80% (stop the run).
- Aim for at most 12% of the weekly limit per day.
- One worker at a time. Sonnet for building, Haiku for simple checks. No Elo runs.
- Keep the manager's context small: view one batch sheet per batch, nothing else.

## Batch loop
1. Pick the next 3 types without meta.json (order: medieval/types.json, then japanese, then cyberpunk, space_opera, classic_futurism, art_deco, post_apocalypse, space_ships).
2. Start one Sonnet worker: "Read E:\SdfLibrary\_brief\WORKER.md and do these three types: ..."
3. When it reports: view its sheet (_scratch/batch_NN.png), send it to the user with SendUserFile (one line caption naming the types and anything weak).
4. Add reported missing words to `vocab.json` (`_brief/TAGS.md` section 4), run `python tools/tags.py test`. Fix only clear failures (send back to the worker once). Then `git add -A; git commit; git push` in E:\SdfLibrary, log one line in STATE.md, start the next batch.
5. A new culture needs <culture>/types.json first (40-60 types, see AGENTS.md scope), written by a Sonnet worker.

Daily pacing (set 2026-12-17): the weekly limit resets 2026-12-22T03:00Z, so aim for at most about 8% of weekly per day. Dec 17 ended at weekly 38%: start no batch until Dec 18 00:00 local. Dec 18 line: pause for the day at weekly 46%; Dec 19 at 54%; Dec 20 at 62%; Dec 21 at 70%. Hard stop at 80%.

User override (2026-12-17): the daily pause lines above are void. Run continuously until weekly reaches 70% (stop there); still skip a batch while the 5-hour window is above 80%.

Stop state (2026-12-17 evening): weekly usage reached 69%, so the run is stopped at the user's 70% line. Space Opera, Classic Futurism and Art Deco are all 60/60. Next work when allowed: write post_apocalypse/types.json (Sonnet worker, 60 types, same schema, max_dim_m [min, max] with max-min >= 0.4), run `python tools/lib.py init post_apocalypse/types.json`, then batches as before; after that space_ships. Weekly usage resets 2026-12-22T03:00Z: heartbeats after that time may resume (check get_usage first; start nothing while weekly is at or above 70% or the 5-hour window is above 80%).
