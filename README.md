# geode-sdf-library

A library of static architecture kit pieces and props as signed distance fields, made with [Geode](https://github.com/simenstroek/Geode), sorted by culture.

Contact sheets of every promoted asset, one per culture, are in `contact_sheets/` (regenerate with `python tools/contact_sheets.py`).

    <culture>/<category>/<id>/
      asset.sdf     the asset (metres, Y up; new ones have one material per layer)
      spec.json     the spec it was built from
      thumb.png     for browsing
      meta.json     name, brief, layers, size, and tags: what it is, each layer's material, moving parts
      type.json     the brief and allowed size
      candidates/   every variant written for this type
      elo.json      ratings between those variants

`vocab.json` holds the words used in tags, with a tree of materials and how they behave (flammable, brittle, ...). The format is in [_brief/TAGS.md](_brief/TAGS.md). Tagging started on 23 December 2026, so most older assets have no tags yet; `python tools/tags.py` counts them. `python tools/index.py` writes `index.json`, a searchable list of the tagged assets with size, weight and behaviour.

To use an asset, open its `asset.sdf` in Geode. To add assets, see [AGENTS.md](AGENTS.md).
