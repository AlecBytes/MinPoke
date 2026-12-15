# English Red, Blue and Yellow

Choose Switch Game at Home. Red, Blue and Yellow each have one Kanto order from 001 Bulbasaur through 151 Mew. Press Start to find a name or number. From a species, press Right for learnsets and Start to cycle All, Level-up and TM/HM. Left from the overview opens locations. The active edition appears at the top.

## Combined guide coverage

| Edition | Catalog | Moves | Types | TMs / HMs | Areas | Encounter rows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Red | 151 | 165 | 15 | 50 / 5 | 78 | 787 |
| Blue | 151 | 165 | 15 | 50 / 5 | 78 | 787 |
| Yellow | 151 | 165 | 15 | 50 / 5 | 75 | 820 |
| Gold | 251 | 251 | 17 | 50 / 7 | 124 | 2,587 |
| Silver | 251 | 251 | 17 | 50 / 7 | 124 | 2,597 |
| Crystal | 251 | 251 | 17 | 50 / 7 | 127 | 2,511 |
| FireRed | 386 | 354 | 17 | 50 / 8 | 138 | 1,017 |
| LeafGreen | 386 | 354 | 17 | 50 / 8 | 138 | 1,019 |
| Ruby | 386 | 354 | 17 | 50 / 8 | 102 | 714 |
| Sapphire | 386 | 354 | 17 | 50 / 8 | 103 | 715 |
| Emerald | 386 | 354 | 17 | 50 / 8 | 115 | 765 |

Counts describe catalog and compatibility records. Availability varies by edition. A row is a distinct species and level within an area and method, or a special acquisition. [Johto checks](GEN2.md) and [Generation III checks](FIRERED-DATA.md) describe their respective limits.

## Kanto audit

The original English cartridges have 72 evolution links each. Red and Blue have 1,090 level records and 3,037 machine links each. Yellow has 1,108 and 3,043. The importer compares the complete sets against [PokéAPI](https://github.com/PokeAPI/pokeapi/tree/5787c890a4d0650e4c624bf1d17e5e7286b4500c/data/v2/csv), including starting moves. It excludes the external Stadium Surf reward. Yellow lists Primeape's level 45 Screech after level 46 Thrash in storage. Display order follows level. Mew's unused machine bit and all glitch indices are excluded.

- Magnemite has Electric typing, HP 25, Attack 35, Defense 70, Special 95 and Speed 45. The total is 270. The importer uses historical stat 9 and checks the five values against both references.
- The 225 type pairs reflect the engine. Ghost attacks have zero chart effectiveness against Psychic. Bug and Poison are super effective against one another. Ice is neutral against Fire. The type-only view multiplies defensive factors. It does not simulate fixed damage, secondary effects, battle bugs, critical hits or hit checks.
- Damage categories follow type. Bite, Karate Chop, Gust and Sand Attack have Normal typing. Swift bypasses the accuracy roll. Nominal accuracy is a table value and a displayed 100% does not guarantee a hit. Struggle is a fallback with 10 stored PP in both references despite the CSV value of 1. Fixed damage, variable power and one-hit knockouts have distinct labels.
- Yellow Pikachu learns Thunderbolt at 26. Red and Blue Pikachu learn Swift there. The starter refuses a Thunder Stone in Yellow. A traded Pikachu can evolve. Yellow Charizard gains Fly compatibility. Yellow offers Bulbasaur in Cerulean at Pikachu happiness 147+, Charmander on Route 24 and Squirtle in Vermilion after the Thunder Badge.
- Red has Ekans, Blue has Sandshrew and Yellow has seven NPC trades including [Cubone for Machoke](https://bulbapedia.bulbagarden.net/wiki/List_of_in-game_trades), which evolves on arrival. Mew is event or trade only. Gift, prize, trade and fossil listings do not imply simultaneous access in one playthrough.

TM and HM locations, prices and conditions are listed in [move sources](MOVE-SOURCES.md).

## Encounter limits

All 55 land tables per game and 3 / 3 / 8 Surf tables match the pinned CSVs by area, species, level and weight. Rock Tunnel CSV floors B1F/B2F map to cartridge 1F/B1F. The two Red/Blue sea routes share a table. Land and Surf use 51, 51, 39, 25, 25, 25, 13, 13, 11 and 3 outcomes per 256. The detail screen shows the exact combined fraction and a rounded percentage. Percentages describe encounters after the method succeeds. Rounding can change the displayed sum.

Fishing uses the intersection of verified fishing maps and CSV coverage, 30 areas each in Red and Blue and 29 in Yellow. This omits uncorroborated rod records including Route 4, Cerulean Gym and Cerulean Cave 2F where present. Old Rod yields level 5 Magikarp. Good Rod has two equally likely slots. Red/Blue Super Rod selects uniformly within a group on a successful bite. Yellow's nominal thresholds are 40, 70 and 90 percent. Precise tile access, complete story requirements, distribution history, trade levels and glitch encounters are outside this audit. A question mark denotes an unverified level.

## Reproduce

Keep the existing [CSV input directories](FIRERED-DATA.md). Use LF checkouts of [pokered](https://github.com/pret/pokered/tree/1982c0c7c5fee5ce28c6e3406cca1f4dc6b2b9c7) and [pokeyellow](https://github.com/pret/pokeyellow/tree/b452f2ab07185075140061c5084ab866d5e4a794) at the revisions in the [input lock](../scripts/gen1-reference.json). The verifier selects the English Red or Blue branch of the shared tables. Yellow uses its own reference. Each consumed reference file is SHA-256 checked. Only factual transformations and short labels are included. Keep each PokéAPI license. No upstream game code, artwork, game binaries or descriptions are bundled.

```sh
python scripts/import_gen1.py --source .work/pokeapi --extra .work/pokeapi-gba --pokered .work/pokered --pokeyellow .work/pokeyellow
python scripts/test_guide.py
```

The first command regenerates all three packs in a temporary directory and compares every output byte. Add `--output .work/kanto` to write an independent copy. The ROM build uses the checked-in data. [Combined smoke test and installation](TESTING.md)
