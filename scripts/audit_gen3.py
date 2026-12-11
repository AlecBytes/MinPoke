"""Compare pinned PokéAPI and independent catalog and encounter facts across Gen III."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re

from gen3_encounters import encounter_signature, reference_wild
from import_firered import dex_entries, digest
from import_firered_guide import ROOT, WILD, read_csv, read_json
from verify_firered_details import identifier

WILD_PATH = "src/data/wild_encounters.json"


def check_hoenn_dex(source, references, species, pins):
    actual = [(number, species[key]) for number, key in
              dex_entries(lambda table: read_csv(source, table), "hoenn", 202)]
    for edition in ("ruby", "emerald"):
        config = pins[edition]
        path = references[config["repo"]] / config["dex_file"]
        if digest(path) != config["dex_sha256"]:
            raise ValueError(f"Checksum mismatch: {path}")
        content = path.read_text(encoding="utf-8")
        if edition == "ruby":
            matches = re.findall(r"^#define HOENN_DEX_(\w+) (\d+)$", content, re.M)
            expected = sorted((int(number), identifier(name)) for name, number in matches
                              if 1 <= int(number) <= 202)
        else:
            region = content.split("HOENN_DEX_NONE,", 1)[1].split("HOENN_DEX_DEOXYS,", 1)[0]
            expected = list(enumerate(map(identifier, re.findall(r"HOENN_DEX_(\w+),", region)), 1))
            expected.append((202, "deoxys"))
        if actual != expected:
            raise ValueError(f"Hoenn Dex differs from {edition} reference")
    print("Hoenn Dex: all 202 slots match Ruby/Sapphire and Emerald")


def audit(source, extra, references):
    pins = read_json(ROOT / "scripts/firered-guide-inputs.json")
    for name, expected in pins.items():
        if digest(extra / name) != expected:
            raise ValueError(f"Checksum mismatch: {extra / name}")
    pins = read_json(ROOT / "scripts/firered-inputs.json")
    for name in ("pokemon.csv", "pokemon_species.csv", "pokedexes.csv", "pokemon_dex_numbers.csv"):
        if digest(source / name) != pins[name]:
            raise ValueError(f"Checksum mismatch: {source / name}")
    species = {row["id"]: row["identifier"] for row in read_csv(source, "pokemon_species")}
    editions = read_json(ROOT / "scripts/gen3-reference.json")
    check_hoenn_dex(source, references, species, editions)
    pokemon = {row["id"]: species[row["species_id"]] for row in read_csv(source, "pokemon")}
    methods = {row["id"]: row["identifier"] for row in read_csv(extra, "encounter_methods")}
    slots = {row["id"]: (methods[row["encounter_method_id"]], int(row["rarity"]))
             for row in read_csv(extra, "encounter_slots")}
    versions = {row["identifier"]: row["id"] for row in read_csv(extra, "versions")}
    version_ids = {versions[edition] for edition in editions}
    conditional = {row["encounter_id"] for row in read_csv(extra, "encounter_condition_value_map")}
    areas = {row["id"]: row["identifier"] for row in read_csv(extra, "location_areas")}
    csv_wild = defaultdict(Counter)
    conditional_tables = set()
    for row in read_csv(extra, "encounters"):
        version = row["version_id"]
        if version not in version_ids:
            continue
        method, rate = slots[row["encounter_slot_id"]]
        if method in WILD:
            table = version, row["location_area_id"], method
            if row["id"] in conditional:
                conditional_tables.add(table)
            csv_wild[table][(pokemon[row["pokemon_id"]], int(row["min_level"]), int(row["max_level"]))] += rate

    result = {}
    for edition, config in editions.items():
        path = references[config["repo"]] / WILD_PATH
        if digest(path) != config["sha256"]:
            raise ValueError(f"Checksum mismatch: {path}")
        independent = reference_wild(path, config["suffix"])
        if not independent:
            raise ValueError(f"No encounter tables found for {edition}")
        signatures = {method: set(tables.values()) for method, tables in independent.items()}
        counts = Counter()
        for key, rows in csv_wild.items():
            version, area, method = key
            if versions[edition] != version:
                continue
            if key in conditional_tables:
                counts["conditional CSV tables"] += 1
            elif sum(rows.values()) != 100:
                counts["CSV tables with non-100 weight"] += 1
            elif encounter_signature(rows) in signatures.get(method, ()):
                counts["CSV tables matching a reference signature"] += 1
            else:
                counts["CSV tables with unmatched signatures"] += 1
                print(f"{edition}: unmatched CSV area {area} ({areas[area] or 'main area'}, {method})")
        counts["reference map/method tables"] = sum(map(len, independent.values()))
        result[edition] = dict(counts)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "extra", "pokefirered", "pokeruby", "pokeemerald"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    references = {name: getattr(args, name) for name in ("pokefirered", "pokeruby", "pokeemerald")}
    for edition, counts in audit(args.source, args.extra, references).items():
        print(edition, counts)


if __name__ == "__main__":
    main()
