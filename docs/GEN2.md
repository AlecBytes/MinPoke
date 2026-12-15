# Gold, Silver and Crystal

Choose Switch Game on Home. The Johto (New) order begins with Chikorita. Press Left in the dex for National (Old) order beginning with Bulbasaur. Search numbers in the selected order. On a species, use Right for learnsets and Start to cycle filters. Use Left from stats for locations. Select an encounter for level, method, slot weight and links.

| English cartridge | Species in each order | Moves | Evolution links | Level rows | TM / HM links | Egg / tutor links | Areas | Encounter rows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Gold | 251 | 251 | 122 | 2,206 | 5,950 / 422 | 471 / 0 | 124 | 2,587 |
| Silver | 251 | 251 | 122 | 2,206 | 5,950 / 422 | 471 / 0 | 124 | 2,597 |
| Crystal | 251 | 251 | 122 | 2,214 | 5,950 / 422 | 480 / 220 | 127 | 2,511 |

## Verification

[PokéAPI](https://github.com/PokeAPI/pokeapi/tree/5787c890a4d0650e4c624bf1d17e5e7286b4500c/data/v2/csv) provides English names, identities, original orders, historical values, machine mapping, learnsets and chart comparisons. Retain POKEAPI-LICENSE.md with each edition. [Gold/Silver](https://github.com/pret/pokegold/tree/5141f8d2348550609e7a9d181fb4c82007254805) and [Crystal](https://github.com/pret/pokecrystal/tree/96e5274b540c3b7f82be6622c18b6c419ea81f72) are independent verification references. The [lock](../scripts/gen2-reference.json) covers the files read. Only transformed facts and short labels enter the packs. No game code, dialogue, imagery or commercial binaries are included.

All three editions use six values. Magnemite is Electric/Steel with 95 Special Attack and 55 Special Defense. All 289 type pairs include historical Steel resistances. Damage classes follow type. Curse is a status move with ??? outside the 17-type chart. Hidden Power varies. PP, applicable accuracy and numeric power are checked against historical move values. The 50 TMs and seven HMs include HM06 Whirlpool. Crystal adds the Goldenrod tutor after the Elite Four on Wednesday and Saturday with a Coin Case and 4,000 coins.

The importer compares complete learn tuples after sorting Muk and collapsing Seaking's duplicate starting Tail Whip. Gold and Silver exclude seven records that could not be inherited in these editions (Staryu's three egg moves, Charm for Bulbasaur, Oddish and Snorlax, and Lovely Kiss for Smoochum). [Breeding notes](https://github.com/pret/pokecrystal/blob/96e5274b540c3b7f82be6622c18b6c419ea81f72/data/pokemon/egg_moves.asm) Egg compatibility does not list parent chains. Special gifts such as the Odd Egg are described at their locations. The learn filters cover ordinary level, TM/HM, egg and tutor compatibility. They exclude event moves and moves carried through the Time Capsule.

TM, HM and tutor locations, prices and conditions are listed in [move sources](MOVE-SOURCES.md).

## Location limits

Land slots are split by morning, day and night. Surf, rod and swarm tables remain separate. Morning and day share fishing slots. Rates are nominal percentages conditional on a method encounter, independent of the chance to trigger an encounter. Duplicate species at distinct levels retain distinct rows. Headbutt common and rare tables are distinct. Gold and Silver ignore the unused city set, as [the engine check](https://github.com/pret/pokegold/blob/5141f8d2348550609e7a9d181fb4c82007254805/engine/events/treemons.asm) requires. Fishing groups are matched to surf maps. Tree coordinates, collision-level reachability, story flags, detailed puzzle requirements, every phone trigger and individual roamer odds remain unverified. The guide flags incomplete access rules. Unspecified rates and trade levels are unknown.

Gold has Spinarak and Silver has Ledyba. Crystal has both, the Odd Egg and stationary Suicune at Tin Tower. Gen I fossils require trades. Aerodactyl is available by NPC trade. Celebi requires an external event source. The [GS Ball distribution](https://bulbapedia.bulbagarden.net/wiki/GS_Ball) was never activated on the original English Crystal cartridge. Virtual Console and Japanese events are excluded.

## Reproduce

Use the two existing CSV directories from [Generation III setup](FIRERED-DATA.md) and the two reference checkouts at the linked revisions, with LF checkouts (git -c core.autocrlf=false clone). No reference checkout is needed for the ROM build.

```sh
python scripts/import_gen2.py --source .work/pokeapi --extra .work/pokeapi-gba --pokegold .work/pokegold --pokecrystal .work/pokecrystal
python scripts/test_guide.py
```

The first command checks input hashes, recalculates all three packs, validates ranges and references, and compares every file byte for byte. To regenerate separately append `--output .work/johto`. The second command exercises the eight-edition ROM data, navigation and isolation with legacy fixtures. See [device installation and desktop smoke test](TESTING.md).
