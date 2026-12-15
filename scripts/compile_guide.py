"""Compile a versioned guide pack into immutable C++ cartridge tables."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PACKS = [ROOT / "data" / name for name in (
    "firered", "leafgreen", "ruby", "sapphire", "emerald",
    "gold", "silver", "crystal", "red", "blue", "yellow",
)]
METHODS = ("level-up", "tm", "hm", "tutor", "egg")
HM_OFFSET = 100
CATEGORIES = ("status", "physical", "special", "varies", "unknown")
VALUES = ("missing", "numeric", "inapplicable", "variable", "fixed_damage", "never_miss", "one_hit_ko", "no_standard_roll")
SOURCE_KINDS = ("gym", "found", "hidden", "gift", "shop", "coins", "tutor", "pickup", "prize", "trade")
CURRENCIES = (None, "money", "coins", "bp")
REPEATS = ("unknown", "once", "repeatable", "weekly")
SOURCE_ROWS = 6  # The move page shows every source above the selected details.
GLYPHS = {"♀": 127, "♂": 128, "é": 129, "’": 39, "–": 45, "—": 45}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(directory, name, default=None):
    path = directory / (name + ".json")
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def encoding(label):
    out = []
    for char in label:
        code = GLYPHS.get(char, ord(char))
        require(32 <= code <= 129, f"Unsupported UI character {char!r} in {label!r}")
        out.append(code)
    return bytes(out)


def index(rows):
    result = {row["id"]: i for i, row in enumerate(rows)}
    require(len(result) == len(rows), "Duplicate pack-local IDs")
    return result


def bounded(number, low, high):
    require(type(number) is int and low <= number <= high, f"Out of bounds: {number}")
    return number


def add_range(table, records):
    begin = len(table)
    table.extend(records)
    bounded(len(table), 0, 65534)
    return [begin, len(table) - begin]


def wrapped_lines(label, width=28):
    """Count lines with the same word wrapping as the cartridge."""
    count = 0
    while label:
        size = len(label)
        if size > width:
            size = label.rfind(" ", 17, width + 1)
            size = width if size < 0 else size
        label = label[size:].removeprefix(" ")
        count += 1
    return count


def evolution_label(condition):
    kind = condition["kind"]
    label = {
        "level": lambda: f'Level {bounded(condition["level"], 1, 100)}',
        "item": lambda: condition["item"],
        "trade": lambda: "Trade" + (" with " + condition["held_item"] if condition.get("held_item") else ""),
        "friendship": lambda: f'Friendship {bounded(condition["minimum"], 1, 255)}',
        "beauty": lambda: f'Beauty {bounded(condition["minimum"], 1, 255)}',
        "other": lambda: condition["label"],
        "unknown": lambda: "Method unknown",
    }[kind]()
    return label, condition.get("extra", "")


def compile_pack(directory):
    manifest = load(directory, "manifest")
    require(manifest["schema_version"] in (1, 2), "Unsupported pack version")
    catalog = load(directory, "pokemon")
    details = load(directory, "details", {})
    extra = load(directory, "guide", {})
    acquisition = load(directory, "sources")
    require("details" not in manifest["sections"] or details, "Missing declared detail section")
    require(not extra or extra["schema_version"] == 1, "Unsupported guide supplement version")
    require(acquisition is None or acquisition["schema_version"] == 1, "Unsupported source table version")
    species = catalog["species"]
    species_id = index(species)
    require(0 < len(species) <= 512, "Species count outside UI capacity")
    all_types = catalog["types"]
    index(all_types)
    type_rows = [row for row in all_types if row["id"] != "unknown"]
    type_id = index(type_rows)
    require(0 < len(type_rows) <= 24, "Type count outside UI capacity")

    strings = bytearray(b"\0")
    offsets = {b"": 0}
    def text(label):
        string = encoding(label)
        if string not in offsets:
            offsets[string] = len(strings)
            strings.extend(string + b"\0")
            bounded(len(strings), 1, 65534)
        return offsets[string]

    game_id = manifest["id"]
    require(re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", game_id), "Invalid game ID")
    game_label = manifest.get("label", manifest["name"])
    generation = bounded(manifest.get("generation", 0), 0, 9)
    stat_layout = {"split-special": "split_special", "single-special": "single_special"}
    move_split = {"unspecified": "unspecified", "type": "by_type", "move": "by_move"}
    layout = stat_layout[manifest.get("stat_layout", "split-special")]
    split = move_split[manifest.get("move_split", "unspecified")]
    require(game_label.strip(), "Empty game label")
    require("label" not in manifest or len(game_label) <= 27, "Game label exceeds the GBA banner")
    # Keep existing long names usable when a legacy pack has no short label.
    banner_label = game_label if len(game_label) <= 27 else game_label[:26] + "~"
    learn_groups = extra.get("learn_groups", ["level", "machines", "tutor", "egg"])
    require(learn_groups in (["level", "machines"], ["level", "machines", "tutor", "egg"]),
            "Unsupported learn groups")
    game = [text(game_id), text(banner_label), text(manifest["game_version"]),
            text(manifest["language"]), text(manifest["data_revision"]), generation,
            f"StatLayout::{layout}", f"MoveSplit::{split}", text(extra.get("tutor_note", "")), len(learn_groups) + 1,
            "false" if acquisition is None else "true"]
    types = [text(row["name"]) for row in type_rows]
    matrix = extra.get("matrix", {})
    if matrix:
        require(set(matrix) == set(type_id) and all(set(row) == set(type_id) for row in matrix.values()),
                "Type chart must cover all active types")
    chart = [[matrix[a][b] for b in type_id] for a in type_id] if matrix else []
    require(all(value in (0, 1, 2, 4) for row in chart for value in row), "Invalid multiplier")

    dex_entries, dexes = [], []
    numbers = [0] * len(species)
    catalog_dex = max(catalog["dexes"], key=lambda dex: (len(dex["entries"]), dex["id"] == "national"))
    index(catalog["dexes"])
    for dex in catalog["dexes"]:
        entries = [(species_id[row["species"]], bounded(row["number"], 1, 999))
                   for row in dex["entries"]]
        require(len(entries) == len(set(a for a, _ in entries)) == len(set(b for _, b in entries)),
                "Duplicate dex ID or number")
        entries.sort(key=lambda entry: entry[1])
        dexes.append([text(dex["name"]), add_range(dex_entries, entries)])
        for key, number in entries:
            if dex is catalog_dex or not numbers[key]:
                numbers[key] = number
    require(all(numbers) and 0 < len(dexes) <= 8, "Dex entries must cover all species")

    moves = details.get("moves", {})
    move_ids = {key: i for i, key in enumerate(moves)}
    require(len(moves) <= 512, "Move count outside UI capacity")
    raw_details = details.get("species", {})
    raw_methods = extra.get("learn_methods", {})
    metadata = extra.get("move_metadata", {})
    require(set(raw_details) <= set(species_id) and set(raw_methods) <= set(species_id)
            and set(metadata) <= set(move_ids), "Unexpected detail ID")
    learns_by_species = defaultdict(list)
    learns_by_move = defaultdict(dict)
    machine_by_move = {}
    move_by_machine = {}
    for key in species_id:
        level_up = raw_details.get(key, {}).get("level_up") or []
        rows = [(row["move_id"], "level-up", bounded(row["level"], 1, 100)) for row in level_up]
        require([r[2] for r in rows] == sorted(r[2] for r in rows), f"Unsorted level-up rows: {key}")
        rows += sorted(raw_methods.get(key, []), key=lambda row: (METHODS.index(row[1]), row[2]))
        require(len(rows) == len({tuple(row) for row in rows}), f"Duplicate learn entries: {key}")
        bounded(len(rows), 0, 512)
        for move, method, value in rows:
            method_id = METHODS.index(method)
            require(method_id <= 2 or method in learn_groups, "Learn method unavailable in this pack")
            if method in ("tm", "hm"):
                value = bounded(value, 1, 50 if method == "tm" else 8)
                machine = value + (HM_OFFSET if method == "hm" else 0)
                require(machine_by_move.setdefault(move, machine) == machine,
                        f"Conflicting machine numbers for {move}")
                require(move_by_machine.setdefault(machine, move) == move,
                        f"Conflicting moves for machine {machine}")
            elif method_id:
                bounded(value, 0, 0)
            sid, mid = species_id[key], move_ids[move]
            learns_by_species[sid].append([mid, method_id, value])
            reverse = learns_by_move[mid]
            reverse[sid] = reverse.get(sid, 0) | (1 << method_id)

    raw_sources = acquisition["sources"] if acquisition else {}
    no_source = acquisition["unavailable"] if acquisition else {}
    area_ids = index(extra.get("areas", []))
    require(set(raw_sources) | set(no_source) <= set(move_ids), "Unknown move in source table")
    require(not set(raw_sources) & set(no_source), "Unavailable move has sources")

    def source_row(key, row):
        kind, currency = SOURCE_KINDS.index(row["kind"]), CURRENCIES.index(row["currency"])
        require(0 < len(row["place"]) <= 28, f"Source place must fit one line: {key}")
        require(wrapped_lines(row["detail"]) <= 3, f"Source detail exceeds three lines: {key}")
        cost = bounded(row["cost"], 0, 9999)
        require(bool(cost) == bool(currency), f"Cost and currency disagree: {key}")
        require(row["kind"] not in ("shop", "coins") or cost, f"Missing price: {key}")
        area = 65535 if row["area"] is None else area_ids[row["area"]]
        return [text(row["place"]), text(row["detail"]), area, cost, kind, currency, REPEATS.index(row["repeat"])]

    learners, move_rows, sources = [], [], []
    for key, move in moves.items():
        move_type = move.get("type_id")
        require(move_type in type_id or move_type in ("unknown", None), f"Unknown move type: {move_type}")
        pp = bounded(move.get("pp") or 0, 0, 64)
        power = bounded(move.get("power") or 0, 0, 255)
        accuracy = bounded(move.get("accuracy") or 0, 0, 100)
        category, power_kind, accuracy_kind = metadata.get(
            key, ["unknown", "numeric" if power else "missing", "numeric" if accuracy else "missing"],
        )
        require(power_kind != "numeric" or power, f"Missing power for {key}")
        require(accuracy_kind != "numeric" or accuracy, f"Missing accuracy for {key}")
        reverse = sorted(learns_by_move[move_ids[key]].items(), key=lambda item: numbers[item[0]])
        records = raw_sources.get(key, [])
        kinds = {row["kind"] == "tutor" for row in records}
        taught = any(methods & (1 << METHODS.index("tutor")) for _, methods in reverse)
        bounded(len(records), 1 if key in raw_sources else 0, SOURCE_ROWS)
        if acquisition and key not in no_source:
            require(kinds == {tutor for tutor, present in ((False, key in machine_by_move), (True, taught)) if present},
                    f"Source coverage differs from compatibility: {key}")
        require(key not in no_source or 0 < len(no_source[key]) and wrapped_lines(no_source[key]) <= 3
                and key in machine_by_move, f"Invalid unavailable machine: {key}")
        move_rows.append([text(move["name"]), type_id.get(move_type, 255),
                          CATEGORIES.index(category), pp, power, accuracy, VALUES.index(power_kind),
                          VALUES.index(accuracy_kind), machine_by_move.get(key, 0),
                          add_range(learners, reverse),
                          add_range(sources, [source_row(key, row) for row in records]),
                          text(no_source.get(key, ""))])

    neighbors = defaultdict(set)
    by_species = defaultdict(list)
    seen_edges = set()
    for row in details.get("evolutions", []):
        first, second = (species_id[row[k]] for k in ("from", "to"))
        require(first != second and (first, second) not in seen_edges, "Invalid evolution link")
        seen_edges.add((first, second))
        rule = row["availability"]
        require(rule["kind"] in ("available", "restricted", "unavailable", "unknown"),
                "Unexpected availability kind")
        availability = (rule["reason"] if rule["kind"] in ("restricted", "unavailable")
                        else "Availability unknown" if rule["kind"] == "unknown" else "")
        if rule["kind"] == "unavailable":
            availability = "Unavailable: " + availability
        method, extra_condition = map(text, evolution_label(row["condition"]))
        for source, target, incoming in ((first, second, 0), (second, first, 1)):
            neighbors[source].add(target)
            by_species[source].append([target, method, extra_condition, text(availability), incoming])

    areas, methods, encounters = [], [], []
    areas_raw = extra.get("areas", [])
    index(areas_raw)
    require(len(areas_raw) <= 512, "Area count outside UI capacity")
    encounter_lookup = defaultdict(list)
    for area in areas_raw:
        area_id = len(areas)
        method_begin = len(methods)
        for name, entries in area["methods"].items():
            encounter_begin = len(encounters)
            method_id = len(methods)
            for key, low, high, chance, condition in entries:
                sid = species_id[key]
                bounded(high, bounded(low, 0, 100), 100)
                bounded(chance, 0, 100)
                encounter_lookup[sid].append(len(encounters))
                encounters.append([sid, area_id, method_id, text(condition), low, high, chance])
            require(encounter_begin < len(encounters), "Empty encounter method")
            methods.append([text(name), [encounter_begin, len(encounters) - encounter_begin]])
        areas.append([text(area["name"]), text(area.get("parent", "")), text(area.get("access", "")),
                      [method_begin, len(methods) - method_begin]])
    bounded(len(encounters), 0, 65534)
    bounded(len(methods), 0, 65534)

    evolutions, families, learns, species_rows, species_encounters = [], [], [], [], []
    for sid, row in enumerate(species):
        data = raw_details.get(row["id"], {})
        type_keys = row["types"]
        require(1 <= len(type_keys) <= 2 and len(type_keys) == len(set(type_keys)), "Invalid species types")
        type_slots = [type_id[key] for key in type_keys]
        stats = data.get("stats")
        stat_count = 5 if layout == "single_special" else 6
        require(stats is None or (len(stats) == stat_count and all(bounded(stat, 1, 255) for stat in stats)),
                "Invalid base stats")
        if stats and stat_count == 5:
            stats = [*stats[:4], 0, stats[4]]
        note = data.get("level_up_unavailable") or ("Level-up data unavailable" if data.get("level_up") is None else "")
        family = {sid}
        pending = [sid]
        while pending:
            for other in neighbors[pending.pop()] - family:
                family.add(other)
                pending.append(other)
        species_rows.append([
            text(row["name"]), text(data.get("form", "")), text(note),
            (type_slots + [255])[:2], stats or [0] * 6,
            add_range(learns, learns_by_species[sid]), add_range(evolutions, by_species[sid]),
            add_range(families, sorted(family, key=lambda member: numbers[member])),
            add_range(species_encounters, encounter_lookup[sid]),
        ])

    unavailable = extra.get("unavailable", {})
    require(set(unavailable) <= set(species_id), "Unknown unavailable species")
    require(not any(encounter_lookup[species_id[key]] for key in unavailable), "Availability contradicts known locations")
    move_names = [row["name"].casefold() for row in moves.values()]
    tables = [
        ("Species", "species", species_rows), ("Move", "moves", move_rows),
        ("Learn", "learns", learns), ("Learner", "learners", learners),
        ("Source", "sources", sources),
        ("Evolution", "evolutions", evolutions), ("Id", "families", families),
        ("Id", "species_encounters", species_encounters),
        ("Id", "species_az", sorted(range(len(species)), key=lambda i: (species[i]["name"].casefold(), numbers[i]))),
        ("Id", "moves_az", sorted(range(len(moves)), key=move_names.__getitem__)),
        ("Id", "tm_moves", [move_ids[move_by_machine[code]] for code in sorted(move_by_machine) if code < HM_OFFSET]),
        ("Id", "hm_moves", [move_ids[move_by_machine[code]] for code in sorted(move_by_machine) if code > HM_OFFSET]),
        ("Text", "types", types), ("Dex", "dexes", dexes),
        ("DexEntry", "dex_entries", dex_entries), ("Id", "numbers", numbers),
        ("Area", "areas", areas), ("AreaMethod", "methods", methods),
        ("Encounter", "encounters", encounters),
        ("Text", "unavailable", [text(unavailable.get(row["id"], "")) for row in species]),
    ]
    return strings, game, chart, tables


def initializer(row):
    if isinstance(row, (tuple, list)):
        return "{" + ", ".join(map(initializer, row)) + "}"
    return str(row)


def pack_source(namespace, compiled):
    strings, game, chart, tables = compiled
    lines = [f"namespace {namespace} {{", "inline constexpr char strings[] ="]
    for i in range(0, len(strings), 64):
        lines.append('    "' + "".join(f"\\{b:03o}" for b in strings[i:i + 64]) + '"')
    lines[-1] += ";"
    if chart:
        lines += ["inline constexpr std::uint8_t effectiveness[] = {",
                  *("    " + ", ".join(map(str, row)) + "," for row in chart), "};"]
    else:
        lines.append("inline constexpr const std::uint8_t* effectiveness = nullptr;")
    for kind, name, rows in tables:
        if rows:
            lines += [f"inline constexpr {kind} {name}[] = {{",
                      *("    " + initializer(row) + "," for row in rows), "};"]
    lines += ["inline constexpr Pack pack = {", f"    strings, {initializer(game)},"]
    for _, name, rows in tables:
        lines.append(f"    {{{name if rows else 'nullptr'}, {len(rows)}}},")
        if name == "types":
            lines.append("    effectiveness,")
    lines += ["};", "}"]
    print(f"Compiled {namespace}:", ", ".join(f"{name}={len(rows)}" for _, name, rows in tables),
          f"strings={len(strings)} bytes")
    return lines


def write_registry(directories, output):
    require(bool(directories), "At least one pack is required")
    entries = []
    seen = set()
    for directory in directories:
        compiled = compile_pack(directory)
        strings, game, _, _ = compiled
        game_id = strings[game[0]:strings.index(0, game[0])].decode("ascii")
        require(game_id not in seen, f"Duplicate game ID: {game_id}")
        seen.add(game_id)
        entries.append((game[5], "game_" + game_id.replace("-", "_"), compiled))
    default_namespace = entries[0][1]
    entries.sort(key=lambda entry: entry[0])
    default_game = next(i for i, (_, namespace, _) in enumerate(entries) if namespace == default_namespace)
    lines = ["// Generated by scripts/compile_guide.py.", "#pragma once",
             '#include "guide_data.hpp"', "namespace guide::compiled {"]
    for _, namespace, compiled in entries:
        lines.extend(pack_source(namespace, compiled))
    lines += ["inline constexpr const Pack* registry[] = {",
              *(f"    &{namespace}::pack," for _, namespace, _ in entries), "};",
              f"inline constexpr Table<const Pack*> packs = {{registry, {len(entries)}}};",
              f"inline constexpr int default_game = {default_game};",
              "inline constexpr const Pack& pack = *registry[default_game];", "}"]
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")


def write_pack(directory, output):
    write_registry([directory], output)


def write_font(output):
    # Reuse the project's original font across both runtimes.
    source = (ROOT / "src/frame.rs").read_text(encoding="utf-8")
    rows = {ord(char): [int(part.strip()) for part in bits.split(",")]
            for char, bits in re.findall(r"'([^'])'(?: \| '[^']+')? => \[([0-9, ]+)\]", source)
            if len(bits.split(",")) == 7}
    rows[39] = [4, 4, 8, 0, 0, 0, 0]
    rows[32] = [0] * 7
    for char, code in GLYPHS.items():
        if ord(char) in rows and code >= 127:
            rows[code] = rows[ord(char)]
    rows.update({
        ord("?"): [14, 17, 1, 6, 4, 0, 4],
        ord("!"): [4, 4, 4, 4, 4, 0, 4],
        ord("("): [2, 4, 8, 8, 8, 4, 2], ord(")"): [8, 4, 2, 2, 2, 4, 8],
        ord("["): [14, 8, 8, 8, 8, 8, 14], ord("]"): [14, 2, 2, 2, 2, 2, 14],
        ord("&"): [12, 18, 20, 8, 21, 18, 13], ord("_"): [0, 0, 0, 0, 0, 0, 31],
        ord("\""): [10, 10, 0, 0, 0, 0, 0], ord("*"): [0, 21, 14, 31, 14, 21, 0],
        ord("|"): [4, 4, 4, 4, 4, 4, 4], ord("~"): [0, 0, 9, 22, 0, 0, 0],
    })
    output.parent.mkdir(parents=True, exist_ok=True)
    glyphs = "\n".join("    " + initializer(rows.get(code, rows[ord("?")])) + ","
                       for code in range(32, 130))
    output.write_text("#pragma once\ninline constexpr unsigned char glyphs[][7] = {\n"
                      + glyphs + "\n};\n", encoding="ascii", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack", type=Path, action="append", help="Pack directory. Repeat to build a registry.")
    parser.add_argument("--output", type=Path, default=ROOT / "gba/generated")
    args = parser.parse_args()
    write_registry(args.pack or DEFAULT_PACKS, args.output / "compiled_pack.hpp")
    write_font(args.output / "font.hpp")


if __name__ == "__main__":
    main()
