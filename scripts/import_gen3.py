"""Build the additional English Generation III packs from pinned factual inputs."""

import argparse
from pathlib import Path
import re

from import_firered import ROOT, digest, generate, write_json
from import_firered_guide import (chart, encounter_areas, independent_methods, learn_methods,
                                 move_metadata, read_csv, read_json)
from verify_firered_details import DEOXYS_STATS, NO_ACCURACY_ROLL, STAT_NAMES, expected_evolutions, identifier

POKEMON = "src/data/pokemon/"
EDITION = {
    "leafgreen": ("LeafGreen", "kanto", "firered-leafgreen", "FireRed/LeafGreen", "Defense"),
    "ruby": ("Ruby", "hoenn", "ruby-sapphire", "Ruby/Sapphire", "Normal"),
    "sapphire": ("Sapphire", "hoenn", "ruby-sapphire", "Ruby/Sapphire", "Normal"),
    "emerald": ("Emerald", "hoenn", "emerald", "Emerald", "Speed"),
}


def verify_inputs(directory, pins):
    for name, expected in pins.items():
        path = directory / name
        if digest(path) != expected:
            raise ValueError(f"Checksum mismatch: {path}")


def assignment_blocks(source, prefix):
    return dict(re.findall(rf"\[{prefix}_(\w+)\]\s*=\s*\{{[ \t]*\n(.*?)^    \}},?[ \t]*$", source, re.S | re.M))


def reference_facts(edition, read, source, species, region):
    repo = {"ruby": "pokeruby", "sapphire": "pokeruby", "leafgreen": "pokefirered", "emerald": "pokeemerald"}[edition]
    rs = repo == "pokeruby"
    species_constants = {name: int(value) for name, value in re.findall(
        r"^#define SPECIES_(\w+)\s+(\d+)\s*$", read("include/constants/species.h"), re.M)}
    move_ids = {row["id"]: row["identifier"] for row in read_csv(source, "moves")}
    moves = {name: move_ids[value] for name, value in re.findall(
        r"^#define MOVE_(\w+)\s+(\d+)\s*$", read("include/constants/moves.h"), re.M)
              if value != "0" and 1 <= int(value) <= 354}
    stats = assignment_blocks(read(POKEMON + ("base_stats.h" if rs else "species_info.h")), "SPECIES")
    raw_pointers = read(POKEMON + "level_up_learnset_pointers.h")
    if rs:
        ordered = re.findall(r"^    (\w+LevelUpLearnset),?[ \t]*$", raw_pointers, re.M)
        pointers = {key: ordered[value] for key, value in species_constants.items() if value < len(ordered)}
    else:
        pointers = dict(re.findall(r"\[SPECIES_(\w+)\]\s*=\s*(\w+)", raw_pointers))
    learn_raw = read(POKEMON + "level_up_learnsets.h")
    if edition == "leafgreen":
        learn_raw = re.sub(r"#if defined\(FIRERED\).*?#elif defined\(LEAFGREEN\)(.*?)#endif",
                           r"\1", learn_raw, flags=re.S)
    learnsets = dict(re.findall(r"const u16 (\w+)\[\]\s*=\s*\{(.*?)\};", learn_raw, re.S))
    facts = {"stats": {}, "types": {}, "moves": {}, "learnsets": {},
             "evolutions": expected_evolutions(read(POKEMON + "evolution.h"), species, region=region)}
    for key in species:
        constant = key.upper().replace("-", "_")
        block = stats[constant]
        type_match = re.search(r"\.types\s*=\s*\{\s*TYPE_(\w+),\s*TYPE_(\w+)\s*\}", block)
        if type_match:
            types = type_match.groups()
        else:
            types = tuple(re.search(rf"\.type{i}\s*=\s*TYPE_(\w+)", block)[1] for i in (1, 2))
        facts["types"][key] = list(dict.fromkeys(map(identifier, types)))
        if key == "deoxys" and not rs:
            text = read("src/pokemon.c")
            if edition == "leafgreen":
                text = text.split("// Defense forme", 1)[1]
            block = text.split("sDeoxysBaseStats[]", 1)[1].split("};", 1)[0]
            facts["stats"][key] = [int(re.search(rf"\[STAT_{stat}\]\s*=\s*(\d+)", block)[1])
                                   for stat in DEOXYS_STATS]
        else:
            facts["stats"][key] = [int(re.search(rf"\.base{stat}\s*=\s*(\d+)", block)[1])
                                   for stat in STAT_NAMES]
        facts["learnsets"][key] = [[int(level), moves[move]] for level, move in re.findall(
            r"LEVEL_UP_MOVE\(\s*(\d+),\s*MOVE_(\w+)\)", learnsets[pointers[constant]])]

    move_data = "src/data/battle_moves." + ("c" if rs else "h")
    move_names = "src/data/text/move_names" + ("_en" if rs else "") + ".h"
    names = dict(re.findall(r'\[MOVE_(\w+)\]\s*=\s*_\("([^"]+)"\)', read(move_names)))
    blocks = assignment_blocks(read(move_data), "MOVE")
    english = {move_ids[row["move_id"]]: row["name"] for row in read_csv(source, "move_names")
               if row["local_language_id"] == "9"}
    for constant, key in moves.items():
        block = blocks[constant]
        values = {field: int(re.search(rf"\.{field}\s*=\s*(\d+)", block)[1])
                  for field in ("power", "accuracy", "pp")}
        move_type = identifier(re.search(r"\.type\s*=\s*TYPE_(\w+)", block)[1])
        name = names[constant]
        normalize = lambda label: re.sub(r"\W", "", label).lower()
        if normalize(english[key]) == normalize(name):
            name = english[key]
        else:
            name = name.title()
        facts["moves"][key] = {
            "name": name,
            "type_id": None if key == "hidden-power" else "unknown" if move_type in {"mystery", "unknown"} else move_type,
            "power": values["power"] if values["power"] > 1 and key != "spit-up" else None,
            "accuracy": None if key in NO_ACCURACY_ROLL else values["accuracy"] or None,
            "pp": values["pp"],
        }
    if len(facts["moves"]) != 354 or len(facts["evolutions"]) != 184:
        raise ValueError(f"Unexpected reference coverage for {edition}: "
                         f"{len(facts['moves'])} moves, {len(facts['evolutions'])} evolution edges")
    return facts


