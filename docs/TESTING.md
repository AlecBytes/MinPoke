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

| Check | Mini Plus | Mini Flip (MY285) |
| --- | --- | --- |
| Appears in Tools and launches offline | Pending | Pending |
| Display and readability at 640×480 | Pending | Pending |
| Optional 752×560 mode | N/A if unsupported | Pending where enabled |
| D-pad Up/Down, A, B | Pending | Pending |
| Three clean exits and relaunches | Pending | Pending |
| Power, sleep and wake | Pending | Pending |
| Lid close and open | N/A | Pending |
| Normal MinUI operation after exit | Pending | Pending |

Record Pass, Fail, or N/A with notes in the PR or issue. Physical validation remains with Alec.
