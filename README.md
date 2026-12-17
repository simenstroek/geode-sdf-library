# geode-sdf-library

A library of static architecture kit pieces and props as signed distance fields, made with [Geode](https://github.com/simenstroek/Geode), sorted by culture.

Contact sheets of every promoted asset, one per culture, are in `contact_sheets/` (regenerate with `python tools/contact_sheets.py`).

    <culture>/<category>/<id>/
      asset.sdf     the asset (metres, Y up, one layer per material)
      spec.json     the spec it was built from
      thumb.png     for browsing
      meta.json     name, brief, layers, size
      type.json     the brief and allowed size
      candidates/   every variant written for this type
      elo.json      ratings between those variants

To use an asset, open its `asset.sdf` in Geode. To add assets, see [AGENTS.md](AGENTS.md).
