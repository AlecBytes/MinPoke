# MinPoke

MinPoke is an offline Game Boy Advance homebrew reference for the original English Pokémon FireRed, LeafGreen, Ruby, Sapphire, Emerald, Gold, Silver, Crystal, Red, Blue and Yellow. One `MinPoke.gba` contains regional and National Pokédexes, Type Matchups, Moves and Locations for all eleven editions. It starts in FireRed. Select **Switch Game** on Home to change editions. Red, Blue and Yellow use one Kanto order and a single Special stat. [All eleven editions and Gen I checks](docs/GEN1.md) In Johto, use Left to switch between New and Old order. [Generation II coverage and limits](docs/GEN2.md)

Download the [GBA feedback build](https://github.com/AlecBytes/MinPoke/actions/workflows/gba.yml) for the revision under review. Open `MinPoke.gba` in mGBA or put the same file in each handheld's GBA library. See [installation and testing](docs/TESTING.md), [release candidate instructions](docs/RELEASE.md) and [data coverage](docs/FIRERED-DATA.md).

## Build

Use C++, Butano 21.10.1 and the GBA development packages from devkitARM. The workflow pins the complete linux/amd64 toolchain image.

```sh
git clone --depth 1 --branch 21.10.1 https://github.com/GValiente/butano.git .work/butano
test "$(git -C .work/butano rev-parse HEAD)" = 67afc034335e2aa873091c6da20d9568984b8d0b
python3 scripts/compile_guide.py
make -C gba -j2
```

The ROM is `gba/MinPoke.gba`. The default compiler command builds all eleven editions. Pass `--pack PATH` to build a specific pack or repeat it to compile several packs into one ROM. The first path sets the initial game. [Architecture](docs/ARCHITECTURE.md) · [References and notices](docs/REFERENCES.md)

The base data and Python importer carry forward PR #15 at `0853dbbce5c287a67c085734e60840039c9b2039`. The Rust, SDL and MinUI PAK files are legacy. [Historical build notes](docs/MINUI-DEVELOPMENT.md)

MinPoke uses [GPLv3](LICENSE). Pokémon names identify the original game and its reference entries. MinPoke is an independent project.
