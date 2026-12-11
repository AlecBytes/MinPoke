# Release-candidate verification

## Historical FireRed candidate

The release-candidate ROM is **300,468 bytes**, SHA-256 `214160b98a17dd855fbe204f5b87adfe9443222d02933d72c8029316f6f0ccc3`. Butano 21.10.1 and devkitARM GCC 16.1.0 built it from a clean checkout twice with byte-for-byte matching ROMs. The ELF allocates 30,772 bytes of EWRAM and 10,836 bytes of IWRAM. The guide uses 27,136 bytes of background VRAM and 32 bytes of palette RAM.

Host tests passed for FireRed, schema 1, the alternate type chart, and malformed inputs. The independent FireRed audit and deterministic supplement regeneration also passed. Desktop mGBA libretro `0.11-212-7a12d6d` passed fresh boot, search, cross-navigation, paging, hold-to-scroll, a held scope key, long names, empty states, and save-state restoration. The run observed 849 screen updates, each two emulated frames after input. [Candidate screenshots](RELEASE-SCREENSHOTS.md)

The owner confirmed that the earlier feedback build works. The release-candidate hardware matrix is pending. Use the same ROM on the Miyoo Mini Plus, Miyoo Mini Flip MY285 and GKD Pixel 2, and record the details separately for each configuration.

| Device | Firmware/core | Scaling, controls and exits | Fresh boot and resume |
| --- | --- | --- | --- |
| Miyoo Mini Plus | Pending | Pending | Pending |
| Miyoo Mini Flip MY285 | Pending | Pending | Pending |
| GKD Pixel 2 | Pending | Pending | Pending |

Use the [handheld checklist](TESTING.md) and check suspend or lid resume where the firmware offers it. After a fresh launch, try a long Pokédex or learner list before returning to the front end and reopening MinPoke. Report the ROM hash and exact firmware and core with any result.
