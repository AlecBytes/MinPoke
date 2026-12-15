# Testing

## Try the same ROM on each handheld

| Device | Where to copy `MinPoke.gba` | Core |
| --- | --- | --- |
| Miyoo Mini Plus, MinUI | The card's existing `Roms/... (GBA)` folder. Use its configured `... (MGBA)` library if that is where you launch GBA games. | Stock `(GBA)` uses gpSP. The optional `(MGBA)` launcher uses mGBA. |
| Miyoo Mini Flip **MY285**, MinUI | Its existing GBA library. The baseline folder is `Roms/Game Boy Advance (GBA)`; your card can have a custom prefix. | Check the folder tag and installed PAK. MY285 uses the `miyoomini` platform. |
| GKD Pixel 2, TortOS | Its configured GBA shelf, usually `Roms/Game Boy Advance` or an existing `Roms/gba` alias. | TortOS documents mGBA. Confirm the installed firmware and core. |

The inspected MinUI card had `Roms/03) Game Boy Advance (GBA)` and a gpSP launcher. It also had the optional mGBA launcher. Check each physical card before copying. After copying, safely eject it, open the GBA library and launch **MinPoke**. [MinUI folder tags](https://github.com/shauninman/MinUI/blob/v20251127-1/skeleton/BASE/README.txt) · [TortOS system folders](https://github.com/ericreinsmidt/TortOS)

1. Try native or aspect-preserving scaling and your usual scaling. Verify A/B, L/R, Start and Select, then exit via the emulator menu. Try both a state resume and a fresh launch.
2. In Pokédex, **Left** switches scope and **Right** switches sort. **Start** opens search and **Select** opens the type filter. In search, **A** enters a character, **Select** deletes, **L** clears and **B**, **Start** or **R** shows results. Switch to National, search **386** and open Deoxys. **B** should restore the result.
3. In a species, **Left/Right** changes tabs, **L/R** changes family member and **Start** changes Learnset methods. Check Eevee's branches and Charizard's **4× Rock** defense.
4. Change types with **Left/Right** and offense/defense with **A**. In Moves, press **Right** to open **Sort Moves**. Check the TM-only and HM-only views in machine-number order. The TM view shows the TM number, move name, and type from left to right. Open a move to see its number. Check **Shadow Ball → Physical / TM30** or **Surf → HM03** and follow a compatible species. In Locations, try **Route 1 → Land → Pidgey** and follow both cross-links. In Sandshrew's Locations tab, check the LeafGreen notice.
5. Report device, firmware/core, ROM hash, scaling mode, clipping or lag and exit/resume behavior. The owner reported that the feedback ROM works. The report did not specify the device, core, or checklist steps, so device-by-device verification remains pending.

## Host and desktop checks

After generating headers, run `python3 scripts/test_guide.py` using a C++20 host compiler. The GBA workflow checks the ROM header and link sections and packages the raw ROM, checksum, map, source links, notices and this guide.

Run `python3 tests/mgba_smoke.py --core <mGBA libretro core> --rom gba/MinPoke.gba --output dist/screenshots` for native 240×160 capture and button navigation. [Historical PAK results](https://github.com/AlecBytes/MinPoke/blob/0853dbbce5c287a67c085734e60840039c9b2039/docs/TESTING.md)

## Verified feedback build

- The clean Linux x64 cross-build used Butano 21.10.1 and devkitARM GCC 16.1.0. ROM header `MINPOKE` / `MNPK` and checksum passed. Size **300,248 bytes**, SHA-256 `107d0176f55b81c13dc117bbae1fc0c1ba014146154f7358dccf2ab15570a8e1`.
- The ELF allocates 30,772 bytes in EWRAM and 10,836 bytes in IWRAM. Render assets use 27,136 bytes of background VRAM and 32 bytes of palette RAM. The ELF section report and link map are in the download. Stack high-water usage was not instrumented.
- The host tests passed on Windows with GCC 13.2.0 and in Linux CI. They covered navigation, the alternate Clockwork type matrix, absent schema 1 data and rejection of malformed tables. Independent audits checked 386 stat lines and ordered learnsets, 354 move records, 184 evolution links, 289 type pairs, 315 wild tables and nine trade pairs. Base and supplemental data reproduced byte-for-byte.
- Desktop mGBA libretro `0.11-212-7a12d6d` passed repeated boot, all four guide routes, cross-links, prefix and exact-number searches, the type filter, button paging and held scrolling, a long location name, and both missing-location states. Every observed transition appeared two emulated frames after a button press. [Native screenshot gallery](SCREENSHOTS.md)

## Multi-game development checks

Run `python scripts/test_guide.py` to test all five editions and the legacy synthetic pack. The host tests switch through the five real editions, follow a learnset link in each and check dex membership, editions' Deoxys formes, version exclusives and machine counts. The synthetic registry test checks selector cancellation, filter and query resets with different pack-local IDs, duplicate game ID rejection and deterministic generation.

Run the initial cross-edition catalog and encounter audit with the existing pinned FireRed CSV directories and the three reference checkouts listed in the data notes.

```sh
python scripts/audit_gen3.py --source .work/pokeapi --extra .work/pokeapi-gba --pokefirered .work/firered-upstream --pokeruby .work/pokeruby --pokeemerald .work/pokeemerald
```

Add `--multi-game` to the desktop mGBA command for the default eleven-game ROM. The check traverses the selector, regional dexes and Deoxys entries, then checks Gen I Magnemite, Pikachu, Ekans and Yellow's starter restriction. It checks Chikorita and Magnemite in all three Johto games before returning to FireRed. [Data audit scope and results](FIRERED-DATA.md#generation-iii-expansion-audit)

The clean ARM build at `fe7dd7229633fef7535bbb4bb024f3f88a977795` passed the ROM header and cartridge checks with devkitARM 16.1.0. The linked ROM is 1,001,480 bytes. The ELF reports 30,772 allocated EWRAM bytes and 11,040 allocated IWRAM bytes, excluding live stack peaks and unused heap capacity. Background VRAM uses 27,136 bytes and palette RAM uses 32 bytes. The downloaded ROM SHA-256 is `ad1afcb27c9d47a9fe8d8a07460441bd65831bbb79e575924b333c7deb3fb79b`. [CI run](https://github.com/AlecBytes/MinPoke/actions/runs/48669222034)

Desktop mGBA libretro `0.11-212-7a12d6d` passed the FireRed smoke suite, then switched through LeafGreen, Ruby, Sapphire and Emerald before restoring a fresh FireRed home screen. It produced 23 native screenshots. [Edition screenshots](SCREENSHOTS.md#generation-iii-edition-selection)

The owner confirmed that the five-edition feedback ROM works and approved merging PR #22. Model-specific results were not reported. For per-model checks, boot the same ROM, open **Switch Game**, and visit a Kanto and a Hoenn edition. Look up a species and follow its learnset and encounter links, then switch back to FireRed and confirm that its default view returns.

PR #22 integrated TM/HM numbering and sort alongside pack selection. PR #18 brings empty-result controls, held-button behavior and candidate packaging to the five-edition build. [Generation III integration](https://github.com/AlecBytes/MinPoke/pull/22) [Release hardening](https://github.com/AlecBytes/MinPoke/pull/18)

For the [Johto packs](GEN2.md), check the two orders, Eevee?s day/night branches, Gold versus Silver exclusives, Crystal?s tutor and a time-specific encounter. Return to FireRed and confirm a fresh search. Hardware checks can be batched with Generation I.

### Eight-game verification

[Build c9012ff](https://github.com/AlecBytes/MinPoke/actions/runs/48892872732) produced two identical 1,422,472-byte ROMs with devkitARM 16.1.0 and Butano 21.10.1. SHA-256 was 13595deb4109b89d8776c86b988f7b8bfd64f69f7b63b1dec6304ea82bd61a0a. ELF allocation was 30,772 bytes EWRAM and 11,040 bytes IWRAM, excluding live stack peaks and unused heap. Background VRAM uses 27,136 bytes and palette RAM uses 32 bytes. Desktop mGBA 0.11-212-7a12d6d passed boot, restore and eight-game navigation. Additional checks covered the Crystal tutor, Eevee timing, Route 32 groups and Curse. [Native screenshots](SCREENSHOTS.md#generation-ii-guides)

For the [eleven-game candidate](GEN1.md), compare Magnemite in Red and Gold. Check the starter Pikachu evolution notice and Charizard's Fly compatibility in Yellow. Open Ekans in Red, check Blue's trade notice and return to FireRed. Use the same ROM for all handheld checks and report the model, core, readability and resume behavior.

### Eleven-game verification

[Build 064a5fd](https://github.com/AlecBytes/MinPoke/actions/runs/48908558518) produced two identical 1,607,836-byte ROMs with devkitARM 16.1.0 and Butano 21.10.1. ROM SHA-256 was f01f749b8532d557021174788a11b30eb552d7b2a5f328887d1fe362a2d9ee7d. ELF allocation was 30,772 bytes EWRAM and 11,040 bytes IWRAM, excluding live stack peaks and unused heap. Background VRAM uses 27,136 bytes and palette RAM uses 32 bytes.

Desktop mGBA 0.11-212-7a12d6d passed repeated boot, state restore and navigation through all eleven editions, including returning to a fresh FireRed home screen. The test captured 43 screens. [Gen I screenshots](SCREENSHOTS.md#generation-i-guides) [Coverage by edition](GEN1.md#combined-guide-coverage)

### Move source verification

[Build ad24b18](https://github.com/AlecBytes/MinPoke/actions/runs/49605301714) produced two identical 1,658,004-byte ROMs with devkitARM 16.1.0 and Butano 21.10.1, 50,168 bytes larger than the eleven-game candidate above. ROM SHA-256 was 531517555efd59a4d02a4c3407ccedc7984f1fcf517119e9dbc02e55c018139a. ELF allocation (30,772 bytes EWRAM, 11,040 bytes IWRAM), background VRAM (27,136 bytes) and palette RAM (32 bytes) are unchanged. Live stack peaks were not measured.

Host tests passed on Windows GCC and in Linux CI, and the [source audit](MOVE-SOURCES.md) matched every entry to its pinned reference in all eleven editions. Desktop mGBA 0.11-199-0756cfb passed repeated boot, state restore and navigation, with every transition visible two frames after input. The test captured 57 screens. [Native screenshots](SCREENSHOTS.md#where-to-obtain-moves)

Handheld checks for this build are pending on all three models. Copy the ROM as described at the top of this page, then:

1. In FireRed, open **Moves → Giga Drain** and press **Left**. Expect **Celadon Gym**, TM19, one time only. Press **A** for Celadon City, then **B** to return.
2. Open **Roar** from the TM-only list. Expect a Route 4 item and a repeatable 1000 Pokédollar shop entry. Press **B** and confirm that the list position is kept.
3. Open **Dive** (HM08 cannot be obtained) and **Tackle** (no machine or tutor, learned by level-up).
4. Compare **Waterfall** in Ruby (Cave of Origin item) and Emerald (Sootopolis gift).
5. In Crystal, open **Flamethrower** (Goldenrod tutor) and **Return** (weekly gift).
6. Report the model, core, scaling, readability and any lag, then save-state resume and a fresh launch.
