# Generation III release candidate

## Install or update

Open the candidate ZIP and extract `MinPoke.gba`. Compare it with the SHA-256 in `SHA256SUMS`. On Windows, run `Get-FileHash -Algorithm SHA256 -LiteralPath .\MinPoke.gba`. Copy the ROM to the existing GBA library on each handheld and launch it from that library. To update, replace only MinPoke's ROM after exiting its emulator session. The ROM has no battery saves. An emulator may keep its own per-game states, so use a fresh launch after replacing a build.

For removal, exit the emulator and remove the MinPoke ROM. Remove its emulator states only if you want to discard them. The guide needs no BIOS file, installation script or firmware change. [Models, core selection and controls](TESTING.md)

If the launcher cannot find the ROM, check the folder tag or GBA shelf and extract the raw file from the ZIP. If an older screen resumes after an update, quit and start without loading the previous state. Report the ROM checksum, firmware and core, model, and exact screen or button sequence if a problem persists.

## Verify and publish

The [GBA workflow](https://github.com/AlecBytes/MinPoke/actions/workflows/gba.yml) builds and checks the candidate on the PR. The candidate version in `CANDIDATE.txt` identifies the source revision. `MinPoke-candidate.zip.sha256` verifies the ZIP and `SHA256SUMS` inside it verifies the ROM. The package contains exact linked section sizes, source, licenses, and install instructions. See the [candidate regression results](RELEASE-TESTS.md) and [native screenshots](RELEASE-SCREENSHOTS.md).

`SOURCE.tar.gz` contains MinPoke and the pinned Butano engine source in separate directories. From the extracted `minpoke` directory, use the pinned devkitARM environment documented in [DEVELOPMENT.md](../DEVELOPMENT.md), run `python3 scripts/compile_guide.py`, then run `make -C gba LIBBUTANO="$PWD/../butano/butano" -j2`. The source bundle includes the Python importers and all five edition packs used in the build.

Before publishing, review the device checklist, record model and firmware/core for each result, confirm the release version with the owner, then publish the approved candidate archive and its checksum with the release notes. The CI workflow produces review artifacts. The owner chooses the final version and whether to tag and publish.

## Coverage

One ROM covers English FireRed, LeafGreen, Ruby, Sapphire and Emerald. Use **Switch Game** on Home to change editions. The guide includes each edition's regional and National Pokédex, type chart, move compatibility and known encounters. Catalog membership is separate from catchability. See the data notes for remaining coverage gaps. [Data sources and limits](FIRERED-DATA.md)

MinPoke is an independent guide and has no affiliation with the Pokémon rights holders. [License and dependencies](REFERENCES.md)
