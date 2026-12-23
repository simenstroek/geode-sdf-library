# Unattended run: manager rules (this session manages, workers build)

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
