# Testing and hardware validation

The coding agent can verify desktop builds and inspect target packages. Alec performs physical-device checks unless real hardware access is explicitly available. Do not conflate those levels of verification.

## Automated and desktop checks
- Run cargo fmt --check, cargo clippy and cargo test when supported. Document commands and failures/skips.
- Unit-test menu navigation: initial selection, Up/Down (including wrap or clamp behavior), Accept dispatch for placeholders, Back/Exit behavior.
- Desktop smoke test: screen renders, text and selection are legible, keyboard input works, app exits and can relaunch. Test window size/scaling as appropriate.
- Inspect target package: correct archive nesting, launch.sh LF line endings, expected binary architecture/ABI/interpreter and dependencies, bundled license notices, no unrelated files. Build from a clean checkout.

## Owner test procedure
1. Record device model, stock firmware and MinUI release; back up the SD card or use a spare test card.
2. Extract the supplied MinPoke.pak into the verified Tools/platform folder. Do not overwrite any existing tools.
3. Boot normally and open Tools > MinPoke with Wi-Fi disabled if available.
4. Verify the title, menu highlight and all labels. Navigate repeatedly in both directions, select each placeholder and confirm feedback. B and Exit should return to MinUI.
5. Repeat launch/exit at least three times. Check that MinUI's own controls and display still work and existing games launch normally.
6. Where safe, test ordinary power/sleep and lid close/open (MY285); record whether the screen/input recover and exit still works. Do not repeatedly force power-off if the app hangs. Note optional 560p display results if that mode is in use.
7. If anything fails, record the exact step, screen behavior and app log. Remove the PAK if necessary; do not patch internal storage to troubleshoot.

## Issue #1 validation matrix

| Check | Desktop | Mini Plus | Mini Flip (MY285) |
| --- | --- | --- | --- |
| Launch / render | Pending | Pending | Pending |
| Up/Down, A, B | Pending | Pending | Pending |
| Exit and repeated relaunch | Pending | Pending | Pending |
| Readability / scaling | Pending | Pending | Pending |
| Offline operation | Pending | Pending | Pending |
| Sleep / wake / lid behavior | N/A | Pending | Pending |
| Return to normal MinUI operation | N/A | Pending | Pending |

Cross-build and package inspection: Pending.

For each result record build commit, package identifier, device/firmware version and Pass / Fail / Not tested / N/A with notes. Record hardware evidence in the PR or issue. Leave the milestone open until the owner confirms acceptance; known limitations require owner agreement.
