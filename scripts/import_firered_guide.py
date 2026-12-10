"""Regenerate the factual FireRed ROM supplement and audit it independently."""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re

from verify_firered_details import identifier
from gen3_encounters import encounter_signature, reference_wild

ROOT = Path(__file__).resolve().parents[1]
METHOD_NAMES = {
    "walk": "Land", "surf": "Surf", "old-rod": "Old Rod",
    "good-rod": "Good Rod", "super-rod": "Super Rod", "rock-smash": "Rock Smash",
    "gift": "Gift", "static": "Static", "npc-trade": "In-game trade",
    "gift-egg": "Gift egg", "pokeflute": "Static (Poke Flute)",
    "roaming-grass": "Roaming",
}
WILD = {"walk", "surf", "old-rod", "good-rod", "super-rod", "rock-smash"}
FIXED = {"sonic-boom", "dragon-rage", "night-shade", "seismic-toss"}
VARIABLE = {
    "beat-up", "bide", "counter", "endeavor", "eruption",
    "facade", "flail", "frustration", "fury-cutter", "hidden-power", "low-kick",
    "magnitude", "mirror-coat",
    "present", "psywave", "return", "revenge", "reversal", "rollout", "spit-up",
    "triple-kick", "water-spout", "weather-ball", "ice-ball",
}
NEVER_MISS = {"aerial-ace", "feint-attack", "magical-leaf", "shadow-punch",
              "shock-wave", "swift", "vital-throw"}
