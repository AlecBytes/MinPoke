"""Generate the English FireRed pack from the pinned PokéAPI CSV inputs."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen
from firered_details import generate_details

ROOT = Path(__file__).resolve().parents[1]
REVISION = "5787c890a4d0650e4c624bf1d17e5e7286b4500c"
UPSTREAM = f"https://raw.githubusercontent.com/PokeAPI/pokeapi/{REVISION}"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.write_bytes((json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n").encode())


def dex_entries(rows, name, count):
    dex_id, = (row["id"] for row in rows("pokedexes") if row["identifier"] == name)
    entries = sorted(
        (int(row["pokedex_number"]), row["species_id"])
        for row in rows("pokemon_dex_numbers")
        if row["pokedex_id"] == dex_id and 1 <= int(row["pokedex_number"]) <= count
    )
    if [i for i, _ in entries] != list(range(1, count + 1)) or len({s for _, s in entries}) != count:
        raise ValueError(f"Unexpected {name} membership")
    return entries


def generate(source, output, *, edition="firered", label="FireRed", region="kanto",
             version_group="firered-leafgreen", group_label="FireRed/LeafGreen", forme="Attack", facts=None):
    if facts is None:
        if edition != "firered":
            raise ValueError(f"No independent facts provided for {edition}")
        facts = json.loads((ROOT / "scripts/firered-facts.json").read_text(encoding="utf-8"))

    def rows(table):
        with (source / f"{table}.csv").open(encoding="utf-8", newline="") as stream:
            return list(csv.DictReader(stream))

    language = next(row["id"] for row in rows("languages") if row["identifier"] == "en")
    by_dex = {name: dex_entries(rows, name, count) for name, count in [(region, {"kanto": 151, "hoenn": 202}[region]), ("national", 386)]}

    ids = {r["id"]: r["identifier"] for r in rows("pokemon_species")}
    names = {r["pokemon_species_id"]: r["name"] for r in rows("pokemon_species_names")
             if r["local_language_id"] == language}
    pokemon = rows("pokemon")
    defaults = {r["species_id"]: r["id"] for r in pokemon if r["is_default"] == "1"}
    edition_form = next(r for r in pokemon if r["identifier"] == "deoxys-" + forme.lower())
    defaults[edition_form["species_id"]] = edition_form["id"]
    type_ids = {r["id"]: r["identifier"] for r in rows("types")}
    type_names = {r["type_id"]: r["name"] for r in rows("type_names")
                  if r["local_language_id"] == language}

    # A historical entry describes the entire type set through its last generation.
    # The earliest cutoff >= III therefore takes precedence over the current set.
    typing = {}
    for table in ("pokemon_types", "pokemon_types_past"):
        for row in rows(table):
            cutoff = int(row.get("generation_id", 999))
            if cutoff >= 3:
                typing.setdefault(row["pokemon_id"], {}).setdefault(cutoff, []).append(
                    (int(row["slot"]), row["type_id"])
                )

    national = {species for _, species in by_dex["national"]}
    if not {species for _, species in by_dex[region]} <= national:
        raise ValueError(f"{region} contains a species outside the {label} National Dex")
    types_used = set()
    species = []
    for _, key in by_dex["national"]:
        history = typing[defaults[key]]
        types = [t for _, t in sorted(history[min(history)])]
        types_used.update(types)
        species.append({"id": ids[key], "name": names[key], "types": [type_ids[t] for t in types]})

    by_id = {s["id"]: s for s in species}
    checks = {
        "clefairy": ["normal"], "magnemite": ["electric", "steel"],
        "charizard": ["fire", "flying"], "gardevoir": ["psychic"],
    }
    for key, expected in checks.items():
        if by_id[key]["types"] != expected:
            raise ValueError(f"Generation III typing mismatch for {key}")
    if "fairy" in [type_ids[t] for t in types_used] or len(types_used) != 17:
        raise ValueError("Unexpected Generation III types")
    if (by_id["nidoran-f"]["name"], by_id["nidoran-m"]["name"]) != ("Nidoran♀", "Nidoran♂"):
        raise ValueError("Unexpected Nidoran display names")
    details = generate_details(source, species, {ids[key]: defaults[key] for _, key in by_dex["national"]},
                               type_ids, language, facts, version_group, forme)
    used_by_moves = {move["type_id"] for move in details["moves"].values()}
    types_used.update(key for key, value in type_ids.items() if value in used_by_moves)
    output.mkdir(parents=True, exist_ok=True)
    write_json(output / "manifest.json", {
        "schema_version": 2, "id": edition, "label": label, "generation": 3, "move_split": "type", "name": f"Pokémon {label}",
        "game_version": f"Original English {label} (Generation III; {group_label} version group)",
        "language": "en", "data_revision": "2", "sections": ["pokedex", "details"],
        "provenance": f"PokéAPI CSV {REVISION}; checked against original {label}; see POKEAPI-LICENSE.md",
    })
    write_json(output / "pokemon.json", {
        "types": [{"id": type_ids[t], "name": type_names[t]} for t in sorted(types_used, key=int)],
        "species": species,
        "dexes": [{"id": dex, "name": dex.title(), "entries": [
            {"species": ids[s], "number": num} for num, s in entries
        ]} for dex, entries in by_dex.items()],
    })
    (output / "POKEAPI-LICENSE.md").write_bytes((source / "LICENSE.md").read_bytes())
    write_json(output / "details.json", details)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path, help="Directory containing pinned CSVs and LICENSE.md")
    parser.add_argument("--fetch", action="store_true", help="Download missing pinned inputs to --source")
    parser.add_argument("--output", type=Path, default=ROOT / "data/firered")
    args = parser.parse_args()
    inputs = json.loads((ROOT / "scripts/firered-inputs.json").read_text(encoding="utf-8"))
    for name, expected in inputs.items():
        local = args.source / name
        if args.fetch and not local.is_file():
            local.parent.mkdir(parents=True, exist_ok=True)
            url = f"{UPSTREAM}/{name}" if name == "LICENSE.md" else f"{UPSTREAM}/data/v2/csv/{name}"
            with urlopen(url, timeout=60) as response:
                local.write_bytes(response.read())
        if not local.is_file() or digest(local) != expected:
            parser.error(f"Missing or mismatched pinned input {local}")
    generate(args.source, args.output)


if __name__ == "__main__":
    main()
