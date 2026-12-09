# Architecture

## Issue #1 implementation

MinPoke is a native Rust/Cargo application packaged as a MinUI tool. One ARM hard-float build targets the Miyoo Mini Plus and Mini Flip (MY285). [Hardware results](TESTING.md#issue-1-hardware-results)

- `src/menu.rs` handles the selection, placeholder feedback and exit without SDL.
- `src/frame.rs` draws an RGB565 frame from a 640×480 logical layout using original bitmap glyphs. The same code scales to the 752×560 mode and draws the Windows preview.
- `src/sdl.rs` isolates the SDL 1.2 ABI, surface lifecycle and event mapping. The app waits for SDL events and draws when the menu or window changes. Windows uses stock SDL 1.2.15. The Miyoo uses MinUI’s installed SDL fork. [Runtime and ABI evidence](MINUI-DEVELOPMENT.md)
- `pak/launch.sh` inherits the MinUI launch environment, records diagnostics on the SD card and returns the process status. `scripts/build.py` pins and verifies external inputs, builds the executable and packages the test PAK.

## Issue #4 game data

- `pack.rs` validates one explicitly selected pack from the app data root, with a 2 MiB limit per file. Types, species IDs and dex memberships are local to each pack. `browse.rs` owns scope, sort order, selection and scroll independently of SDL. The app loads the selected pack on first opening the Pokédex.
- Schema version 1 uses `manifest.json` for identity, release, dataset revision, language, provenance and sections. `pokemon.json` contains type definitions, species and named dex lists with numbered memberships. Manifest order is independent of game version; the first dex in the dataset is the default. The browser supports up to eight dex lists. The bitmap font covers English FireRed names and symbols.
- Future games and hacks can ship standalone complete packs. The synthetic Clockwork fixture exercises the same loader and list. Compact JSON fits this release. Revisit storage if larger packs or indexed queries warrant it. [Import and provenance](FIRERED-DATA.md)

## Issue #6 Pokémon details

Schema 2 adds the optional `details` section. `pokemon.json` keeps its species, type and dex format. The first Pokédex open reads the pack and applies the 2 MiB limit to each file. The loader still accepts schema 1 packs with their original fields. A schema 2 manifest listing `details` must supply `details.json`.

| Optional field in `details.json` | Contract |
| --- | --- |
| `species` | Object keyed by existing species IDs. Each record may contain `form`, six positive `stats` in HP, Attack, Defense, Sp. Attack, Sp. Defense, Speed order, and `level_up`. Each learnset row has an integer `level` (1–100) and a `move_id`. Preserve source order within a level and use level 1 for Start. |
| `moves` | Shared object keyed by stable pack-local move IDs. Records require `name`. Optional `type_id` references the pack type catalog. Optional numeric `power`, `accuracy` (percent, 1–100) and `pp` must be positive when present. |
| `evolutions` | Pack-wide list of directed links. Each link has existing distinct species IDs in `from` and `to`, plus `condition` and `availability` objects with a `kind` field. |

An absent or null learnset means the pack has no verified level-up data. An empty list means the species learns no level-up moves. Use `level_up_unavailable` with a short reason for a verified restriction and omit `level_up` in that case. An absent evolution list means evolution data is unavailable. A supplied list describes the known links for the pack. Use explicit `unknown` availability or condition when the link is known and the remaining facts are unresolved.

Evolution conditions support `level` with `level` and optional `extra`, `item` with `item`, `trade` with optional `held_item`, `friendship` with `minimum` and optional `extra`, `beauty` with `minimum`, `other` with `label`, and `unknown`. Availability is `available`, `restricted` or `unavailable` with a short `reason` for the last two, or `unknown`. See the synthetic [Clockwork details](../tests/fixtures/clockwork/details.json) for examples.

`detail.rs` holds tab, scroll and family selection independently of the dex browser. It finds the connected evolution family across the pack and retains the list as the Back destination. Family navigation includes links marked unavailable so their data can still be browsed. The Evolution tab keeps all branches and A opens the selected destination. When viewing that destination, A opens the source of the same link. Switching family members preserves the tab and starts the new member's learnset at the top.
