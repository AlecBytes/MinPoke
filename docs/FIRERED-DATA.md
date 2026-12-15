# English FireRed data

The shipped pack covers the original English Pokémon FireRed in Generation III. Its Kanto Dex contains 151 entries and its National Dex contains 386. National membership describes the game's reference catalog. The schema 2 Pokédex and details files describe the catalog. The version 1 guide supplement covers known encounter and compatibility records. Each species has a single listing. Deoxys uses FireRed's Attack Forme for its base stats and learnset.

## Inputs and transformation

The importer uses PokéAPI CSVs at commit `5787c890a4d0650e4c624bf1d17e5e7286b4500c`. File names and SHA-256 hashes, including the upstream notice, are in [firered-inputs.json](../scripts/firered-inputs.json). The importer takes original Kanto slots 1–151 and National slots 1–386 and joins English species names and stable PokéAPI species identifiers. The default Pokémon row supplies the key for the type and stat tables, with the Attack Forme row used for Deoxys. The earliest historical cutoff at or after Generation III takes precedence over current types and stats. This preserves Electric/Steel Magnemite while restoring Normal Clefairy and Psychic Gardevoir. [Pinned CSVs](https://github.com/PokeAPI/pokeapi/tree/5787c890a4d0650e4c624bf1d17e5e7286b4500c/data/v2/csv) · [Pokémon type history documentation](https://pokeapi.co/docs/v2#pokemon-section)

Independently compared all 386 National slots and ordered Generation III type lists with the FireRed reference at `ce6406d8c2eaf46d543c8a2606de0c3cb1951982`. The comparison normalized punctuation in identifiers and collapsed repeated slots for monotypes. All 386 matched. The first 151 matched the Kanto slice through Mew. [FireRed dex constants](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/include/constants/pokedex.h) · [FireRed species types](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/src/data/pokemon/species_info.h)

The learnset joins the `firered-leafgreen` version group and `level-up` method by identifier. It preserves move ordering within the same level and labels level 1 rows **Start**. The verifier compares all 386 ordered learnsets and stat lines to the original FireRed tables, including FireRed-specific Deoxys stats and level-15 Taunt. The checked-in factual adjustments restore Dugtrio's reference learnset and ten move records that differ from the CSV-derived values. [FireRed level-up tables](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/src/data/pokemon/level_up_learnsets.h) · [Deoxys stats and evolution methods](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/src/pokemon.c)

The 354 move IDs come from the FireRed move range and use stable PokéAPI identifiers. The importer walks the move changelog backward to FireRed/LeafGreen in version-group order. The verifier compares name, type, PP and applicable numeric power and accuracy to the FireRed move records. Curse uses the pack's move-only `unknown` type (`???`). Move rows use `-` where a field is missing or has no single applicable value, including type and power for Hidden Power, fixed-damage power and moves without a regular accuracy roll. Displayed accuracy is a base percentage. [FireRed move table](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/src/data/battle_moves.h) · [FireRed move-summary discrepancies](https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_III)

The 184 evolution links are concise factual records derived from the FireRed table and checks in the evolution, party, and Pokémon routines. National-only targets require the National Dex. Eevee's Espeon and Umbreon branches are marked unavailable in FireRed because there is no day/night clock. Feebas needs 170 Beauty, which can be raised in the Hoenn games before trading. Shedinja requires a free party slot when Nincada evolves into Ninjask. These rules describe the evolution step. [FireRed evolution table](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/src/data/pokemon/evolution.h) · [Evolution scene checks](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/src/evolution_scene.c) · [Item evolution gating](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/src/party_menu.c)

## Distribution

MinPoke code uses the repository GPLv3 license. The distributed data is a transformation of PokéAPI's factual tables and short names for identification. It includes the upstream BSD-style redistribution notice and trademark attribution. The original bitmap glyphs are MinPoke code. Game descriptions, artwork, sprites, ROM binaries and FireRed decompilation code are excluded. The decompilation is a verification reference. [Pinned PokéAPI license](https://github.com/PokeAPI/pokeapi/blob/5787c890a4d0650e4c624bf1d17e5e7286b4500c/LICENSE.md)

## Regenerate explicitly

Use Python 3.11 or later. This downloads the pinned files and verifies them before writing compact UTF-8 JSON.

```powershell
python scripts/import_firered.py --source .work/pokeapi --fetch
python scripts/import_firered.py --source .work/pokeapi --output .work/firered-again
python scripts/verify_firered_details.py --source .work/pokeapi --reference .work/firered-reference --fetch
```

For an offline import, omit `--fetch` and supply the files listed in the CSV checksum lock, including `LICENSE.md`. The independent verifier downloads or reads the files pinned in [firered-reference.json](../scripts/firered-reference.json). Verification inputs stay in the local ignored directory. [firered-facts.json](../scripts/firered-facts.json) contains only the resulting factual corrections and short evolution rules. The GBA compiler uses the checked-in pack and embeds the tables in the ROM.

The Clockwork fixture has independent type and move IDs, two dex scopes, and variants that share a display name. Its evolution links exercise a custom method and unknown availability. `scripts/test_guide.py` exercises the fixture and an independent synthetic type chart.

## FireRed guide supplement

`data/firered/guide.json` has its own version field. It extends the checked-in base files from PR #15 at `0853dbbce5c287a67c085734e60840039c9b2039`. The game version stays FireRed. The build requires neither a game ROM nor network access after fetching its build dependencies.

- **Type chart.** All 289 historical matchups agree with the pinned independent engine table, including the two conditional immunities in its normal type-only state. [FireRed battle engine](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/src/battle_main.c)
- **Learn methods.** FireRed/LeafGreen machine, tutor and egg rows are cross-checked against the pinned FireRed tables. The ROM shows the verified intersection, plus the three Cape Brink starter tutors, who require maximum friendship. The independent comparison matched 12,264 rows and flagged 27 CSV-only and 24 reference-only rows before adding the three scripted tutors. Omitted rows may reflect version, naming, or source disagreements. Egg rows describe the offspring learnset. Transfer and breeding chains, and tutor access conditions beyond compatibility, remain outside this dataset. [Machine table](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/src/data/pokemon/tmhm_learnsets.h) ? [Tutor table](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/src/data/pokemon/tutor_learnsets.h)
- **Encounters.** The importer selects FireRed only, compares each wild slot fingerprint with the independent FireRed tables by method, and checks sums of 100. Displayed percentages are slot shares within a method once an encounter occurs. Levels are the lowest and highest verified slots for the species in that area and method. Gifts, trades, static encounters and roamers have separate methods with no wild-rate percentage. The audit matched 315 wild area/method tables and all nine in-game trade pairs. Selected access and offer conditions are shown where the data supports them. Event-only access can be labeled even where original distribution is unavailable. "No verified locations" means this guide lacks a verified route, which can include species acquired through evolution, breeding or transfers. TM and HM locations are in [move sources](MOVE-SOURCES.md). Other item locations are deferred. [Wild encounter table](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/src/data/wild_encounters.json) ? [In-game trades](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/src/data/ingame_trades.h)

To regenerate, save the additional files named in `scripts/firered-guide-inputs.json` from the same pinned Pok?API CSV tree into `.work/pokeapi-gba`. Check out the independent reference at the revision above in `.work/firered-upstream`. The importer verifies both lockfiles and the base CSV lock before proceeding.

```sh
python3 scripts/import_firered_guide.py --source .work/pokeapi --extra .work/pokeapi-gba --reference .work/firered-upstream
python3 scripts/compile_guide.py
```

## Generation III expansion audit

`scripts/audit_gen3.py` checks pinned PokéAPI inputs and independent references. All 202 Hoenn Dex slots agree with the Ruby/Sapphire and Emerald tables. The wild audit compares the species, level bounds and slot weights of each CSV area and method with reference fingerprints for the selected edition. Equal fingerprints can occur at multiple locations, so map identity and access conditions require separate checks.

| Edition | CSV tables with matching fingerprints | CSV tables with unmatched fingerprints | Reference map and method tables |
| --- | ---: | ---: | ---: |
| FireRed | 315 | 0 | 327 |
| LeafGreen | 315 | 0 | 327 |
| Ruby | 258 | 1 | 283 |
| Sapphire | 258 | 1 | 283 |
| Emerald | 270 | 1 | 315 |

Mirage Island (CSV area 1223) accounts for all three unmatched Hoenn fingerprints. The CSV combines Wynaut into one level 5–50 row with 100% of land slots. The Ruby, Sapphire and Emerald references each distribute that same share across ten distinct levels, from 5 to 50 in increments of 5. The Route 130 scripts gate the island layout on Mirage Island being present. Use the reference slots for import and retain the island access condition. The audit counts use the references' map tables, so Emerald's separately defined Battle Pyramid and Battle Pike encounter groups are outside these counts. Edition-specific acquisitions, availability and access still need separate data and checks. [Pinned reference files](../scripts/gen3-reference.json)

## Five-edition import

Run `scripts/import_gen3.py` to regenerate LeafGreen, Ruby, Sapphire and Emerald. The script uses the existing PokéAPI and encounter CSV locks and independently SHA-256-pinned reference text files. The reference supplies edition stats, level-up and evolution tables and battle move values. Only extracted facts and short display labels are included. FireRed retains its existing importer and independent verifier. [Reference input hashes](../scripts/gen3-import-inputs.json)

```sh
python scripts/import_gen3.py --source .work/pokeapi --extra .work/pokeapi-gba \
  --pokefirered .work/firered-upstream --pokeruby .work/pokeruby \
  --pokeemerald .work/pokeemerald --output data
```

| Edition | Regional / National entries | Moves and machines | Verified CSV trades | Matched wild area and method tables after corrections |
| --- | --- | --- | ---: | ---: |
| FireRed | Kanto 151 / 386 | 354 moves, 50 TMs, 8 HM compatibility entries | 9 | 315 |
| LeafGreen | Kanto 151 / 386 | 354 moves, 50 TMs, 8 HM compatibility entries | 9 | 315 |
| Ruby | Hoenn 202 / 386 | 354 moves, 50 TMs, 8 HMs | 3 | 261 |
| Sapphire | Hoenn 202 / 386 | 354 moves, 50 TMs, 8 HMs | 3 | 261 |
| Emerald | Hoenn 202 / 386 | 354 moves, 50 TMs, 8 HMs | 4 | 273 |

The Hoenn totals include the recovered Mirage Island slots and two underwater tables per edition matched with the independent dive-area data. The guide also imports gifts, fossils, static encounters, roamers, and selected access conditions from the edition-specific CSVs. Where those sources omit a verified acquisition route, the UI shows **No verified locations**. The pack records selected exclusives separately. Matching a wild fingerprint does not independently verify the name, access or occurrence rate of its area. Rotating Altering Cave tables, Battle Frontier facility encounters, full external event distribution history, and item locations remain outside this import. [TM, HM and tutor locations](MOVE-SOURCES.md) have their own import.

Deoxys has the Attack, Defense, Normal, Normal and Speed formes in the order shown above. FireRed, LeafGreen and Emerald include level 30 Deoxys at Birth Island and label the AuroraTicket event requirement. Ruby and Sapphire show the trade requirement. In English Emerald, Mew is marked as an event trade because the Old Sea Map distribution was limited to Japanese Emerald. [Birth Island encounter script](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/data/maps/BirthIsland_Exterior/scripts.inc) [AuroraTicket](https://bulbapedia.bulbagarden.net/wiki/AuroraTicket) [Old Sea Map](https://bulbapedia.bulbagarden.net/wiki/Old_Sea_Chart)
