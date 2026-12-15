# MinPoke Development

[Back to MinPoke](README.md)

This guide is for developers building, testing, or contributing to MinPoke. For downloads and installation on a handheld, see the [main README](README.md).

## Technology stack and prerequisites

- C++ and [Butano](https://github.com/GValiente/butano) 21.10.1.
- GBA development packages from devkitARM, GNU Make, Git, and Python 3.
- A C++20 host compiler for host tests.

The [GBA feedback workflow](.github/workflows/gba.yml) pins the complete Linux/amd64 toolchain image, `devkitpro/devkitarm@sha256:15b79ce75822c289538d8153da5fa7aafe5e6adc32ad8a575a197beca0f0761b`, and verifies the Butano revision. Use that environment for reproducible builds.

## Building from source

From the repository root, with devkitARM installed and configured:

```sh
git clone --depth 1 --branch 21.10.1 https://github.com/GValiente/butano.git .work/butano
test "$(git -C .work/butano rev-parse HEAD)" = 67afc034335e2aa873091c6da20d9568984b8d0b
python3 scripts/compile_guide.py
make -C gba -j2
```

The ROM is generated at `gba/MinPoke.gba`. Open it in mGBA or copy it to a handheld's existing GBA library.

## Data compilation

The default compiler command builds all eleven original English editions across Generations I–III. Pass `--pack PATH` to build a specific pack, or repeat it to compile several packs into one ROM. The first path sets the initial game.

Edition-specific data sources, audits and known limitations:

- [Generation I](docs/GEN1.md)
- [Generation II](docs/GEN2.md)
- [Generation III](docs/FIRERED-DATA.md)
- [TM, HM and move tutor sources](docs/MOVE-SOURCES.md)

## Architecture and project structure

| Path | Purpose |
| --- | --- |
| `gba/` | Active C++ GBA runtime, rendering, navigation and build |
| `data/` | Guide data packs |
| `scripts/` | Python compilation, import, audit, test and packaging tools |
| `tests/` | Test tooling, including desktop mGBA smoke checks |
| `docs/` | Product, architecture, coverage, testing and release documentation |
| `.github/workflows/` | Automated builds and checks |
| `src/`, `pak/` | Legacy Rust/SDL and MinUI PAK implementation |

See [product direction](docs/PRODUCT.md) and [architecture](docs/ARCHITECTURE.md) for details.

## Testing

Run the host test suite from the repository root:

```sh
python3 scripts/test_guide.py
```

Use the [testing guide](docs/TESTING.md) for edition-specific audits, mGBA smoke tests, hardware checks, and known verification limits. The desktop and handheld checks serve different purposes; do not treat emulator results as proof of physical-device compatibility.

## Release process

The [GBA feedback workflow](https://github.com/AlecBytes/MinPoke/actions/workflows/gba.yml) produces review artifacts for the revision under test. Follow the [release candidate instructions](docs/RELEASE.md), [regression results](docs/RELEASE-TESTS.md) and [release screenshots](docs/RELEASE-SCREENSHOTS.md) before publishing an approved candidate.

## Data sources, licensing and attribution

MinPoke is licensed under [GPLv3](LICENSE). See [references and notices](docs/REFERENCES.md) for upstream sources, dependencies, and applicable notices. MinPoke is an independent project; Pokémon names identify the original games and reference entries.

## Legacy implementation

The base data and Python importer carry forward PR #15 at `0853dbbce5c287a67c085734e60840039c9b2039`. The Rust, SDL and MinUI PAK files are legacy and are not required to build the standalone GBA ROM. See [historical build notes](docs/MINUI-DEVELOPMENT.md).

## Contributing

Review the [open issues](https://github.com/AlecBytes/MinPoke/issues) and [coding agent instructions](AGENTS.md) before changing the project. Keep changes focused, preserve edition-specific facts and data provenance, and report actual test results and any outstanding checks in the pull request.
