# MinPoke

MinPoke is a native, offline Pokémon reference app for MinUI. Alec reported that version 0.0.2, which adds the English FireRed Pokédex, passed physical validation on the **Miyoo Mini Plus** and **Miyoo Mini Flip (MY285)**. [Issue #4](https://github.com/AlecBytes/MinPoke/issues/4)

The 0.0.3 test build adds base stats, level-up moves and evolution-family browsing for the 386 FireRed catalog entries. Physical validation for this build is tracked in [issue #6](https://github.com/AlecBytes/MinPoke/issues/6).

## Install and test

1. Download `MinPoke-miyoomini.zip` from the **Test PAK** workflow run for the build you want, or build it below. GitHub wraps the file in an outer artifact ZIP. Use a backed-up card and set the previous MinPoke PAK aside before testing.
2. Extract `MinPoke-miyoomini.zip` at the root of the MinUI SD card so the launcher is at `Tools/miyoomini/MinPoke.pak/launch.sh`. The folder is the same on both devices. Use the installed MinUI release’s Extras bundle to confirm the folder on your card.
3. Boot MinUI normally and open **Tools → MinPoke**. D-pad Up/Down moves the highlight. A opens **Pokédex** or selects a home item. In the dex, Left changes scope, Right changes sort, L/R moves a page, and A opens detail. B goes back one screen. B at home or **Exit** returns to MinUI.
4. In details, use Left/Right for tabs, Up/Down to scroll moves or evolution links, and L/R to cycle family members on the current tab. On Evolution, A follows the highlighted link. B restores the original list selection and scroll.
5. Follow the [physical-device checklist](docs/TESTING.md#issue-6-physical-device-checklist) and record the firmware, display mode and results for each handheld.

If it returns immediately, check `.userdata/miyoomini/logs/MinPoke.txt` on the SD card. When MinUI’s log directory is unavailable, look for `MinPoke.log` inside the PAK. Each launch replaces the previous log, so save the failing log before retrying. Check the directory nesting and filename if the tool is missing. A loader error warrants recording the exact MinUI and device firmware versions.

To uninstall, delete `Tools/miyoomini/MinPoke.pak` and, if desired, `.userdata/miyoomini/logs/MinPoke.txt`.

## Build on Windows x64

Install Python 3.11 or later, Rust through rustup with the x64 MSVC host, and Visual Studio Build Tools with **Desktop development with C++** and a Windows SDK for the desktop preview. The repository pins Rust 1.85.1. The packaging script downloads and verifies Zig 0.13.0 and the SDL link inputs. The initial setup needs internet access.

```powershell
rustup target add armv7-unknown-linux-gnueabihf
python scripts/build.py check
python scripts/build.py desktop
python scripts/build.py desktop --560p
python scripts/build.py pak
```

The desktop preview uses the arrow keys, Page Up/Down for L/R, Enter or Space for A, and Esc for B. The PAK build writes `dist/MinPoke-miyoomini.zip` and a ready-to-copy `dist/Tools/miyoomini/MinPoke.pak`. The ZIP includes the FireRed data pack. The same package uses 640×480 by default and follows MinUI’s 752×560 setting on supported units.

## Project documentation

- [Agent instructions](AGENTS.md)
- [Product direction](docs/PRODUCT.md)
- [Architecture](docs/ARCHITECTURE.md)
- [MinUI development and ABI evidence](docs/MINUI-DEVELOPMENT.md)
- [Reference projects](docs/REFERENCES.md)
- [FireRed data and regeneration](docs/FIRERED-DATA.md)
- [Testing](docs/TESTING.md)

## License and affiliation

See [LICENSE](LICENSE) for MinPoke’s code license. The PAK includes toolchain notices and uses the SDL and vendor libraries already installed by MinUI and the device firmware. MinPoke is an independent fan project, unaffiliated with Nintendo, Game Freak, The Pokémon Company, or MinUI.
