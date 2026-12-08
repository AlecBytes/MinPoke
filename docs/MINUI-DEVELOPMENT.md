# MinUI development reference

## Targets and install contract

| Device | Expected MinUI platform | Status |
| --- | --- | --- |
| Miyoo Mini Plus | miyoomini | Hardware validation pending |
| Miyoo Mini Flip (MY285) | miyoomini | Confirm on installed firmware; hardware validation pending |

The MY285 is not the larger Miyoo Flip (MY355). Upstream MinUI lists them separately and first lists Mini Flip support in MinUI-20251023-0. The upstream project was archived on 2025-11-27. Record the exact installed firmware/MinUI version on each device, rather than assuming every version is compatible.

MinUI documents tool PAKs as directories ending in .pak with a launch.sh entry point, installed under the SD card's Tools/platform directory, not .system (which updates replace). Proposed package:

    Tools/
      miyoomini/
        MinPoke.pak/
          launch.sh
          minpoke
          lib/       # only if needed
          assets/    # only if needed

Confirm the platform path on both devices using the installed Extras bundle or existing tools. Keep install removable by deleting MinPoke.pak and any explicitly documented MinPoke-owned logs/settings. No firmware modification or additional OS installation.

## Cross-compilation investigation
1. Inspect MinUI's makefile.toolchain, platform sources and the associated toolchain repository. The upstream makefile uses a platform-specific Docker environment and a mounted workspace.
2. The legacy Rust sample uses armv7-unknown-linux-gnueabihf and an ARM hard-float linker; treat this as a hypothesis, not a verified target. Check CPU architecture, float ABI, dynamic interpreter, sysroot, libc version, SDL exports and transitive dependencies against the actual device firmware and known-working binaries.
3. Build a minimal Rust executable, then SDL rendering and input. If a Rust standard library build requires a newer libc than the device provides, investigate a compatible pinned toolchain/sysroot or another documented build strategy before adding features. Do not assume generic static musl solves vendor SDL dependencies.
4. Use target-specific linker and pkg-config paths; prevent host library leakage. Inspect output with file and target-compatible readelf (ELF header, interpreter, NEEDED entries, symbol versions). Record pinned toolchain/container and library versions and exact build commands.
5. Prefer one binary only if both devices pass physical tests. If separate builds are needed, document how the PAK chooses the correct artifact.

## Launcher considerations
- Use POSIX-compatible shell and LF line endings; resolve paths relative to the launcher, quote paths and avoid hard-coded SD mount locations. Confirm executable permissions on target filesystems.
- Inspect how existing MinUI tools inherit environment variables, library paths and process lifecycle. Do not blindly replace LD_LIBRARY_PATH or depend on OnionOS-only paths. Use private, compatible libraries only when needed and license permits distribution.
- Capture stdout/stderr and exit status in a writable app-owned log location on SD (existing community PAKs use the platform userdata logs directory). Document location and failure recovery; keep log size reasonable.
- Do not invoke firmware patchers, reboot/shutdown scripts, or modify existing system files. Release resources and return to the launcher on exit.

## Display, input and power
- Start with a 640×480 logical layout. MinUI release notes mention optional 560p mode for the Mini Flip and some Mini v4 units; test active display size, scaling and readability.
- Confirm actual SDL key/controller events for D-pad, A and B on each device. Keep desktop keyboard mappings separate. Include startup error messages/logs.
- Do not assume a standalone PAK inherits MinUI's emulator-specific sleep, lid-close or power behavior. Test safely and report limitations, including what happens after wake and whether clean exit still works. Do not override device power policy in the proof of concept.

## Deliverables for issue #1
Reproducible desktop and target build commands, installable ZIP/PAK, dependency/license notes, test instructions and real-device status. Update this document with verified facts and exact commands when available. See [references](REFERENCES.md) and [testing](TESTING.md).
