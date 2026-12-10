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

## Issue #6 physical-device checklist

Run on the Miyoo Mini Plus at 640×480 and the Mini Flip (MY285) at 640×480 and 752×560 where available. Hardware validation is pending for the 0.0.3 test PAK.

1. Record the ZIP SHA-256 or PR commit, device model, stock firmware, MinUI version and display mode. Extract the inner `MinPoke-miyoomini.zip` at the root of a backed-up or spare MinUI SD card. Confirm `Tools/miyoomini/MinPoke.pak/data/firered/details.json` is present. Safely eject, boot MinUI and launch **Tools → MinPoke** with Wi-Fi off.
2. Open Bulbasaur from the Kanto list. On **Overview**, verify Grass/Poison and HP 45, Attack 49, Defense 49, Sp. Attack 65, Sp. Defense 65 and Speed 45. Right opens **Level-up Moves**. Verify Start, level 15 Poison Powder and Sleep Powder, and scroll to the bottom. Use R to switch to Ivysaur and Venusaur on that tab. Use L to return and B to confirm the original row and viewport.
3. Open Eevee's **Evolution** tab, verify the three stone branches and the unavailable Espeon and Umbreon branches. Highlight Umbreon and press A, then visit its Overview and moves. B should return to the original Kanto Eevee selection. Also check Pikachu → Raichu (Thunder Stone), Kadabra → Alakazam (trade), Golbat → Crobat (friendship 220+ and National Dex) and Scyther → Scizor (trade holding Metal Coat and National Dex).
4. Select National scope and open Deoxys #386. Verify the **Attack Forme** label, Attack and Sp. Attack 180, Defense and Sp. Defense 20, and level-15 Taunt. Check that headings, selection and button hints fit the display.
5. Back out from details to the list, then home and back to MinUI. Repeat launch and exit. Save `.userdata/miyoomini/logs/MinPoke.txt` before relaunching and report the home, first Pokédex and first detail frame timings, `VmHWM` if logged, and any readability or input issues.

### Issue #6 desktop and build results

- `python scripts/build.py check` passed on Windows x64 with Rust 1.85.1. It ran `cargo fmt --check`, `cargo clippy --locked --all-targets -- -D warnings` and 11 Rust tests.
- Reimporting the pinned CSVs reproduced the four FireRed files byte for byte. `verify_firered_details.py` checked all 386 stat lines and level-up tables, all 354 catalog moves and all 184 evolution links against the pinned FireRed reference.
- Windows SDL 1.2.15 smoke tests exercised tab changes, learnset scrolling, shoulder equivalents, link selection, a National-only family member reached from Kanto, and an identical list viewport after Back at 640×480 and 752×560. The synthetic and legacy packs also passed desktop smoke tests.
- Three fresh FireRed runs reported 86–93 ms to the home frame, 3.65–3.89 ms to the first Pokédex frame, and 0.65–0.99 ms to the first detail frame. Windows peak working set after browsing was 14.37–14.84 MiB. The measurements use normal filesystem caching.
- `python scripts/build.py pak` produced a 1,106,367-byte local ZIP with 255,266 bytes of FireRed data and notice. ZIP integrity, SD-root paths, line endings, file modes and packaged data bytes passed inspection. GNU `readelf` confirmed ELF32 ARM EABI5 hard-float, the MinUI interpreter and direct dependencies, and a maximum glibc requirement of 2.28.
- The packaged launcher passed a POSIX smoke test with a stub executable. It resolved the pack path with spaces, inherited the MinUI library path, preserved the stub's exit status and wrote to both supported log locations.
