# MinPoke — coding agent instructions

## Mission and scope
MinPoke is a native, offline, controller-first Pokémon reference application for MinUI. Start with Pokémon FireRed and the Miyoo Mini Plus and Miyoo Mini Flip (MY285, not the MY355 Miyoo Flip). Do not require a firmware switch.

Read the assigned GitHub issue first. Read [product direction](docs/PRODUCT.md), [architecture](docs/ARCHITECTURE.md), [MinUI development](docs/MINUI-DEVELOPMENT.md), [references](docs/REFERENCES.md) and [testing](docs/TESTING.md) as relevant. The issue defines the current deliverable; the roadmap is not authorization to implement later features.

## Engineering
- Rust and Cargo are the primary stack. Prefer native SDL2 with device-compatible bindings; verify the actual backend and ABI before committing to an integration. Explain significant departures before introducing them.
- Keep menu/navigation logic testable without hardware. Keep platform, rendering and input boundaries simple; avoid unnecessary layers and dependencies.
- Design for a small screen, physical buttons, readable text and fast offline startup. Never require touch, a network connection, or a browser.
- Prefer reproducible pinned builds. Commit Cargo.lock for the application. Document build/package commands and required toolchain versions. Never commit build outputs, credentials, proprietary SDK binaries or unlicensed assets.
- Use safe Rust where practical; isolate and document unsafe FFI. Handle expected failures without silently crashing.
- A third-party PAK must not modify firmware, MinUI's .system tree, other PAKs, ROMs, saves or global settings. Keep writes limited to app-owned files and diagnostic logs on the SD card.

## Workflow
- Work on a feature branch for the assigned issue; avoid unrelated refactors. Do not merge your own PR or close issues without owner approval.
- Run applicable checks (cargo fmt --check, cargo clippy, cargo test, desktop smoke test, target build and package inspection). Document commands, results, omissions and why.
- Open a PR referencing the issue with a summary, evidence, artifact location, install/test steps, limitations and remaining hardware checks.
- For issues requiring owner hardware validation, use "Refs #N", not automatic closing keywords, until the owner confirms the checks.
- Distinguish desktop success, cross-build success and actual device success. Never mark hardware tests as passed without real evidence.
- Update README and relevant docs with verified findings and decisions. Do not describe proposed commands as working until tested.
- Preserve the repository LICENSE. Review dependency/source/asset terms separately; public visibility is not permission to copy.

## First milestone
Issue #1 is a compatibility proof: one screen, placeholder menu, input and clean exit. No database, Pokémon assets, real guide pages, networking, complex UI toolkit, or feature expansion. Deliver an installable PAK for Alec to test on both devices.
