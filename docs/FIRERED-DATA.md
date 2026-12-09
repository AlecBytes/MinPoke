# English FireRed data

The shipped pack covers the original English Pokémon FireRed in Generation III. Its Kanto Dex contains 151 entries and its National Dex contains 386. National membership describes the game's reference catalog. Encounters and catchability are outside these data. Each species has a single listing. Forms and form-specific behavior are outside this slice.

## Inputs and transformation

The importer uses PokéAPI CSVs at commit `5787c890a4d0650e4c624bf1d17e5e7286b4500c`. File names and SHA-256 hashes, including the upstream notice, are in [firered-inputs.json](../scripts/firered-inputs.json). The importer takes original Kanto slots 1–151 and National slots 1–386 and joins English species names and stable PokéAPI species identifiers. The default Pokémon row supplies the key for the type tables. Each historical type record gives a complete slot set through the indicated generation. For Generation III, the importer selects the earliest historical cutoff at or after III, or current types when there is no such cutoff. This preserves Electric/Steel Magnemite while restoring Normal Clefairy and Psychic Gardevoir. Species use shared FireRed/LeafGreen dex lists and era types. No version-specific encounter data enters the join. [Pinned CSVs](https://github.com/PokeAPI/pokeapi/tree/5787c890a4d0650e4c624bf1d17e5e7286b4500c/data/v2/csv) · [Pokémon type history documentation](https://pokeapi.co/docs/v2#pokemon-section)

Independently compared all 386 National slots and ordered Generation III type lists with the FireRed reference at `ce6406d8c2eaf46d543c8a2606de0c3cb1951982`. The comparison normalized punctuation in identifiers and collapsed repeated slots for monotypes. All 386 matched. The first 151 matched the Kanto slice through Mew. [FireRed dex constants](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/include/constants/pokedex.h) · [FireRed species types](https://github.com/pret/pokefirered/blob/ce6406d8c2eaf46d543c8a2606de0c3cb1951982/src/data/pokemon/species_info.h)

## Distribution

MinPoke code uses the repository GPLv3 license. The distributed data is a transformation of PokéAPI's factual tables and short names for identification. It includes the upstream BSD-style redistribution notice and trademark attribution. The original bitmap glyphs are MinPoke code. Game descriptions, artwork, sprites, ROM binaries and FireRed decompilation code are excluded. The decompilation is a verification reference. [Pinned PokéAPI license](https://github.com/PokeAPI/pokeapi/blob/5787c890a4d0650e4c624bf1d17e5e7286b4500c/LICENSE.md)

## Regenerate explicitly

Use Python 3.11 or later. This downloads the pinned files and verifies them before writing compact UTF-8 JSON.

```powershell
python scripts/import_firered.py --source .work/pokeapi --fetch
python scripts/import_firered.py --source .work/pokeapi --output .work/firered-again
```

For an offline import, omit `--fetch` and supply a directory containing the files listed in the checksum lock, including `LICENSE.md`. Normal Rust checks and packaging use the checked-in pack. The handheld reads its local pack from the PAK's `data` folder.

Preview the synthetic pack using `python scripts/build.py desktop --data-root tests/fixtures --pack clockwork`. It has independent type IDs, two dex scopes, and variants that share a display name.
