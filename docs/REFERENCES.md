# Reference projects

Use references for investigation, not automatic dependency selection or permission to copy code. Prefer the exact firmware release, pin dependency revisions when adopted, and record licensing and provenance.

## Priority: first milestone

| Reference | What to inspect |
| --- | --- |
| [shauninman/MinUI](https://github.com/shauninman/MinUI) | Upstream launcher, platform sources, build system, bundled tools and release notes. Archived; align with the installed release. |
| [MinUI PAKS.md](https://github.com/shauninman/MinUI/blob/main/PAKS.md) | Tool directory conventions, launch contract and restrictions. |
| [MinUI makefile.toolchain](https://github.com/shauninman/MinUI/blob/main/makefile.toolchain) | Docker toolchain selection; follow the platform-specific toolchain repository from the makefile. |
| [Miyoo Mini toolchain](https://github.com/shauninman/union-miyoomini-toolchain/tree/cfcae3083679de59d6600d4ba05676c654b6d24e) | Upstream Buildroot recipe and ARM hard-float sysroot archive. |
| [MinUI’s SDL 1.2 fork](https://github.com/shauninman/SDL-1.2/tree/0e0919585f2f809471ba45bdc16624ef4e887bc0) | Miyoo video, framebuffer and keyboard event paths. |
| [MinUI releases](https://github.com/shauninman/MinUI/releases) | MY285 Mini Flip support and optional display mode notes. |
| [bluexe203/mmiyoo_windows](https://github.com/bluexe203/mmiyoo_windows) | Rust cross-build and SDL sample. Legacy MiniUI/Parasyte setup, not a modern MinUI install recipe. |
| [XK9274/sdl2_miyoo](https://github.com/XK9274/sdl2_miyoo) | Device-specific SDL2 candidate; check source, branches, ABI and license. |
| [steward-fu/sdl2](https://github.com/steward-fu/sdl2) | Alternative device SDL2 port and toolchain notes. |
| [josegonzalez/minui-m3u-manager-pak](https://github.com/josegonzalez/minui-m3u-manager-pak) | Community PAK packaging, launch and log conventions. Its MY355 support does not establish MY285 compatibility. |
| [Rust-SDL2/rust-sdl2](https://github.com/Rust-SDL2/rust-sdl2) | Rust bindings, feature flags and native linking. |
| [Rust platform support](https://doc.rust-lang.org/rustc/platform-support.html) | Target support and minimum runtime requirements. |
| [Cargo configuration](https://doc.rust-lang.org/cargo/reference/config.html) | Target-specific linker, flags and build configuration. |

## FireRed data

The pinned PokéAPI CSV snapshot supplies species, display names, dex membership, default forms and historical types. The FireRed reference supplies an independent check of the generated data. [Sources and verification](FIRERED-DATA.md)

## Later milestones (research candidates only)
- [Yorisoft/pokedex_miyoo](https://github.com/Yorisoft/pokedex_miyoo) — Retrodex, a C++/SDL2 Pokémon guide targeting OnionOS. UX and data-model inspiration; do not reuse code without verifying permission.
- [veekun/pokedex](https://github.com/veekun/pokedex) and [PokeAPI/pokeapi](https://github.com/PokeAPI/pokeapi) — structured Pokémon data candidates; validate FireRed version-specific coverage and data/asset licensing before import.
- [pret/pokefirered](https://github.com/pret/pokefirered) — reference candidate for verifying original game mechanics and learnsets; not authorization to redistribute game assets or code.

## Research notes
The legacy Rust demonstration targets ARM hard-float and uses the `mmiyoo` SDL2 video driver and the Parasyte rootfs. The SDL2 ports are separate Miyoo Mini/Plus projects. The cached XK9274 project documentation identifies a Steward-fu fork with its own runtime and build settings. The live XK9274 repository returned unavailable during the investigation. [Rust sample launcher](https://github.com/bluexe203/mmiyoo_windows/blob/7006e2395df41ef3d9c1b838f86d8cfe70dada73/sdl_test/launch.sh) · [Steward-fu port](https://github.com/steward-fu/sdl2) · [XK9274 on the SDL2 driver](https://github.com/OnionUI/Onion/discussions/1269)

MinPoke uses the SDL 1.2 library that MinUI itself ships for `miyoomini`. The MinUI launch scripts and Extras archive established the package path and inherited logging and library environment. The community M3U Manager corroborated the log naming convention. [Integration and inspection details](MINUI-DEVELOPMENT.md) · [Community PAK launcher](https://github.com/josegonzalez/minui-m3u-manager-pak/blob/e8e3aa9ce1abdd4340375693c88e74bfc3d31c21/launch.sh)
