# Architecture direction

Status: proposed until the first device proof of concept is validated.

## Decisions
- Native Rust application built with Cargo, packaged as a MinUI tool PAK.
- SDL2 via Rust bindings is the preferred first attempt. The Miyoo-specific SDL build may differ from desktop SDL2. Use the verified device ABI rather than choosing a renderer solely for desktop convenience.
- Development on Windows with a desktop keyboard-driven test mode; use a pinned Linux/Docker or WSL cross-build if practical. No browser, Tauri, or emulator dependency.
- One shared source tree. Prefer one target binary for both handhelds if proven compatible; otherwise separate build artifacts without forking app behavior.

## Minimal boundaries
- App state: menu items, current selection, actions and exit request. Pure Rust, testable independently.
- Input: translate desktop keyboard and verified device events into logical Up, Down, Accept, Back.
- Rendering: SDL/device setup, frame drawing, text and selection. Begin with a 640×480 logical design; preserve readability on any active 560p mode.
- Platform/package: launch script, logging, process cleanup and runtime library selection.

These are conceptual boundaries, not a required module tree or framework. A few small modules are sufficient. Use a small redistributable font or another simple text solution; avoid SDL_ttf if it introduces unnecessary unproven dependencies. Pace rendering to avoid busy loops.

## Later work
Once the hardware milestone passes, evaluate offline SQLite/rusqlite and a build-time data importer. Keep data keyed by game version; do not conflate species, regional numbers, version-specific moves and evolution rules. Do not add these dependencies or design a complete data schema in issue #1. Future graphics and data licensing must be reviewed separately.

## Unresolved
Exact Rust target/ABI, glibc compatibility, SDL backend, controls, display modes, suspend/lid behavior, library bundle and package layout must be verified against the installed firmware. See [MinUI development](MINUI-DEVELOPMENT.md).
