# MinPoke

MinPoke is a native, offline Pokémon reference app for MinUI. The first milestone, [issue #1](https://github.com/AlecBytes/MinPoke/issues/1), is version 0.0.1. It displays a placeholder menu and checks launch, input, display, and exit. A single ARM build targets the **Miyoo Mini Plus** and **Miyoo Mini Flip (MY285)**. Alec reported a pass on the Mini Flip. Mini Plus validation is pending.

## Install and test

1. Download `MinPoke-miyoomini.zip` from the issue #1 PR’s **Test PAK** workflow artifact, or build it below. GitHub wraps the file in an outer artifact ZIP.
2. Extract `MinPoke-miyoomini.zip` at the root of the MinUI SD card so the launcher is at `Tools/miyoomini/MinPoke.pak/launch.sh`. The folder is the same on both devices. Use the installed MinUI release’s Extras bundle to confirm the folder on your card.
3. Boot MinUI normally and open **Tools → MinPoke**. D-pad Up/Down moves and wraps the highlight. A selects and shows inline feedback. B or **Exit** returns to MinUI.
4. Follow the [physical-device checklist](docs/TESTING.md#physical-device-checklist) and record the firmware, display mode, launch and exit results for each handheld.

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

The desktop preview uses the arrow keys to move, Enter or Space to select, and Esc to go back. The PAK build writes `dist/MinPoke-miyoomini.zip` and a ready-to-copy `dist/Tools/miyoomini/MinPoke.pak`. The same package uses 640×480 by default and follows MinUI’s 752×560 setting on supported units.

## Project documentation

- [Agent instructions](AGENTS.md)
- [Product direction](docs/PRODUCT.md)
- [Architecture](docs/ARCHITECTURE.md)
- [MinUI development and ABI evidence](docs/MINUI-DEVELOPMENT.md)
- [Reference projects](docs/REFERENCES.md)
- [Testing](docs/TESTING.md)

## License and affiliation

See [LICENSE](LICENSE) for MinPoke’s code license. The PAK includes toolchain notices and uses the SDL and vendor libraries already installed by MinUI and the device firmware. MinPoke is an independent fan project, unaffiliated with Nintendo, Game Freak, The Pokémon Company, or MinUI.
