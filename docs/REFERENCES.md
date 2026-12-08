# Reference projects

Use references for investigation, not automatic dependency selection or permission to copy code. Prefer the exact firmware release, pin dependency revisions when adopted, and record licensing and provenance.

## Priority: first milestone

| Reference | What to inspect |
| --- | --- |
| [shauninman/MinUI](https://github.com/shauninman/MinUI) | Upstream launcher, platform sources, build system, bundled tools and release notes. Archived; align with the installed release. |
| [MinUI PAKS.md](https://github.com/shauninman/MinUI/blob/main/PAKS.md) | Tool directory conventions, launch contract and restrictions. |
| [MinUI makefile.toolchain](https://github.com/shauninman/MinUI/blob/main/makefile.toolchain) | Docker toolchain selection; follow the platform-specific toolchain repository from the makefile. |
| [MinUI releases](https://github.com/shauninman/MinUI/releases) | MY285 Mini Flip support and optional display mode notes. |
| [bluexe203/mmiyoo_windows](https://github.com/bluexe203/mmiyoo_windows) | Rust cross-build and SDL sample. Legacy MiniUI/Parasyte setup, not a modern MinUI install recipe. |
| [XK9274/sdl2_miyoo](https://github.com/XK9274/sdl2_miyoo) | Device-specific SDL2 candidate; check source, branches, ABI and license. |
| [steward-fu/sdl2](https://github.com/steward-fu/sdl2) | Alternative device SDL2 port and toolchain notes. |
| [josegonzalez/minui-m3u-manager-pak](https://github.com/josegonzalez/minui-m3u-manager-pak) | Community PAK packaging, launch and log conventions. Its MY355 support does not establish MY285 compatibility. |
| [Rust-SDL2/rust-sdl2](https://github.com/Rust-SDL2/rust-sdl2) | Rust bindings, feature flags and native linking. |
| [Rust platform support](https://doc.rust-lang.org/rustc/platform-support.html) | Target support and minimum runtime requirements. |
| [Cargo configuration](https://doc.rust-lang.org/cargo/reference/config.html) | Target-specific linker, flags and build configuration. |

## Later milestones (research candidates only)
- [Yorisoft/pokedex_miyoo](https://github.com/Yorisoft/pokedex_miyoo) — Retrodex, a C++/SDL2 Pokémon guide targeting OnionOS. UX and data-model inspiration; do not reuse code without verifying permission.
- [veekun/pokedex](https://github.com/veekun/pokedex) and [PokeAPI/pokeapi](https://github.com/PokeAPI/pokeapi) — structured Pokémon data candidates; validate FireRed version-specific coverage and data/asset licensing before import.
- [pret/pokefirered](https://github.com/pret/pokefirered) — reference candidate for verifying original game mechanics and learnsets; not authorization to redistribute game assets or code.

## Research notes
Upstream MinUI PAK docs, release notes, makefile.toolchain and the legacy Rust example were reviewed for this foundation (2026-12-08). The linked SDL2 candidates and later data projects still require detailed inspection. No external code has been imported. None of these references proves MinPoke works on the target devices.