def guide_supplement(edition, version_group, rows, root, catalog, moves):
    species = {entry["id"]: entry for entry in catalog["species"]}
    group, = (row["id"] for row in rows("version_groups") if row["identifier"] == version_group)
    move_ids = {row["id"]: row["identifier"] for row in rows("moves")}
    machines = {move_ids[row["move_id"]]: int(row["machine_number"]) for row in rows("machines")
                if row["version_group_id"] == group}
    if len(machines) != 58 or set(machines.values()) != set(range(1, 51)) | set(range(101, 109)):
        raise ValueError(f"Unexpected machine numbering for {edition}")
    ruby = edition in {"ruby", "sapphire"}
    if edition == "emerald":
        table = (root / "include/constants/tms_hms.h").read_text(encoding="utf-8")
        tm_table, hm_table = table.split("#define FOREACH_HM", 1)
        ref_machines = {}
        for block, start in ((tm_table, 1), (hm_table, 101)):
            entries = re.findall(r"^    F\((\w+)\)", block, re.M)
            ref_machines.update((identifier(move), number) for number, move in enumerate(entries, start))
        if ref_machines != machines:
            raise ValueError("Emerald's machine order differs from the CSV")
    if edition == "leafgreen":
        # These compatibility tables and the Cape Brink tutor script are shared by the Kanto pair.
        compatibility = learn_methods(rows, species, moves, root, forme="defense")
    else:
        reference = independent_methods(root, ruby=ruby, emerald_machines=machines if edition == "emerald" else None)
        aliases = {"faint-attack": "feint-attack", "hi-jump-kick": "high-jump-kick",
                   "smelling-salt": "smelling-salts", "solarbeam": "solar-beam"}
        compatibility = {
            species_id: sorted({(aliases.get(move, move), method, number)
                                for move, method, number in reference[species_id]},
                               key=lambda entry: (entry[1], entry[2], moves[entry[0]]["name"]))
            for species_id in species if reference[species_id]
        }
    for entries in compatibility.values():
        for key, method, number in entries:
            if method in ("tm", "hm") and machines[key] != number + (100 if method == "hm" else 0):
                raise ValueError(f"Machine numbering mismatch: {edition} {method}{number} {key}")
    areas = encounter_areas(rows, species, root, edition)
    known = {entry[0] for area in areas for rows in area["methods"].values() for entry in rows}
    availability = {
        "leafgreen": {"ekans": "FireRed exclusive", "arbok": "FireRed line"},
        "ruby": {"lotad": "Trade from Sapphire or Emerald", "seviper": "Trade from Sapphire or Emerald",
                 "deoxys": "Trade from an event game"},
        "sapphire": {"seedot": "Trade from Ruby or Emerald", "zangoose": "Trade from Ruby",
                     "deoxys": "Trade from an event game"},
        "emerald": {"zangoose": "Trade from Ruby", "lunatone": "Trade from Sapphire",
                    "roselia": "Trade from Ruby or Sapphire",
                    "mew": "Old Sea Map was not distributed for English Emerald; event trade"},
    }[edition]
    if set(availability) & known:
        raise ValueError(f"Availability contradicts acquisition rows in {edition}: {set(availability) & known}")
    return {
        "schema_version": 1,
        "matrix": chart([row["id"] for row in catalog["types"] if row["id"] != "unknown"],
                        rows, root, ruby),
        "move_metadata": move_metadata(moves, rows, root, ruby),
        "learn_methods": compatibility,
        "areas": areas,
        "unavailable": availability,
    }


