# MinPoke coding agent instructions

## Mission

MinPoke is a standalone, offline Game Boy Advance homebrew reference ROM. The first guide covers original English Pokémon FireRed. Issues #13, #20 and #21 expand the same ROM to FireRed, LeafGreen, Ruby, Sapphire, Emerald, Gold, Silver, Crystal, Red, Blue and Yellow. The ROM targets Miyoo Mini Plus and Miyoo Mini Flip MY285 on MinUI and GKD Pixel 2 on TortOS through their GBA emulators.

Read the assigned issue first and consult [product](docs/PRODUCT.md), [architecture](docs/ARCHITECTURE.md), [Gen III data](docs/FIRERED-DATA.md), [Gen II data](docs/GEN2.md), [Gen I data](docs/GEN1.md), [references](docs/REFERENCES.md) and [testing](docs/TESTING.md) as relevant. Issue #16 integrated #6–#10. Keep edition-specific facts and uncertainties traceable across generations. Later generations, artwork and hack support have their own issues.

## Engineering

- Use C++, Butano and devkitARM with pinned versions. Keep controller navigation testable on a host and rendering native to 240×160.
- Compile validated pack-local tables into cartridge ROM. Avoid runtime JSON, files, networking, emulator integrations, save writes and unbounded allocations.
- Keep data import and verification in Python. Validate schema, references, limits, encoding and historical behavior. Distinguish catalog membership from availability and known facts from gaps.
- Preserve GPLv3 and applicable upstream notices. Exclude Pokémon game binaries, commercial art and copied game flavor text.
- Rust, SDL and the original MinUI PAK are legacy. Keep their historical verification available.

## Workflow

Use one issue branch and PR. Run host tests, audits, cross-build, ROM inspection and desktop mGBA checks. Report actual evidence, exact revisions and pending hardware checks. Include a downloadable ROM, screenshots, checksums and installation steps for the three models. Use Refs #N pending owner feedback. Never self-merge, publish a release or close the issues without owner approval.
