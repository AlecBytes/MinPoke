<h1 align="center">MinPoke</h1>

<p align="center">
  <img src="imgs/MinPoke_boxArt.webp" alt="MinPoke box art" width="300">
</p>

An offline Pokémon companion for retro gaming handhelds and Game Boy Advance emulators. Look up Pokémon, explore moves and evolutions, check type matchups, and find encounters across Generations I–III.

All eleven original English game editions are included in a single standalone GBA ROM.

**[Download MinPoke Beta](https://github.com/AlecBytes/MinPoke/releases/tag/v0.3.0-beta.1)** · [All releases](https://github.com/AlecBytes/MinPoke/releases) · [Report an issue](https://github.com/AlecBytes/MinPoke/issues) · [Developer documentation](DEVELOPMENT.md)

> MinPoke is currently in public beta. All eleven games are supported; feedback and bug reports are welcome.

## Screenshots

| Home | Game selection |
| --- | --- |
| ![MinPoke home menu](docs/screenshots/01-home.png) | ![Selector with all eleven game editions](docs/screenshots/kanto/19-gen-iii-selector.png) |
| **Pokédex** | **Type matchups** |
| ![Pokémon stats](docs/screenshots/03-pokedex-stats.png) | ![Generation III type chart](docs/screenshots/07-type-chart.png) |
| **Moves** | **Locations** |
| ![Shadow Ball move details](docs/screenshots/08-move-details.png) | ![Route 1 encounters](docs/screenshots/11-location-encounters.png) |

[View more screenshots](docs/SCREENSHOTS.md)

## Features

- Searchable regional and National Pokédexes with sorting and type filters.
- Pokémon stats, evolution requirements, learnsets, and defensive type matchups.
- Generation-specific type charts and offensive and defensive matchups.
- Move details, TM/HM lists, and compatible Pokémon.
- Where to obtain each TM, HM, and move tutor, with prices and requirements.
- Locations, known wild encounters, and version availability notes.
- Controller-friendly navigation and offline operation.

## Supported games

| Generation | Games |
| --- | --- |
| I | Red, Blue, Yellow |
| II | Gold, Silver, Crystal |
| III | Ruby, Sapphire, Emerald, FireRed, LeafGreen |

MinPoke uses the rules and data for the selected game, not the latest Pokémon generation. Generation I uses a single Special stat; the Johto games include both New and Old Pokédex orders.

See [Generation I](docs/GEN1.md), [Generation II](docs/GEN2.md), and [Generation III](docs/FIRERED-DATA.md) for detailed coverage and known limitations, and [move sources](docs/MOVE-SOURCES.md) for TM, HM, and tutor locations. Pokédex membership does not necessarily mean a Pokémon can be caught in that edition.

## Getting started

1. Open the [beta release](https://github.com/AlecBytes/MinPoke/releases/tag/v0.3.0-beta.1) and download the ROM ZIP from Assets.
2. Extract `MinPoke.gba`.
3. Copy it into your handheld's existing GBA ROM library, or open it in a GBA emulator such as mGBA.
4. Launch MinPoke. It starts in FireRed; choose **Switch Game** on Home to change editions.

No Pokémon game ROM, internet connection, or separate MinPoke installation is required. Use your emulator's normal controls to launch and exit.

When updating, exit MinPoke, replace the old ROM and launch fresh rather than loading an earlier save state.

### Optional launcher artwork

The beta includes launcher covers for MinUI and TortOS. Copy the PNG inside `MinUI/.res` to your GBA library's `.res` folder on MinUI, or the PNG inside `TortOS/.media` to its `.media` folder on TortOS.

## Compatibility

MinPoke runs as a GBA ROM, rather than a firmware-specific app.

| Platform | Status |
| --- | --- |
| Desktop mGBA | Tested across all eleven editions |
| Miyoo Mini Plus (MinUI) | Target device; individual hardware checks pending |
| Miyoo Mini Flip MY285 (MinUI) | Target device; individual hardware checks pending |
| GKD Pixel 2 (TortOS) | Target device; individual hardware checks pending |
| Other GBA emulators and handhelds | May work; not yet verified |

See the [handheld installation and testing guide](docs/TESTING.md) for library paths, core selection and troubleshooting.

If you encounter a problem, [open an issue](https://github.com/AlecBytes/MinPoke/issues) with your device, firmware, emulator/core, MinPoke version, and steps to reproduce it.

## Development

Want to build MinPoke from source or contribute? See [DEVELOPMENT.md](DEVELOPMENT.md) for setup, build instructions, architecture, testing, and release procedures.

## License and disclaimer

MinPoke is licensed under [GPLv3](LICENSE). It is an independent fan project and is not affiliated with Nintendo, Game Freak, or The Pokémon Company. Pokémon names identify the original games and their reference entries. See [references and notices](docs/REFERENCES.md) for source attribution.
