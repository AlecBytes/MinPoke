# Architecture

The standalone GBA ROM uses C++, Butano and devkitARM. `gba/src/main.cpp` maps ten GBA buttons to actions and renders a 240×160 tile map. `gba/src/guide.cpp` owns the controller-first navigation and produces a testable text frame. A fixed stack retains selections, scroll, queries and filters. Switching evolution-family members keeps the active tab.

Python validates the existing schema 1 or 2 inputs and the optional version 1 guide supplement. It resolves pack-local IDs, then emits read-only tables with bounded indices and a single-byte string pool. Ranges link dex memberships, learnsets, reverse compatibility, evolution families and encounters. The ROM loads one compiled pack and has no runtime filesystem or network access. Absent sections preserve basic browsing.

The type matrix stores the factors 0, 1, 2 and 4 in half units. Combined defense is calculated in quarter units and uses 2 for the neutral second factor of monotypes. The chart excludes abilities and other battle modifiers.

The UI uses one 4bpp background with 784 text tiles (25,088 bytes), a 32×32 map (2,048 bytes), 16 palette entries (32 bytes), and zero sprite tiles or OAM entries. The app keeps a 2,048-byte tile map buffer, a 1,200-byte text frame, 24 screens of navigation state and two 512-entry ID arrays. Input changes redraw the map through Butano. [Linked ROM and RAM results](TESTING.md)

The legacy Rust runtime and SDL PAK remain preserved for reference. [Legacy architecture at PR #15](https://github.com/AlecBytes/MinPoke/blob/0853dbbce5c287a67c085734e60840039c9b2039/docs/ARCHITECTURE.md)
