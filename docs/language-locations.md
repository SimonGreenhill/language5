# Language locations

## Before

`Location` rows (2014–2019 one-off load, hand edits) keyed by ISO code only. Languages without an ISO code, e.g. `molet-kasu` (`mole1239`), had no map even when Glottolog had coordinates.

## Now

- `Location` keyed by `glottocode` (unique, required). `isocode` dropped; migration `0009` deletes the old rows.
- `sync_locations <glottolog-cldf/cldf> [--apply]` fills rows from Glottolog `languages.csv` for every glottocode used by a TNG language. Dry run by default.
- `locations_for(languages)` (`core/models.py`) is the single lookup, used by the language page, minimap, word/cognate maps and `/api/v1/languagemap/`.
- `/api/v1/languagemap/` was capped at 1000 records by tastypie; now uncapped (1054 locally).

Local data, Glottolog v5.4: 1068 of 1081 languages located (was 998). Unlocated: 12 without glottocode (mostly proto-languages), plus `proto-lower-sepik` (`lowe1437`, a family node without coordinates).

## Deploy

    git pull && manage.py migrate        # empties locations: maps blank until next step
    manage.py sync_locations <cldf>      # dry run
    manage.py sync_locations <cldf> --apply
    collectstatic / restart uWSGI
