"""Regenerate or byte-check original international Red, Blue and Yellow facts."""
import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from compile_guide import compile_pack, require
from gen1_locations import locations
from import_firered import ROOT, REVISION, dex_entries, digest, write_json
from import_firered_guide import FIXED, SPECIAL

SCRIPTS = ROOT / "scripts"
LOCK = SCRIPTS / "gen1-reference.json"


def matchup(rows, read, types):
    matrix = {t: {} for t in types.values()}
    for row in rows("type_efficacy") + sorted(rows("type_efficacy_past"), key=lambda r: -int(r["generation_id"])):
        a, d = (types.get(row[k + "_type_id"]) for k in ("damage", "target"))
        if a and d:
            matrix[a][d] = int(row["damage_factor"]) // 50
    reference = {a: dict.fromkeys(matrix, 2) for a in matrix}
    for a, d, value in re.findall(r"db (\w+),\s+(\w+),\s+(\w+)", read("data/types/type_matchups")):
        reference[a.lower()][d.lower()] = {"NO_EFFECT": 0, "NOT_VERY_EFFECTIVE": 1, "SUPER_EFFECTIVE": 4}[value]
    require(matrix == reference and len(matrix) == 15, "Type chart differs")
    return matrix


def move_tables(rows, read, group, types):
    names = {r["move_id"]: r["name"] for r in rows("move_names") if r["local_language_id"] == "9"}
    api = {int(r["id"]): r for r in rows("moves") if 1 <= int(r["id"]) <= 165}
    order = {r["id"]: int(r["order"]) for r in rows("version_groups")}
    for row in sorted(rows("move_changelog"), key=lambda r: -order[r["changed_in_version_group_id"]]):
        i = int(row["move_id"])
        if i in api and order[row["changed_in_version_group_id"]] > order[group]:
            for field in ("power", "accuracy", "pp", "type_id"):
                if row[field]:
                    api[i][field] = row[field]

    require(re.search(r"cp SWIFT_EFFECT\s+ret z", read("engine/battle/core")), "Swift accuracy")
    moves, meta, codes = {}, {}, {}
    for i, line in enumerate(re.findall(r"^\s*move (.*)", read("data/moves/moves"), re.M), 1):
        code, effect, power, kind, accuracy, pp = map(str.strip, line.split(","))
        row = api[i]
        key = row["identifier"]
        codes[code] = key
        kind = kind.lower()
        require(types[row["type_id"]] == kind and int(row["power"] or 1) == (int(power) or 1), key)
        require(int(row["accuracy"] or 100) == int(accuracy), key)
        require(int(pp) == (10 if key == "struggle" else int(row["pp"])), key)
        if effect == "OHKO_EFFECT":
            pk = "one_hit_ko"
        elif key in FIXED:
            pk = "fixed_damage"
        elif key in {"counter", "psywave", "super-fang", "bide"}:
            pk = "variable"
        else:
            pk = "numeric" if int(power) else "inapplicable"
        category = "status" if pk == "inapplicable" else "special" if kind in SPECIAL else "physical"
        ak = "numeric" if row["accuracy"] else "inapplicable"
        if key == "swift":
            ak = "never_miss"
        elif key == "bide":
            ak = "no_standard_roll"
        elif key == "struggle":
            ak = "numeric"
        moves[key] = dict(name=names[str(i)], type_id=kind, pp=int(pp),
                          power=int(power) if pk == "numeric" else None,
                          accuracy=int(accuracy) if ak == "numeric" else None)
        meta[key] = [category, pk, ak]
    require(len(moves) == len(codes) == 165, "Move count")
    machines = {}
    for row in rows("machines"):
        if row["version_group_id"] == group:
            n = int(row["machine_number"])
            machines[api[int(row["move_id"])]["identifier"]] = ("hm", n - 100) if n > 100 else ("tm", n)
    for method, count in (("tm", 50), ("hm", 5)):
        order = re.findall(r"^\s*add_" + method + r" (\w+)", read("constants/item_constants"), re.M)
        require(len(order) == count, method)
        for i, code in enumerate(order, 1):
            require(machines[codes[code]] == (method, i), code)
    return moves, meta, codes, machines


