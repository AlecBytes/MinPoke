# Testing and hardware validation

## Build and desktop evidence

| Check | Result |
| --- | --- |
| `cargo fmt --check`, `cargo clippy --locked --all-targets -- -D warnings`, `cargo test --locked` | Passed through `python scripts/build.py check` on Windows x64 with Rust 1.85.1. Four tests cover wrap, placeholder feedback, Back/Exit and drawing at both dimensions. |
| Windows SDL smoke test | Passed with SDL 1.2.15. Sent key messages to three successive windows and checked rendered highlight and feedback pixels at 640×480 and 752×560. Both wrap directions, all four placeholders, Escape and Exit passed. |
| `python scripts/build.py pak` and ELF inspection | Passed. The ARM ELF matches the release loader and hard-float ABI. Its maximum glibc symbol requirement is 2.28. [ABI and dependency details](MINUI-DEVELOPMENT.md#cross-build-and-binary-inspection) |
| ZIP and launcher | Passed ZIP integrity, SD-root nesting, Unix executable permissions and LF checks. Ran the launcher under a POSIX shell with a stub executable to verify paths with spaces, inherited library paths, error status, and both log locations. |

## Physical-device checklist

1. Record the device model, stock firmware, MinUI version and the ZIP SHA-256 or PR commit. Use a backed-up card or spare test card.
2. Extract the ZIP at the SD root. Confirm `Tools/miyoomini/MinPoke.pak/launch.sh` exists. Safely eject the card, boot MinUI normally and open **Tools → MinPoke**. Disable Wi-Fi for the test if enabled.
3. Confirm the title, version, five rows and button hints fit and look readable. Up/Down should move one row and wrap. A on each of the four placeholders should show **Selected:** and the correct label. Movement should clear the message.
4. Exit once with B and once by selecting **Exit** with A. Repeat until you have launched and exited at least three times. Check that MinUI’s controls and display work and that a known game still starts.
5. On the MY285, if MinUI offers **Toggle 560p**, repeat the display and input checks in both modes, then restore your preferred setting. Record which display mode was active and whether the app filled it cleanly.
6. Test your usual power or sleep and wake sequence once. On the MY285, also test closing and reopening the lid. Record what happens to the screen, input, and ability to exit afterward. If the device stops responding, stop that test and capture the last observed state.
7. For a failure, save `.userdata/miyoomini/logs/MinPoke.txt` before relaunching. If absent, check `Tools/miyoomini/MinPoke.pak/MinPoke.log`. A photo of the display and the failing step are useful alongside the log.

## Issue #1 hardware results

| Device | Overall result |
| --- | --- |
| Miyoo Mini Flip (MY285) | Pass |
| Miyoo Mini Plus | Pass |

Alec reported both results for the 0.0.1 test PAK. Firmware versions, display modes, and individual checklist results are unrecorded.

Record Pass, Fail, or N/A with notes in the PR or issue.

## Issue #4 physical-device checklist

Repeat on the Mini Plus and Mini Flip (MY285).

1. Extract the 0.0.2 ZIP at the SD root. If testing alongside 0.0.1, store the old MinPoke PAK elsewhere on your computer and test with a fresh `Tools/miyoomini/MinPoke.pak`. Confirm `data/firered/pokemon.json` is inside it. Eject the card and launch with Wi-Fi off.
2. Open **Pokédex** with A. Check FireRed branding, numbered rows and `Kanto / Number`. Use D-pad and L/R to scroll. Open a detail with A, then B back to the same selected row and viewport.
3. Use Left to switch between Kanto (151) and National (386). Use Right to switch between number and name order. Check that a shared species stays selected, and that National-only Deoxys #386 shows Psychic and only a National number. Check Clefairy #035 (Normal), Magnemite #081 (Electric / Steel), Charizard #006 (Fire / Flying) and the distinct Nidoran♀ #029 and Nidoran♂ #032 labels.
4. Use B to reach home, then B or Exit to return to MinUI. Check the other home placeholders and repeat launch and exit. Test normal sleep/wake and the MY285 lid if safe. On the MY285, repeat list/detail display and navigation in 752×560 mode when available.
5. Record stock firmware, MinUI version, display mode, first-open responsiveness and any failures. Save `.userdata/miyoomini/logs/MinPoke.txt` before relaunching. It reports time from Rust startup to the home frame, first Pokédex open through frame presentation, and approximate peak resident memory (`VmHWM`) on Linux. For a missing-pack check on a spare card, temporarily move `data/firered` out of the PAK and confirm the error screen returns home with B.

### Issue #4 hardware results

| Device | Overall result |
| --- | --- |
| Miyoo Mini Plus | Pass |
| Miyoo Mini Flip (MY285) | Pass |

Alec reported an overall validation pass for 0.0.2. Firmware versions, device timings, display modes, and individual checklist results are unrecorded.

### Issue #4 desktop and build results

- Formatting, Clippy and eight Rust tests passed. Pack tests cover the alternate fixture, FireRed counts and types, missing and malformed data, schema mismatch, duplicate IDs/numbers, invalid references, empty lists and the read limit.
- Windows SDL smoke testing at 640×480 and 752×560 covered the FireRed list, paging, scope/order, details, retained list view, home placeholders and exit. The same run exercised the synthetic pack and recovered from missing and malformed packs. The data root contained spaces and differed from the working directory.
- Three fresh Windows release processes reported 102–110 ms from Rust startup through the home frame and 1.47–1.61 ms for the first FireRed frame. Approximate peak working set after browsing was 13.7–14.3 MiB. These measurements use the workstation's normal filesystem cache.
- ARM ELF and ZIP inspection passed. The published MinUI ABI, loader and direct dependencies match the baseline. The maximum referenced glibc version is 2.28. The FireRed files occupy 43,151 bytes total including the upstream notice. The uncompressed ZIP is about 780 KiB.