def import_edition(edition, source, extra, root, output):
    label, region, version_group, group_label, forme = EDITION[edition]
    pin = read_json(ROOT / "scripts/gen3-reference.json")[edition]
    reference_pins = read_json(ROOT / "scripts/gen3-import-inputs.json")[pin["repo"]]
    verify_inputs(root, reference_pins)
    species = {row["identifier"]: int(row["id"]) for row in read_csv(source, "pokemon_species")
               if 1 <= int(row["id"]) <= 386}

    def read(path):
        if path not in reference_pins:
            raise ValueError(f"Reference file is not locked: {path}")
        return (root / path).read_text(encoding="latin-1" if pin["repo"] == "pokeruby" else "utf-8")

    facts = reference_facts(edition, read, source, species, region)
    directory = output / edition
    generate(source, directory, edition=edition, label=label, region=region, version_group=version_group,
             group_label=group_label, forme=forme, facts=facts)
    catalog = read_json(directory / "pokemon.json")
    differences = {entry["id"]: entry["types"] for entry in catalog["species"]
                   if entry["types"] != facts["types"][entry["id"]]}
    if differences:
        raise ValueError(f"Historical typing mismatch in {edition}: {differences}")
    def rows(name):
        directory = extra if (extra / (name + ".csv")).exists() else source
        return read_csv(directory, name)

    moves = read_json(directory / "details.json")["moves"]
    supplement = guide_supplement(edition, version_group, rows, root, catalog, moves)
    write_json(directory / "guide.json", supplement)
    print(f"{label}: {len(species)} historical stat/type/level-up tables, "
          f"{len(facts['moves'])} moves, {len(facts['evolutions'])} evolution edges")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "extra", "pokefirered", "pokeruby", "pokeemerald", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--edition", choices=EDITION, action="append")
    args = parser.parse_args()
    verify_inputs(args.source, read_json(ROOT / "scripts/firered-inputs.json"))
    verify_inputs(args.extra, read_json(ROOT / "scripts/firered-guide-inputs.json"))
    pins = read_json(ROOT / "scripts/gen3-reference.json")
    for edition in args.edition or EDITION:
        import_edition(edition, args.source, args.extra, getattr(args, pins[edition]["repo"]), args.output)


if __name__ == "__main__":
    main()
