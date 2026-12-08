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

    git pull && manage.py migrate        # empties locations and prunes their history: maps blank until next step
    manage.py sync_locations <cldf>      # dry run
    manage.py sync_locations <cldf> --apply
    collectstatic / restart uWSGI

## Languages without a glottocode (no location)

Suggestions from Glottolog v5.4, to check before setting. None applied.

| TNG slug | Suggestion | Confidence |
|---|---|---|
| magi-musak | `musa1266` Aisi (ISO mmq, alias Musak) | medium: Glottolog puts it in East Sogeram, TNG in Wanang/Emuan |
| unknown1 (possibly Konomala) | `kono1269` Konomala | low: name says "possibly"; Austronesian |
| proto-north-adelbert | `nort3379` Northern Adelbert, or `grea1298` Greater Northern Adelbert | medium |
| proto-tibor-omosa | none; nearest `kumi1250` Kumil-Tibor, `omos1240` Omosan | low |
| proto-pihom | none; Glottolog splits Pihom into Kumil-Tibor and Omosan | none |
| proto-isumrud | none (Ross's Isumrud: Dimir, Kowan, Mabuso, not a Glottolog node) | none |
| proto-central-sogeram | none; parent `soge1235` Sogeram | none |
| proto-sub-rai | none; parent `raic1241` Rai Coast | none |
| proto-eleman-koriki | none; nearest `nucl1580` Eleman | low |
| kupera-pukwa, mowata | no name match | none |
| mohr | `mohr1238` Mohrano (dialect, name only) | low |

`proto-lower-sepik` has `lowe1437`, a family node with no coordinates in Glottolog.
