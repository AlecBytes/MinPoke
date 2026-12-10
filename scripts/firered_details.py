"""Build details from the pinned CSVs and independently checked FireRed facts."""

from collections import defaultdict
import csv
import json


def generate_details(source, species, pokemon_ids, type_ids, language, facts_path):
    def rows(table):
        with (source / f"{table}.csv").open(encoding="utf-8", newline="") as stream:
            yield from csv.DictReader(stream)

    facts = json.loads(facts_path.read_text(encoding="utf-8"))
    groups = {row["identifier"]: row for row in rows("version_groups")}
    group = groups["firered-leafgreen"]
    group_order = {row["id"]: int(row["order"]) for row in groups.values()}
    level_up = next(row["id"] for row in rows("pokemon_move_methods") if row["identifier"] == "level-up")
    names = {row["move_id"]: row["name"] for row in rows("move_names") if row["local_language_id"] == language}
    # Main-series FireRed move slots. PokéAPI also labels Orre's Shadow moves as Gen III.
    raw_moves = {row["id"]: row for row in rows("moves") if 1 <= int(row["id"]) <= 354}
    for row in sorted(rows("move_changelog"), key=lambda row: group_order[row["changed_in_version_group_id"]], reverse=True):
        move = raw_moves.get(row["move_id"])
        if move and group_order[row["changed_in_version_group_id"]] > int(group["order"]):
            for field in ("type_id", "power", "accuracy", "pp"):
                if row[field]:
                    move[field] = row[field]

    def positive(value):
        return int(value or 0) or None

    moves = {}
    for key, row in raw_moves.items():
        move_id = row["identifier"]
        moves[move_id] = {
            "name": names[key],
            "type_id": type_ids[row["type_id"]],
            "power": positive(row["power"]) if row["damage_class_id"] != "1" else None,
            "accuracy": positive(row["accuracy"]),
            "pp": positive(row["pp"]),
        }
        moves[move_id].update(facts["moves"].get(move_id, {}))

    stats = defaultdict(dict)
    for row in rows("pokemon_stats"):
        stats[row["pokemon_id"]][row["stat_id"]] = int(row["base_stat"])
    for row in sorted(rows("pokemon_stats_past"), key=lambda row: int(row["generation_id"]), reverse=True):
        if int(row["generation_id"]) >= 3:
            stats[row["pokemon_id"]][row["stat_id"]] = int(row["base_stat"])

    by_pokemon = {}
    for entry in species:
        key = entry["id"]
        pokemon = pokemon_ids[key]
        by_pokemon[pokemon] = (key, {
            "stats": [stats[pokemon][str(index)] for index in range(1, 7)],
        })
        if key == "deoxys":
            by_pokemon[pokemon][1]["form"] = "Attack Forme"

    learnsets = defaultdict(list)
    for row in rows("pokemon_moves"):
        pokemon = row["pokemon_id"]
        if pokemon in by_pokemon and row["version_group_id"] == group["id"] and row["pokemon_move_method_id"] == level_up:
            learnsets[pokemon].append((int(row["level"]), int(row["order"] or 0), int(row["move_id"])))

    records = {}
    for pokemon, (key, record) in by_pokemon.items():
        if key in facts["learnsets"]:
            pairs = facts["learnsets"][key]
        elif pokemon in learnsets:
            pairs = [(level, raw_moves[str(move)]["identifier"]) for level, _, move in sorted(learnsets[pokemon])]
        else:
            raise ValueError(f"No verified FireRed level-up records for {key}")
        record["level_up"] = [{"level": level, "move_id": move} for level, move in pairs]
        records[key] = record

    return {"species": records, "moves": moves, "evolutions": facts["evolutions"]}