def evolution(key, line, ids, yellow):
    method, arg, *rest = map(str.strip, line.split(","))
    target = ids[rest[-1]]
    availability = dict(kind="available")
    if method == "EVOLVE_LEVEL":
        condition = dict(kind="level", level=int(arg))
    elif method == "EVOLVE_ITEM":
        condition = dict(kind="item", item=arg.replace("_", " ").title())
        if yellow and key == "pikachu":
            availability = dict(kind="restricted", reason="Starter refuses. Use traded Pikachu.")
    else:
        require(method == "EVOLVE_TRADE", method)
        condition = dict(kind="trade")
    return {"from": key, "to": target, "condition": condition, "availability": availability}


def generate(edition, rows, read, output):
    yellow = edition == "yellow"
    group = "2" if yellow else "1"
    types = {r["id"]: r["identifier"] for r in rows("types") if 1 <= int(r["id"]) <= 16 and r["id"] != "9"}
    matrix = matchup(rows, read, types)
    moves, meta, codes, machines = move_tables(rows, read, group, types)
    species = {r["id"]: r["identifier"] for r in rows("pokemon_species") if 1 <= int(r["id"]) <= 151}
    names = {r["pokemon_species_id"]: r["name"] for r in rows("pokemon_species_names")
             if r["local_language_id"] == "9"}
    dex = [dict(number=n, species=species[i]) for n, i in dex_entries(rows, "kanto", 151)]
    require([e["species"] for e in dex] == [species[str(i)] for i in range(1, 152)], "Kanto order")
    stats = defaultdict(dict)
    for r in rows("pokemon_stats") + sorted(rows("pokemon_stats_past"), key=lambda r: -int(r["generation_id"])):
        stats[r["pokemon_id"]][int(r["stat_id"])] = int(r["base_stat"])
    typing = defaultdict(list)
    for r in rows("pokemon_types"):
        typing[r["pokemon_id"]].append(types.get(r["type_id"]))
    past = defaultdict(list)
    for r in rows("pokemon_types_past"):
        past[int(r["generation_id"]), r["pokemon_id"]].append(types.get(r["type_id"]))
    for (_, number), t in sorted(past.items(), reverse=True):
        typing[number] = t

    paths = re.findall(r'INCLUDE "(data/pokemon/base_stats/\w+).asm"', read("data/pokemon/base_stats"))
    if not yellow:
        paths.append("data/pokemon/base_stats/mew")
    bases = [read(path) for path in paths]
    ids = {re.search(r"db DEX_(\w+)", base)[1]: species[str(i)] for i, base in enumerate(bases, 1)}
    source = read("data/pokemon/evos_moves")
    pointers = re.findall(r"^\s*dw (\w+)", source, re.M)
    order = re.findall(r"^\s*db (?:DEX_)?(\w+)", read("data/pokemon/dex_order"), re.M)
    blocks = {ids[code]: source.split(ptr + ":", 1)[1].split("\n\tdb 0", 2)
              for code, ptr in zip(order, pointers, strict=True) if code != "0"}
    catalog, details, methods, edges = [], {}, {}, []
    for i, (key, base) in enumerate(zip(ids.values(), bases, strict=True), 1):
        number = str(i)
        lines = re.findall(r"^\s*db\s+(.+)", base, re.M)
        hp, atk, defense, speed, special = map(int, lines[1].split(","))
        values = [stats[number][j] for j in (1, 2, 3, 9, 6)]
        require(values == [hp, atk, defense, special, speed], key)
        require(typing[number] == list(dict.fromkeys(t.strip().lower() for t in lines[2].split(","))), key)
        catalog.append(dict(id=key, name=names[number], types=typing[number]))
        for line in re.findall(r"db (EVOLVE_.*)", blocks[key][0]):
            edges.append(evolution(key, line, ids, yellow))
        initial = next(line for line in lines if line.count(",") == 3)
        levels = [dict(level=1, move_id=codes[m]) for m in re.findall(r"\w+", initial) if m != "NO_MOVE"]
        levels += [dict(level=int(n), move_id=codes[m])
                   for n, m in re.findall(r"db\s+(\d+),\s+(\w+)", blocks[key][1])]
        # Yellow lists level 45 Screech after level 46 Thrash for Primeape.
        details[key] = dict(stats=values, level_up=sorted(levels, key=lambda r: r["level"]))
        compat = re.search(r"^\s*tmhm[ \t]*(.*)", base.replace("\\\n", ""), re.M)[1]
        methods[key] = [[codes[m], *machines[codes[m]]] for m in re.findall(r"\w+", compat) if m != "UNUSED"]

    move_ids = list(moves)
    csv_learns = {(species[r["pokemon_id"]], move_ids[int(r["move_id"]) - 1], int(r["level"]))
                  for r in rows("pokemon_moves") if r["version_group_id"] == group
                  and r["pokemon_move_method_id"] in {"1", "4"}}
    verified = {(k, r["move_id"], r["level"]) for k, v in details.items() for r in v["level_up"]}
    verified.update((k, m, 0) for k, records in methods.items() for m, _, _ in records)
    require(verified == csv_learns, "Machine or level compatibility differs")
    require(len(blocks) == len(details) == 151 and len(edges) == 72, "Species and evolution counts")
    families = {(species[r["evolves_from_species_id"]], r["identifier"]) for r in rows("pokemon_species")
                if r["id"] in species and r["evolves_from_species_id"] in species}
    require(families == {(r["from"], r["to"]) for r in edges}, "Evolution families")
    areas, absent = locations(edition, read, ids, rows, species)
    seen = {r[0] for a in areas for rs in a["methods"].values() for r in rs}
    for edge in edges:
        parent, child = edge["from"], edge["to"]
        if child not in seen and child not in absent:
            source_name = names[str(list(ids.values()).index(parent) + 1)]
            if absent.get(parent, "").startswith("Trade from"):
                absent[child] = "Trade from another edition"
            elif edge["condition"]["kind"] == "trade":
                absent[child] = "Trade " + source_name
            else:
                absent[child] = "Evolve " + source_name
    require(seen | absent.keys() == set(ids.values()), "Unaccounted availability")
    label = edition.title()
    output.mkdir(parents=True, exist_ok=True)
    write_json(output / "manifest.json", dict(schema_version=2, id=edition, label=label, generation=1,
               name="Pokémon " + label, game_version="Original English " + label, language="en",
               data_revision="1", stat_layout="single-special", move_split="type", sections=["pokedex", "details"],
               provenance=f"PokéAPI CSV {REVISION}, historical checks in docs/GEN1.md"))
    write_json(output / "pokemon.json", dict(types=[dict(id=t, name=t.title()) for t in types.values()],
                                           species=catalog, dexes=[dict(id="kanto", name="Kanto", entries=dex)]))
    write_json(output / "details.json", dict(species=details, moves=moves, evolutions=edges))
    write_json(output / "guide.json", dict(schema_version=1, matrix=matrix, move_metadata=meta,
                                          learn_methods=methods, learn_groups=["level", "machines"],
                                          areas=areas, unavailable=absent))
    compile_pack(output)
    print(edition, len(edges), "links", sum(len(v["level_up"]) for v in details.values()), "levels",
          sum(map(len, methods.values())), "machines", len(areas), "areas",
          sum(len(v) for a in areas for v in a["methods"].values()), "encounters")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "extra", "pokered", "pokeyellow"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--output", type=Path, help="Regenerate instead of checking tracked files")
    args = parser.parse_args()
    for root, lock in [(args.source, "firered-inputs"), (args.extra, "firered-guide-inputs")]:
        for name, expected in json.loads((SCRIPTS / (lock + ".json")).read_text()).items():
            require(digest(root / name) == expected, name)

    def rows(name):
        root = args.source if (args.source / (name + ".csv")).exists() else args.extra
        with (root / (name + ".csv")).open(encoding="utf8", newline="") as stream:
            return list(csv.DictReader(stream))

    expected_hashes = json.loads(LOCK.read_text())["sha256"]
    pins = {}
    with TemporaryDirectory() as tmp:
        for edition in ("red", "blue", "yellow"):
            repo = "pokeyellow" if edition == "yellow" else "pokered"

            def read(name):
                path = getattr(args, repo) / (name + ".asm")
                key = f"{repo}/{name}.asm"
                pins[key] = digest(path)
                require(pins[key] == expected_hashes[key], key)
                source = path.read_text(encoding="utf8")
                if name != "data/events/trades":
                    source = re.sub(";[^\n]*", "", source)
                source = source.replace("PSYCHIC_TYPE", "PSYCHIC")
                return re.sub(r"IF DEF\(_(RED|BLUE)\)(.*?)ENDC",
                              lambda m: m[2] if edition == m[1].lower() else "", source, flags=re.S)

            output = (args.output or Path(tmp)) / edition
            generate(edition, rows, read, output)
            (output / "POKEAPI-LICENSE.md").write_bytes((args.source / "LICENSE.md").read_bytes())
            if not args.output:
                for path in output.iterdir():
                    require(path.read_bytes() == (ROOT / "data" / edition / path.name).read_bytes(), str(path))
    require(pins == expected_hashes, "Reference input drift")


if __name__ == "__main__":
    main()
