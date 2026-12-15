# Where to obtain moves

Open any move, then press **Left** for **Where to Obtain**. Right reaches the same tab after the learners. It works from Moves, the TM-only and HM-only views, and Pokémon learnsets. Up and Down choose a source. A opens the linked area page when there is one, and B returns to the same source.

Each source shows the place, method, TM or HM number, price, conditions and whether it can be repeated.

## Coverage

| Edition | TMs / HMs | Tutor moves | Sources | Linked to an area |
| --- | ---: | ---: | ---: | ---: |
| Red, Blue, Yellow (each) | 50 / 5 | 0 | 64 | 51 |
| Gold, Silver (each) | 50 / 7 | 0 | 69 | 63 |
| Crystal | 50 / 7 | 3 | 72 | 67 |
| Ruby, Sapphire (each) | 50 / 8 | 0 | 65 | 52 |
| Emerald | 50 / 8 | 30 | 102 | 83 |
| FireRed, LeafGreen (each) | 50 / 8 | 18 | 80 | 65 |

Every TM, HM and tutor move has at least one source, except HM08 Dive in FireRed and LeafGreen. Those games contain the machine but never give it out.

The tab keeps three empty states apart:

- **No TM, HM or move tutor teaches this in this edition.** The page lists level-up or breeding when the pack has learners, and A opens them.
- **HM08 cannot be obtained in this edition.** The machine exists in the compatibility data, but no source does.
- **Source data missing.** The pack has no acquisition table. This applies to custom packs, not the eleven included games.

## How it is checked

`scripts/import_sources.py` scans the pinned pret disassemblies for gifts, ground and hidden items, shops, Game Corner prizes, Pickup, other prize tables and tutors. Each grant must match one row in `scripts/source_labels.py`, and each row must match one grant. A machine line in a map script that the scanner does not recognize is an error. Prices are read from the references.

`scripts/move-sources-reference.json` pins the revisions and a SHA-256 for the files read from each reference.

| Games | Reference |
| --- | --- |
| Red, Blue | [pokered 1982c0c](https://github.com/pret/pokered/tree/1982c0c7c5fee5ce28c6e3406cca1f4dc6b2b9c7) |
| Yellow | [pokeyellow b452f2a](https://github.com/pret/pokeyellow/tree/b452f2ab07185075140061c5084ab866d5e4a794) |
| Gold, Silver | [pokegold 5141f8d](https://github.com/pret/pokegold/tree/5141f8d2348550609e7a9d181fb4c82007254805) |
| Crystal | [pokecrystal 96e5274](https://github.com/pret/pokecrystal/tree/96e5274b540c3b7f82be6622c18b6c419ea81f72) |
| Ruby, Sapphire | [pokeruby 5784633](https://github.com/pret/pokeruby/tree/5784633ce4ef7ade1a7f2d2d0c288e3d5e6cdd7f) |
| Emerald | [pokeemerald 6794a61](https://github.com/pret/pokeemerald/tree/6794a61d4d2d1efdc5a8002bd0fd05ac2a06f516) |
| FireRed, LeafGreen | [pokefirered ce6406d](https://github.com/pret/pokefirered/tree/ce6406d8c2eaf46d543c8a2606de0c3cb1951982) |

Check the tracked tables from the repository root:

```sh
python scripts/import_sources.py --pokered .work/pokered --pokeyellow .work/pokeyellow --pokegold .work/pokegold --pokecrystal .work/pokecrystal --pokeruby .work/pokeruby --pokeemerald .work/pokeemerald --pokefirered .work/firered-upstream
```

Add `--write` to replace `data/<game>/sources.json`. The ROM build does not need the references. The compiler rejects unknown moves or areas, missing prices, text that does not fit, and any machine or tutor move without a source.

Place names and conditions are short original labels. The repository includes no game scripts, dialogue, guide text or artwork.

## Limits

- The scan proves the place, machine, method and price. Conditions were written by reading the scripts. Map access notes, such as Surf and Waterfall for Meteor Falls, were added by hand and are not checked automatically. They are not complete route requirements.
- An area link opens the existing encounter page for that map or the town around it. Places without a matching page, such as Saffron City, Mauville City and Rocket Hideout, have no link.
- Ground items show the map, not the exact tile.
- Trades between cartridges, the GameCube games and event distributions are not listed. The one exception is the Time Capsule, below.
- Custom Quiz Lady prizes from other players are not listed.

## Notable cases

- **TM09 Psych Up in Gold, Silver and Crystal** has no source inside those games. Abra caught in Red, Blue or Yellow arrive holding it through the Time Capsule, because the Gen I catch rate is read as a held item. TM33 and TM43 can be obtained the same way.
- **TM24 DragonBreath in Gold, Silver and Crystal** comes from Clair in Dragon's Den. Blackthorn Gym is the fallback when the Pack was full.
- **HM07 Waterfall** is a ground item in Ruby and Sapphire and a gift from Wallace in Emerald.
- **TM15 Hyper Beam in Emerald** is also a Quiz Lady prize. The save decides which lady appears in Lilycove, and a new quiz needs record mixing.
- **Trainer Hill in Emerald** uses the prizes that the original English game can select. Its tables also contain prizes that it never reaches.
- **Excluded duplicates.** The Bug Catching Contest copy of TM28 shares one item with National Park. The second Trick House script hands over the same TM12. Steven's HM08 ball appears only if Dive was skipped, which the story does not allow. Ruby also contains an HM08 script that no map uses.
