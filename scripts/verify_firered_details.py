"""Compare FireRed pack values with a pinned independent reference checkout."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
REVISION = "ce6406d8c2eaf46d543c8a2606de0c3cb1951982"
STAT_NAMES = ("HP", "Attack", "Defense", "SpAttack", "SpDefense", "Speed")
DEOXYS_STATS = ("HP", "ATK", "DEF", "SPATK", "SPDEF", "SPEED")
# These scripts bypass the normal accuracy roll despite a nonzero table value.
# See the FireRed/LeafGreen move-summary discrepancies linked in FIRERED-DATA.md.
NO_ACCURACY_ROLL = {
    "assist", "bide", "block", "camouflage", "charge", "conversion-2", "follow-me",
    "foresight", "grudge", "helping-hand", "imprison", "ingrain", "lock-on",
    "magic-coat", "mean-look", "memento", "mimic", "mud-sport", "nature-power", "nightmare",
    "pain-split", "recycle", "refresh", "role-play", "skill-swap", "slack-off",
    "snatch", "soft-boiled", "spider-web", "spit-up", "struggle", "tail-glow",
    "vital-throw", "water-sport", "wish", "yawn",
}


def identifier(value):
    return value.lower().replace("_", "-")


def read(path):
    return path.read_text(encoding="utf-8")


def reference_files(source, fetch):
    pins = json.loads(read(ROOT / "scripts/firered-reference.json"))
    files = {}
    for name, expected in pins.items():
        local = source / Path(name).name
        if fetch and not local.exists():
            source.mkdir(parents=True, exist_ok=True)
            url = f"https://raw.githubusercontent.com/pret/pokefirered/{REVISION}/{name}"
            with urlopen(url, timeout=60) as response:
                local.write_bytes(response.read())
        if hashlib.sha256(local.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Reference checksum mismatch: {local}")
        files[local.name] = read(local)
    return files


def expected_evolutions(data, dex, *, region="kanto"):
    edges = []
    groups = re.findall(r"\[SPECIES_(\w+)\]\s*=\s*\{((?:\s*\{[^{}]+\}\s*,?)+)\s*\},", data)
    for source, methods in groups:
        for method, param, target in re.findall(r"\{EVO_(\w+),\s*(\w+),\s*SPECIES_(\w+)\s*}", methods):
            before, after = identifier(source), identifier(target)
            rule = {"kind": "available"}
            if region == "kanto" and dex[after] > 151:
                rule = {"kind": "restricted", "reason": "Requires National Dex"}
            if method == "ITEM":
                condition = {"kind": "item", "item": param[5:].replace("_", " ").title()}
            elif method.startswith("TRADE"):
                condition = {"kind": "trade"}
                if method == "TRADE_ITEM":
                    item = param[5:].replace("_", " ").title()
                    condition["held_item"] = {"Kings Rock": "King's Rock", "Up Grade": "Up-Grade",
                                              "Deep Sea Tooth": "DeepSeaTooth", "Deep Sea Scale": "DeepSeaScale"}.get(item, item)
            elif method.startswith("FRIENDSHIP"):
                condition = {"kind": "friendship", "minimum": 220}
                if method != "FRIENDSHIP":
                    if region == "kanto":
                        condition["extra"] = method.split("_")[1].lower()
                        rule = {"kind": "unavailable", "reason": "No day/night clock"}
                    else:
                        condition["extra"] = "12:00-23:59" if method.endswith("DAY") else "00:00-11:59"
            elif method == "BEAUTY":
                condition = {"kind": "beauty", "minimum": int(param)}
                if region == "kanto":
                    rule["reason"] = "National Dex; raise Beauty in Hoenn"
            else:
                extra = {
                    "LEVEL_ATK_LT_DEF": "Attack < Defense",
                    "LEVEL_ATK_GT_DEF": "Attack > Defense",
                    "LEVEL_ATK_EQ_DEF": "Attack = Defense",
                    "LEVEL_SILCOON": "personality roll 0-4",
                    "LEVEL_CASCOON": "personality roll 5-9",
                    "LEVEL_SHEDINJA": "evolve into Ninjask; free party slot",
                }
                if method not in ("LEVEL", "LEVEL_NINJASK", *extra):
                    raise ValueError(f"Unrecognized evolution method {method}")
                condition = {"kind": "level", "level": int(param)}
                if method in extra:
                    condition["extra"] = extra[method]
            edges.append({"from": before, "to": after, "condition": condition, "availability": rule})
    return edges


def compare(pack, files, csv_source):
    catalog = json.loads(read(pack / "pokemon.json"))
    details = json.loads(read(pack / "details.json"))
    dex = {x["species"]: x["number"] for x in catalog["dexes"][1]["entries"]}
    move_constants = {key: value for key, value in re.findall(
        r"^#define MOVE_(\w+)\s+(\d+)\s*$", files["moves.h"], re.M
    )}
    move_csv = csv_source / "moves.csv"
    csv_pins = json.loads(read(ROOT / "scripts/firered-inputs.json"))
    if hashlib.sha256(move_csv.read_bytes()).hexdigest() != csv_pins["moves.csv"]:
        raise ValueError(f"CSV checksum mismatch: {move_csv}")
    with move_csv.open(encoding="utf-8", newline="") as stream:
        moves = {row["id"]: row["identifier"] for row in csv.DictReader(stream)}
    pointers = dict(re.findall(r"\[SPECIES_(\w+)\]\s*=\s*(\w+)", files["level_up_learnset_pointers.h"]))
    firered_learnsets = re.sub(r"#elif defined\(LEAFGREEN\).*?#endif", "", files["level_up_learnsets.h"], flags=re.S)
    learnsets = dict(re.findall(r"static const u16 (\w+)\[\] = \{(.*?)\};", firered_learnsets, re.S))
    species = dict(re.findall(r"\[SPECIES_(\w+)\]\s*=\s*\{\n(.*?)\n    },", files["species_info.h"], re.S))
    attack_form = files["pokemon.c"].split("// Attack forme", 1)[1].split("};", 1)[0]
    delta = {"stats": {}, "moves": {}, "learnsets": {},
             "evolutions": expected_evolutions(files["evolution.h"], dex)}
    for name, record in details["species"].items():
        constant = name.upper().replace("-", "_")
        if name == "deoxys":
            expected_stats = [int(re.search(rf"\[STAT_{stat}\]\s*=\s*(\d+)", attack_form)[1]) for stat in DEOXYS_STATS]
        else:
            expected_stats = [int(re.search(rf"\.base{stat} = (\d+)", species[constant])[1]) for stat in STAT_NAMES]
        if record["stats"] != expected_stats:
            delta["stats"][name] = expected_stats
        expected_moves = [[int(level), moves[move_constants[move]]] for level, move in
                          re.findall(r"LEVEL_UP_MOVE\((\d+),\s*MOVE_(\w+)\)", learnsets[pointers[constant]])]
        if [[entry["level"], entry["move_id"]] for entry in record["level_up"]] != expected_moves:
            delta["learnsets"][name] = expected_moves

    names = dict(re.findall(r'\[MOVE_(\w+)\]\s*=\s*_\("([^"]+)"\)', files["move_names.h"]))
    battle_moves = re.findall(r"\[MOVE_(\w+)\]\s*=\s*\{(.*?)},", files["battle_moves.h"], re.S)
    checked = set()
    for key, block in battle_moves:
        if key == "NONE":
            continue
        move_id = moves[move_constants[key]]
        now = details["moves"][move_id]
        power = int(re.search(r"\.power = (\d+)", block)[1])
        move_type = identifier(re.search(r"\.type = TYPE_(\w+)", block)[1])
        expected = {
            "type_id": "unknown" if move_type == "mystery" else move_type,
            "power": power if power > 1 and move_id != "spit-up" else None,
            "accuracy": None if move_id in NO_ACCURACY_ROLL else (int(re.search(r"\.accuracy = (\d+)", block)[1]) or None),
            "pp": int(re.search(r"\.pp = (\d+)", block)[1]),
        }
        if move_id == "hidden-power":
            expected["type_id"] = None  # Depends on the user's IVs in FireRed.
        if re.sub(r"\W", "", now["name"]).lower() != re.sub(r"\W", "", names[key]).lower():
            expected["name"] = names[key].title()
        differences = {field: value for field, value in expected.items() if value != now[field]}
        if differences:
            delta["moves"][move_id] = differences
        checked.add(move_id)
    if checked != details["moves"].keys() or dex.keys() != details["species"].keys() or len(delta["evolutions"]) != 184:
        raise ValueError(f"Unexpected reference coverage ({len(checked)} moves, "
                         f"{len(delta['evolutions'])} evolutions): {details['moves'].keys() - checked}")
    return delta


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--source", required=True, type=Path, help="Pinned PokéAPI CSV directory")
    parser.add_argument("--pack", type=Path, default=ROOT / "data/firered")
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--show-differences", action="store_true")
    args = parser.parse_args()
    files = reference_files(args.reference, args.fetch)
    delta = compare(args.pack, files, args.source)
    if args.show_differences:
        print(json.dumps(delta, indent=2))
        return
    details = json.loads(read(args.pack / "details.json"))
    if any(delta[section] for section in ("stats", "moves", "learnsets")) or delta["evolutions"] != details["evolutions"]:
        raise SystemExit("Pack differs from the pinned FireRed reference")
    print(f"Verified {len(details['species'])} stat lines and level-up tables, "
          f"{len(details['moves'])} move records and {len(details['evolutions'])} evolution links")


if __name__ == "__main__":
    main()
