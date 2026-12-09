# Architecture

## Issue #1 implementation

MinPoke is a native Rust/Cargo application packaged as a MinUI tool. One ARM hard-float build targets the Miyoo Mini Plus and Mini Flip (MY285). [Hardware results](TESTING.md#issue-1-hardware-results)

- `src/menu.rs` handles the selection, placeholder feedback and exit without SDL.
- `src/frame.rs` draws an RGB565 frame from a 640×480 logical layout using original bitmap glyphs. The same code scales to the 752×560 mode and draws the Windows preview.
- `src/sdl.rs` isolates the SDL 1.2 ABI, surface lifecycle and event mapping. The app waits for SDL events and draws when the menu or window changes. Windows uses stock SDL 1.2.15. The Miyoo uses MinUI’s installed SDL fork. [Runtime and ABI evidence](MINUI-DEVELOPMENT.md)
- `pak/launch.sh` inherits the MinUI launch environment, records diagnostics on the SD card and returns the process status. `scripts/build.py` pins and verifies external inputs, builds the executable and packages the test PAK.

## Later work

Once the hardware milestone passes, evaluate offline SQLite/rusqlite and a build-time data importer. Keep data keyed by game version and distinguish species, regional numbers, version-specific moves and evolution rules. Future graphics and data licensing must be reviewed separately.
