# MinUI development reference

> Historical native Rust/SDL/PAK notes. The active project builds a standalone GBA ROM. See [current architecture](ARCHITECTURE.md) and [handheld testing](TESTING.md).
## Platform and launch

The platform source in upstream MinUI `v20251127-1` identifies `MY285` as Miyoo Mini Flip within `miyoomini`. The release’s Extras bundle places the Clock and Input tools in `Tools/miyoomini`. Upstream uses a separate `my355` platform for the Miyoo Flip. MinUI release notes first list Mini Flip support in `MinUI-20251023-0`. Record the actual MinUI and stock firmware versions on both test devices. [Platform source](https://github.com/shauninman/MinUI/blob/v20251127-1/workspace/miyoomini/platform/platform.c) · [Pak documentation](https://github.com/shauninman/MinUI/blob/v20251127-1/PAKS.md) · [MinUI releases](https://github.com/shauninman/MinUI/releases)

MinUI launches tool PAKs synchronously and starts its menu again when the tool returns. The launcher inherits `LD_LIBRARY_PATH`, which MinUI prefixes with the installed `.system/miyoomini/lib` and whose firmware paths also include `/customer/lib`. MinPoke sets `SDL_HIDE_BATTERY=1` for its process, resolves its executable relative to `launch.sh`, and records startup and exit in `LOGS_PATH/MinPoke.txt`. The fallback log lives inside the PAK. [MinUI launcher](https://github.com/shauninman/MinUI/blob/v20251127-1/skeleton/SYSTEM/miyoomini/paks/MinUI.pak/launch.sh) · [Miyoo boot environment](https://github.com/shauninman/MinUI/blob/v20251127-1/skeleton/BOOT/miyoo/app/miyoomini.sh)

## SDL and device behavior

The Miyoo platform builds against Shaun Inman’s custom SDL 1.2 fork. The released `libSDL-1.2.so.0` exports MinPoke’s video and event functions. The fork uses fbcon and the Miyoo MI_GFX path for RGB framebuffer presentation. MinPoke renders an RGB565 frame and uses SDL’s software-surface blit, flip, key event, and cleanup APIs. The x64 Windows preview uses stock SDL 1.2.15 with the same drawing code. [MinUI build recipe](https://github.com/shauninman/MinUI/blob/v20251127-1/workspace/miyoomini/makefile) · [SDL fork examined](https://github.com/shauninman/SDL-1.2/tree/0e0919585f2f809471ba45bdc16624ef4e887bc0)

| Control or mode | MinUI Miyoo source |
| --- | --- |
| D-pad Up and Down | SDL keyboard Up and Down, Linux key codes 103 and 108 |
| A and B | SDL Space and Left Ctrl, Linux key codes 57 and 29 |
| Default mode | 640×480, 16-bit drawing surface |
| Optional 560p mode | 752×560 when `/sys/class/graphics/fb0/modes` lists `752x560p` and `$USERDATA_PATH/enable-560p` exists |

MinPoke centers and scales its 640×480 layout within the chosen mode. The mapping and detection rule come from upstream source. The app uses SDL cleanup on exit. MinPoke leaves power and lid handling to the running platform. [Button definitions](https://github.com/shauninman/MinUI/blob/v20251127-1/workspace/miyoomini/platform/platform.h) · [Display and lid code](https://github.com/shauninman/MinUI/blob/v20251127-1/workspace/miyoomini/platform/platform.c) · [Hardware results](TESTING.md#issue-1-hardware-results)

## Cross-build and binary inspection

MinUI’s `makefile.toolchain` selects `union-miyoomini-toolchain`. That recipe installs the `v0.0.3` Buildroot archive and exports `arm-linux-gnueabihf-`. The archive contains GCC 8.3.0 and glibc 2.28. The published `minui.elf` and `libSDL-1.2.so.0` are ELF32 little-endian ARM, EABI5 hard-float. The launcher binary requests `/lib/ld-linux-armhf.so.3`. The SDL library requires versions through `GLIBC_2.28`. [MinUI toolchain selection](https://github.com/shauninman/MinUI/blob/v20251127-1/makefile.toolchain) · [Pinned toolchain recipe](https://github.com/shauninman/union-miyoomini-toolchain/tree/cfcae3083679de59d6600d4ba05676c654b6d24e) · [Published MinUI release](https://github.com/shauninman/MinUI/releases/tag/v20251127-1)

MinPoke uses Rust 1.85.1 `armv7-unknown-linux-gnueabihf` with `target-cpu=cortex-a7`. On Windows, Zig 0.13.0 provides the linker and glibc 2.28 link target. The linker resolves MinPoke’s SDL calls against the exact SDL ELF extracted from `MinUI-20251127-1-base.zip`. The build runs directly on Windows. Its ELF uses the same class, EABI, float ABI, and interpreter as the published MinUI launcher, with runtime libraries found through the inherited MinUI environment and system defaults.

| ELF | Direct shared libraries |
| --- | --- |
| `minpoke` | `libSDL-1.2.so.0`, `libpthread.so.0`, `libc.so.6`, `libdl.so.2`, `ld-linux-armhf.so.3` |
| MinUI `libSDL-1.2.so.0` | `libmi_sys.so`, `libmi_ao.so`, `libmi_gfx.so`, `libcam_os_wrapper.so`, `libmsettings.so`, `libm.so.6`, `libdl.so.2`, `libpthread.so.0`, `libc.so.6` |

The MinPoke executable references `GLIBC_2.4`, `GLIBC_2.16`, `GLIBC_2.18`, and `GLIBC_2.28`. The PAK uses SDL from the installed MinUI and vendor libraries from firmware. Only the app, launcher, licenses, and source information are packaged. To reproduce the build and inspect it with GNU readelf (available from MSYS2/binutils on Windows):

```powershell
rustup target add armv7-unknown-linux-gnueabihf
python scripts/build.py pak
readelf -h -l -d -V -A target/armv7-unknown-linux-gnueabihf/release/minpoke
readelf -h -d -V -A .work/miyoo-sdl/libSDL-1.2.so.0
python -m zipfile -l dist/MinPoke-miyoomini.zip
```

This evidence covers the published toolchain and runtime files. See [testing](TESTING.md) for the checks on each device’s installed MinUI and firmware.