SPECIAL = {"fire", "water", "grass", "electric", "psychic", "ice", "dragon", "dark"}
CONDITIONS = {
    "starter-bulbasaur": "Chose Bulbasaur",
    "starter-squirtle": "Chose Squirtle",
    "starter-charmander": "Chose Charmander",
    "item-helix-fossil": "Helix Fossil",
    "item-dome-fossil": "Dome Fossil",
    "item-old-amber": "Old Amber",
    "first-party-pokemon-high-friendship": "Lead has high friendship",
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(root, name):
    with (root / (name + ".csv")).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def check_inputs(source, extra, reference):
    for directory, pin_file in [
        (source, "firered-inputs.json"), (extra, "firered-guide-inputs.json"),
        (reference, "firered-guide-reference.json"),
    ]:
        for name, expected in read_json(ROOT / "scripts" / pin_file).items():
            actual = hashlib.sha256((directory / name).read_bytes()).hexdigest()
            if actual != expected:
                raise ValueError(f"Checksum mismatch: {directory / name}")


def chart(types, rows, reference, ruby=False):
    ids = {row["id"]: row["identifier"] for row in rows("types")}
    matrix = {attack: {} for attack in types}
    # The earliest historical cutoff at or after Generation III wins.
    past = sorted(rows("type_efficacy_past"), key=lambda row: -int(row["generation_id"]))
    for row in rows("type_efficacy") + [r for r in past if int(r["generation_id"]) >= 3]:
        attack, target = (ids[row[key]] for key in ("damage_type_id", "target_type_id"))
        if attack in matrix and target in matrix:
            matrix[attack][target] = int(row["damage_factor"]) // 50
    independent = {attack: {target: 2 for target in types} for attack in types}
    factors = {"NOT_EFFECTIVE": 1, "SUPER_EFFECTIVE": 4, "NO_EFFECT": 0}
    if ruby:
        table = (reference / "data/type_effectiveness.inc").read_text(encoding="utf-8")
        for attack, target, factor in re.findall(r"\.byte\s+TYPE_(\w+),\s+TYPE_(\w+),\s+(\d+)", table):
            independent[identifier(attack)][identifier(target)] = int(factor) // 5
    else:
        table = (reference / "src/battle_main.c").read_text(encoding="utf-8")
        table = table.split("const u8 gTypeEffectiveness", 1)[1].split("};", 1)[0]
        for attack, target, factor in re.findall(r"TYPE_(\w+), TYPE_(\w+), TYPE_MUL_(\w+)", table):
            if attack not in {"FORESIGHT", "ENDTABLE"}:
                independent[identifier(attack)][identifier(target)] = factors[factor]
    if matrix != independent:
        diffs = [(a, b, matrix[a].get(b), independent[a][b]) for a in types for b in types
                 if matrix[a].get(b) != independent[a][b]]
        raise ValueError(f"Historical type chart differs from independent reference: {diffs}")
    return matrix


def move_metadata(moves, rows, source, ruby=False):
    numbers = dict(re.findall(r"^#define MOVE_(\w+)\s+(\d+)\s*$",
                              (source / "include/constants/moves.h").read_text(encoding="utf-8"), re.M))
    api_names = {row["id"]: row["identifier"] for row in rows("moves")}
    definitions = {
        api_names[numbers[name]]: (effect, target)
        for name, effect, target in re.findall(
            r"\[MOVE_(\w+)\]\s*=\s*\{\s*\.effect\s*=\s*EFFECT_(\w+),"
            r"[^}]*?\.target\s*=\s*(?:MOVE_)?TARGET_(\w+)",
            (source / ("src/data/battle_moves.c" if ruby else "src/data/battle_moves.h")).read_text(encoding="utf-8"),
        ) if name != "NONE"
    }
    result = {}
    for key, move in moves.items():
        effect, target = definitions[key]
        if key in {"fissure", "guillotine", "horn-drill", "sheer-cold"}:
            power_kind = "one_hit_ko"
        elif key in FIXED:
            power_kind = "fixed_damage"
        elif key in VARIABLE or (move.get("power") == 1):
            power_kind = "variable"
        elif move.get("power"):
            power_kind = "numeric"
        elif key in {"super-fang", "pain-split"}:
            power_kind = "variable" if key == "super-fang" else "inapplicable"
        elif effect in {"LEVEL_DAMAGE", "PSYWAVE", "SUPER_FANG", "SONICBOOM"}:
            power_kind = "variable"
        else:
            power_kind = "inapplicable"
        move_type = move.get("type_id")
        if key in {"hidden-power", "weather-ball"}:
            category = "varies"
        elif power_kind == "inapplicable":
            category = "status"
        else:
            category = "special" if move_type in SPECIAL else "physical"
        if key in NEVER_MISS:
            accuracy_kind = "never_miss"
        elif key in {"nature-power", "spit-up", "struggle"}:
            accuracy_kind = "no_standard_roll"
        elif move.get("accuracy"):
            accuracy_kind = "numeric"
        elif target in {"USER", "USER_OR_SELECTED", "DEPENDS", "OPPONENTS_FIELD"} or category == "status":
            accuracy_kind = "inapplicable"
        else:
            accuracy_kind = "missing"
        result[key] = [category, power_kind, accuracy_kind]
    return result


def independent_methods(reference, *, ruby=False, emerald_machines=None):
    base = reference / "src/data/pokemon"
    result = defaultdict(set)
    if emerald_machines is None:
        data = (base / "tmhm_learnsets.h").read_text(encoding="utf-8")
        for name, definition in re.findall(r"\[SPECIES_(\w+)\]\s*=\s*([^,]+),", data):
            for kind, number, move in re.findall(r"TMHM\((TM|HM)(\d{2})_(\w+)\)", definition):
                result[identifier(name)].add((identifier(move), kind.lower(), int(number)))
    else:
        data = (base / "tmhm_learnsets.h").read_text(encoding="utf-8")
        for name, definition in re.findall(r"\[SPECIES_(\w+)\]\s*=\s*\{ \.learnset = \{(.*?)\} \},", data, re.S):
            for move in re.findall(r"\.(\w+) = TRUE,", definition):
                key = identifier(move)
                number = emerald_machines[key]
                result[identifier(name)].add((key, "hm" if number > 100 else "tm", number % 100))
    if not ruby:
        data = (base / "tutor_learnsets.h").read_text(encoding="utf-8")
        for name, definition in re.findall(r"\[SPECIES_(\w+)\]\s*=\s*([^,]+),", data):
            for move in re.findall(r"TUTOR\(MOVE_(\w+)\)", definition):
                result[identifier(name)].add((identifier(move), "tutor", 0))
    egg_table = (base / "egg_moves.h").read_text(encoding="utf-8")
    for name, moves in re.findall(r"egg_moves\(([A-Z0-9_]+),\s*(MOVE_[^)]+)\)", egg_table):
        for move in re.findall(r"MOVE_(\w+)", moves):
            result[identifier(name)].add((identifier(move), "egg", 0))
    return result


def learn_methods(rows, species, moves, reference, forme="attack"):
    pokemon = {r["id"]: r["identifier"] for r in rows("pokemon") if r["is_default"] == "1"}
    pokemon.update({r["id"]: "deoxys" for r in rows("pokemon") if r["identifier"] == "deoxys-" + forme})
    move_id = {r["id"]: r["identifier"] for r in rows("moves")}
    machines = {r["move_id"]: int(r["machine_number"]) for r in rows("machines")
                if r["version_group_id"] == "7"}
    imported = defaultdict(set)
    for row in rows("pokemon_moves"):
        key = pokemon.get(row["pokemon_id"])
        move = move_id[row["move_id"]]
        method = row["pokemon_move_method_id"]
        if row["version_group_id"] != "7" or key not in species or move not in moves:
            continue
        if method == "4" and row["move_id"] in machines:
            number = machines[row["move_id"]]
            imported[key].add((move, "hm" if number > 100 else "tm", number % 100))
        if method in {"2", "3"}:
            imported[key].add((move, {"2": "egg", "3": "tutor"}[method], 0))

    independent = independent_methods(reference)
    tutor_script = (reference / "src/field_specials.c").read_text(encoding="utf-8")
    starter_species = tutor_script.split("sCapeBrinkCompatibleSpecies[] =", 1)[1].split("};", 1)[0]
    starter_moves = tutor_script.split("if (tutorMonId == 0)", 1)[1].split("return TRUE;", 1)[0]
    scripted = dict(zip(
        map(identifier, re.findall(r"SPECIES_(\w+)", starter_species)),
        map(identifier, re.findall(r"gMoveNames\[MOVE_(\w+)\]", starter_moves)),
        strict=True,
    ))
    if len(scripted) != 3:
        raise ValueError("Unexpected Cape Brink tutor coverage")
    result = {}
    counts = Counter()
    for key in species:
        verified = imported[key] & independent[key]
        counts["matched"] += len(verified)
        counts["csv_only"] += len(imported[key] - verified)
        counts["reference_only"] += len(independent[key] - verified)
        # The three starter tutors are scripted separately from the bitmask.
        if key in scripted and (scripted[key], "tutor", 0) in imported[key]:
            verified.add((scripted[key], "tutor", 0))
        if verified:
            result[key] = sorted(verified, key=lambda entry: (entry[1], entry[2], moves[entry[0]]["name"]))
    print("Compatibility comparison:", dict(counts))
    return result


def independent_trades(reference, edition):
    if edition in {"ruby", "sapphire"}:
        script = (reference / "src/trade.c").read_text(encoding="latin-1")
        script = script.split("gIngameTrades[]", 1)[1].split("#else", 1)[0]
        return {tuple(map(identifier, pair)) for pair in
                re.findall(r'SPECIES_(\w+),(?:(?!SPECIES_)[\s\S])*?SPECIES_(\w+)\s*\}', script)}
    if edition == "emerald":
        script = (reference / "src/data/trade.h").read_text(encoding="utf-8").split("sIngameTrades[]", 1)[1]
    else:
        script = (reference / "src/data/ingame_trades.h").read_text(encoding="utf-8")
        if edition == "leafgreen":
            script = re.sub(r"#if defined\(FIRERED\).*?#elif defined\(LEAFGREEN\)(.*?)#endif",
                            r"\1", script, flags=re.S)
        else:
            script = re.sub(r"#elif defined\(LEAFGREEN\)[\s\S]*?#endif", "", script)
    return {tuple(map(identifier, pair)) for pair in
            re.findall(r"\.species = SPECIES_(\w+),(?:(?!\.species)[\s\S])*?"
                       r"\.requestedSpecies = SPECIES_(\w+)", script)}


def encounter_areas(rows, species, reference, edition="firered"):
    hoenn = edition in {"ruby", "sapphire", "emerald"}
    method_names = METHOD_NAMES | ({
        "seaweed": "Underwater", "devon-scope": "Static (Devon Scope)",
        "roaming-water": "Roaming (surf)", "feebas-tile-fishing": "Feebas tiles",
        "wailmer-pail": "Static (Wailmer Pail)",
    } if hoenn else {})
    condition_names = CONDITIONS | ({
        "story-progress-hall-of-fame": "Enter Hall of Fame",
        "item-root-fossil": "Root Fossil", "item-claw-fossil": "Claw Fossil",
        "tv-option-red": "Choose Red on TV", "tv-option-blue": "Choose Blue on TV",
    } if hoenn else {})
    definitions = {r["id"]: r for r in rows("location_areas")}
    names = {r["location_area_id"]: r["name"] for r in rows("location_area_prose")
             if r["local_language_id"] == "9"}
    parents = {r["location_id"]: r["name"] for r in rows("location_names")
               if r["local_language_id"] == "9"}
    location_slugs = {row["id"]: row["identifier"] for row in rows("locations")}
    slots = {r["id"]: r for r in rows("encounter_slots")}
    methods = {r["id"]: r["identifier"] for r in rows("encounter_methods")}
    conditions = {r["id"]: r["identifier"] for r in rows("encounter_condition_values")}
    condition_map = defaultdict(list)
    for row in rows("encounter_condition_value_map"):
        condition_map[row["encounter_id"]].append(conditions[row["encounter_condition_value_id"]])
    pokemon = {r["id"]: r["identifier"] for r in rows("pokemon") if r["is_default"] == "1"}
    version, = (row["id"] for row in rows("versions") if row["identifier"] == edition)
    encounters = defaultdict(lambda: defaultdict(Counter))
    acquisitions = defaultdict(lambda: defaultdict(list))
    suffix = {"firered": "FireRed", "leafgreen": "LeafGreen", "ruby": "Ruby",
              "sapphire": "Sapphire", "emerald": None}[edition]
    reference_tables = reference_wild(reference / "src/data/wild_encounters.json", suffix)
    independent = {method: set(tables.values()) for method, tables in reference_tables.items()}
    trades = independent_trades(reference, edition)
    reported_trades = set()
    for row in rows("encounters"):
        if row["version_id"] != version:
            continue
        slot = slots[row["encounter_slot_id"]]
        method = methods[slot["encounter_method_id"]]
        key = pokemon.get(row["pokemon_id"])
        if method not in method_names or key not in species:
            continue
        area = row["location_area_id"]
        location = definitions[area]["location_id"]
        if edition == "emerald" and location_slugs[location] == "faraway-island":
            continue
        low, high = int(row["min_level"]), int(row["max_level"])
        if method in WILD or method == "seaweed":
            if condition_map[row["id"]]:
                raise ValueError("Conditional wild slot needs a separate rate group")
            encounters[area][method][(key, low, high)] += int(slot["rarity"])
        else:
            labels = []
            for value in condition_map[row["id"]]:
                if value.startswith("trade-"):
                    pair = (key, value[6:])
                    if pair not in trades:
                        raise ValueError(f"Trade absent from {edition} reference: {pair}")
                    reported_trades.add(pair)
                    labels.append("Offer " + species[value[6:]]["name"])
                elif value.startswith("coins-"):
                    labels.append(value[6:] + " Coins")
                elif value in condition_names:
                    labels.append(condition_names[value])
                # Roamers unlock through the Network Machine quest. The CSV
                # second-Elite-Four condition does not describe that trigger.
                elif not (method == "roaming-grass" and value == "story-progress-beat-elite-four-round-two"):
                    raise ValueError(f"Unreviewed acquisition condition: {edition}/{value}")
            if method == "feebas-tile-fishing":
                labels.append("Fish a Feebas tile")
            if edition == "emerald" and location_slugs[location] == "southern-island":
                labels.append({"latias": "Choose Blue on TV", "latios": "Choose Red on TV"}[key])
            acquisitions[area][method].append([key, low, high, 0, "; ".join(labels)])

    areas = []
    counts = Counter(verified_trades=len(reported_trades))
    for area in sorted(encounters.keys() | acquisitions.keys(), key=int):
        location = definitions[area]["location_id"]
        parent = parents.get(location) or location_slugs[location].replace("-", " ").title()
        name = names.get(area, parent)
        if re.match(r"^Road \d", name):
            name = re.sub(r"^Road (\d+)", parent, name)
        if name.startswith("Victory Road 2"):
            name = name.replace("Victory Road 2", "Victory Road", 1)
        access = "Postgame" if re.search(
            r"Cerulean Cave|Tanoby|Dotted Hole|Altering Cave|Four Island|Five Island|Six Island|Seven Island",
            name + " " + parent, re.I,
        ) else ""
        access = {"Cerulean Cave": "Restore Network Machine"}.get(parent, access)
        access = {"Navel Rock": "MysticTicket event", "Southern Island": "Eon Ticket event"}.get(parent, access)
        if parent == "Mirage Island":
            access = "Island must be present"
        if hoenn and "seaweed" in encounters[area]:
            access = "Dive to reach underwater"
        output = {}
        for method, values in encounters[area].items():
            signature = encounter_signature(values)
            verified = signature in independent["surf" if method == "seaweed" else method]
            if hoenn and parent == "Mirage Island" and method == "walk":
                signature, = (table for (map_id, _), table in reference_tables["walk"].items()
                              if map_id == "MAP_ROUTE130")
                counts["reference_slot_corrections"] += 1
                verified = True
            counts["matched_wild_tables" if verified else "csv_only_wild_tables"] += 1
            if sum(values.values()) != 100:
                raise ValueError(f"Invalid slot weights for {name} ({method})")
            combined = {}
            for key, low, high, chance in signature:
                first, last, weight = combined.get(key, (low, high, 0))
                combined[key] = min(first, low), max(last, high), weight + chance
            output[method_names[method]] = [
                [key, low, high, chance if verified else 0, ""]
                for key, (low, high, chance) in combined.items()
            ]
        for method, entries in acquisitions[area].items():
            output[method_names[method]] = ([list(entry) for entry in sorted(set(map(tuple, entries)))]
                                            if hoenn else sorted(entries))
            if method == "roaming-grass" and not hoenn:
                output[method_names[method]] = [
                    [key, low, high, rate,
                     (label + "; " if label else "") + "Restore Network Machine"]
                    for key, low, high, rate, label in output[method_names[method]]
                ]
        areas.append({"id": f"area-{area}", "name": name,
                      "parent": parent if parent != name else "", "access": access,
                      "methods": output})
    if edition in {"firered", "leafgreen", "emerald"}:
        script = (reference / "data/maps/BirthIsland_Exterior/scripts.inc").read_text(encoding="utf-8")
        level, = re.findall(r"seteventmon SPECIES_DEOXYS, (\d+)", script)
        if any(area["name"] == "Birth Island" for area in areas):
            raise ValueError(f"{edition} already has Birth Island data")
        areas.append({"id": "birth-island", "name": "Birth Island", "parent": "",
                      "access": "AuroraTicket event",
                      "methods": {"Static": [["deoxys", int(level), int(level), 0, "Solve the triangle puzzle"]]}})
    print("Encounter comparison:", dict(counts))
    return sorted(areas, key=lambda area: (area["name"].casefold(), area["id"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--extra", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=ROOT / "data/firered/guide.json")
    args = parser.parse_args()
    check_inputs(args.source, args.extra, args.reference)

    def rows(name):
        directory = args.extra if (args.extra / (name + ".csv")).exists() else args.source
        return read_csv(directory, name)

    data = ROOT / "data/firered"
    catalog = read_json(data / "pokemon.json")
    species = {row["id"]: row for row in catalog["species"]}
    moves = read_json(data / "details.json")["moves"]
    supplement = {
        "schema_version": 1,
        "matrix": chart([row["id"] for row in catalog["types"] if row["id"] != "unknown"],
                        rows, args.reference),
        "move_metadata": move_metadata(moves, rows, args.reference),
        "learn_methods": learn_methods(rows, species, moves, args.reference),
        "areas": encounter_areas(rows, species, args.reference),
        "unavailable": {"sandshrew": "LeafGreen exclusive; trade to FireRed",
                        "sandslash": "LeafGreen line; trade to FireRed"},
    }
    args.output.write_text(json.dumps(supplement, ensure_ascii=False, separators=(",", ":")) + "\n",
                           encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
