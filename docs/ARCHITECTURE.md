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
