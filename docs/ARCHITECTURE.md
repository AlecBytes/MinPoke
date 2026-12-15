# Architecture

The standalone GBA ROM uses C++, Butano and devkitARM. `gba/src/main.cpp` maps ten GBA buttons to actions and renders a 240×160 tile map. `gba/src/guide.cpp` owns the controller-first navigation and produces a testable text frame. A fixed stack retains selections, scroll, queries and filters. Switching evolution-family members keeps the active tab.

Python validates the existing schema 1 or 2 inputs and the optional version 1 guide supplement. It resolves pack-local IDs, then emits read-only tables with bounded indices and a single-byte string pool. Ranges link dex memberships, learnsets, reverse compatibility, evolution families and encounters. The compiler emits one namespace per game and a registry sorted by generation. The first input pack is the initial selection. Catalog, move and encounter IDs and string offsets stay local to the active pack. The selector replaces the active pack pointer and resets the navigation stack, filters, queries and result buffers. Pack data stays in cartridge ROM. The ROM has no runtime filesystem, network access or persistent game selection. Absent sections preserve basic browsing.

An optional `sources.json` per pack lists where each TM, HM and tutor move is obtained. It stays separate from the guide supplement so the encounter importers remain reproducible. The compiler stores one `Source` record per place and a range on each move, and it rejects a machine or tutor move that has neither a source nor an unavailable note. Area links reuse the pack's area IDs. The move page adds the records as a third tab, so the existing navigation stack restores the source after a visit to an area. [Coverage and checks](MOVE-SOURCES.md)

The type matrix stores the factors 0, 1, 2 and 4 in half units. Combined defense is calculated in quarter units and uses 2 for the neutral second factor of monotypes. The chart excludes abilities and other battle modifiers.

The UI uses one 4bpp background with 784 text tiles (25,088 bytes), a 32×32 map (2,048 bytes), 16 palette entries (32 bytes), and zero sprite tiles or OAM entries. The app keeps a 2,048-byte tile map buffer, a 1,200-byte text frame, 24 screens of navigation state and two 512-entry ID arrays. Input changes redraw the map through Butano. [Linked ROM and RAM results](TESTING.md)

The legacy Rust runtime and SDL PAK remain preserved for reference. [Legacy architecture at PR #15](https://github.com/AlecBytes/MinPoke/blob/0853dbbce5c287a67c085734e60840039c9b2039/docs/ARCHITECTURE.md)

For equal-size dexes the compiler prefers National for global lookups. Species pages keep the complete order selected in the dex. Optional pack-local tutor notes explain availability. Each time, swarm or tree group is a distinct method, so the same area and species links preserve context.

Gen I packs declare a single Special and only level and machine groups. The compiler maps the five values into shared stat storage, reserving a zero in the unused slot. Rendering sums only displayed values and limits the learnset filter and reverse legend to supported groups. No extra runtime data files are needed.
