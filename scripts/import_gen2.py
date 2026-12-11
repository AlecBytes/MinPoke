"""Rebuild the three English Johto guides and audit against locked references."""
import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from compile_guide import compile_pack, require
from import_firered import ROOT, REVISION, dex_entries, digest, write_json
from import_firered_guide import FIXED, NEVER_MISS, SPECIAL, VARIABLE
from gen2_locations import locations

SCRIPTS = ROOT / "scripts"
LOCK = SCRIPTS / "gen2-reference.json"


def evolution(key, values, ids):
    method, *args, target = values
    arg = args[0]
    item = arg.replace("_", " ").title().replace("Kings Rock", "King's Rock").replace("Up Grade", "Up-Grade")
    if method == "EVOLVE_LEVEL":
        rule = dict(kind="level", level=int(arg))
    elif method == "EVOLVE_ITEM":
        rule = dict(kind="item", item=item)
    elif method == "EVOLVE_TRADE":
        rule = dict(kind="trade", held_item=item if arg != "-1" else "")
    elif method == "EVOLVE_HAPPINESS":
        time = {"TR_ANYTIME": "", "TR_MORNDAY": " morning/day", "TR_NITE": " at night"}[arg]
        rule = dict(kind="friendship", minimum=220, extra="Level up" + time)
    else:
        require(method == "EVOLVE_STAT", method)
        op = {"ATK_GT_DEF": ">", "ATK_LT_DEF": "<", "ATK_EQ_DEF": "="}[args[1]]
        rule = dict(kind="level", level=int(arg), extra=f"Atk {op} Def")
    return {"from": key, "to": ids[target], "condition": rule, "availability": {"kind": "available"}}


def move_tables(rows, read):
    names = {r["move_id"]: r["name"] for r in rows("move_names") if r["local_language_id"] == "9"}
    api = {int(r["id"]): r for r in rows("moves") if 1 <= int(r["id"]) <= 251}
    order = {r["id"]: int(r["order"]) for r in rows("version_groups")}
    for row in sorted(rows("move_changelog"), key=lambda r: -order[r["changed_in_version_group_id"]]):
        i = int(row["move_id"])
        if i in api and order[row["changed_in_version_group_id"]] > order["4"]:
            for field in ("power", "accuracy", "pp", "type_id"):
                if row[field]:
                    api[i][field] = row[field]
    types = {r["id"]: r["identifier"] for r in rows("types")}
    moves, meta, codes = {}, {}, {}
    for i, line in enumerate(re.findall(r"^\s*move (.*)", read("data/moves/moves"), re.M), 1):
        code, effect, power, kind, accuracy, pp, _ = map(str.strip, line.split(","))
        row = api[i]
        key = row["identifier"]
        codes[code] = key
        kind = "unknown" if kind == "CURSE_TYPE" else kind.lower()
        require(types[row["type_id"]] == kind and int(row["pp"]) == int(pp), key)
        require(not row["accuracy"] or int(row["accuracy"]) == int(accuracy), key)
        power = int(power)
        if key in {"horn-drill", "guillotine", "fissure"}:
            pk = "one_hit_ko"
        elif key in FIXED:
            pk = "fixed_damage"
        elif key in (VARIABLE - {"low-kick", "beat-up"}) | {"super-fang"} or power == 1:
            pk = "variable"
        else:
            pk = "numeric" if power else "inapplicable"
        require(pk != "numeric" or int(row["power"]) == power, key)
        category = "status" if pk == "inapplicable" else "special" if kind in SPECIAL else "physical"
        if key == "hidden-power":
            category, kind = "varies", "unknown"
        ak = "numeric" if row["accuracy"] else "inapplicable"
        if key in NEVER_MISS:
            ak = "never_miss"
        elif key in {"struggle", "bide", "counter", "mirror-coat"} and not row["accuracy"]:
            ak = "no_standard_roll"
        moves[key] = dict(name=names[str(i)], type_id=kind, pp=int(row["pp"]),
                          power=int(row["power"]) if pk == "numeric" else None,
                          accuracy=int(row["accuracy"]) if ak == "numeric" else None)
        meta[key] = [category, pk, ak]
    require(len(moves) == len(codes) == 251, "Move catalog")
    return moves, meta, codes


def generate(edition, rows, read, output):
    crystal = edition == "crystal"
    group = "4" if crystal else "3"
    names = {r["pokemon_species_id"]: r["name"] for r in rows("pokemon_species_names")
             if r["local_language_id"] == "9"}
    species = {r["id"]: r["identifier"] for r in rows("pokemon_species") if 1 <= int(r["id"]) <= 251}
    types = {r["id"]: r["identifier"] for r in rows("types") if 1 <= int(r["id"]) <= 17}
    matrix = {a: {b: 2 for b in types.values()} for a in types.values()}
    for a, b, factor in re.findall(r"db (\w+),\s+(\w+),\s+(\w+)", read("data/types/type_matchups")):
        matrix[a.lower()][b.lower()] = {"NOT_VERY_EFFECTIVE": 1, "SUPER_EFFECTIVE": 4, "NO_EFFECT": 0}[factor]
    chart = {}
    for r in rows("type_efficacy") + sorted(rows("type_efficacy_past"), key=lambda r: -int(r["generation_id"])):
        a, b = (types.get(r[f + "_type_id"]) for f in ("damage", "target"))
        if a and b and int(r.get("generation_id", 2)) >= 2:
            chart[a, b] = int(r["damage_factor"]) // 50
    require(chart == {(a, b): v for a, line in matrix.items() for b, v in line.items()}, "Chart differs")

    files = re.findall(r'INCLUDE "(data/pokemon/base_stats/\w+).asm"', read("data/pokemon/base_stats"))
    bases = [read(f) for f in files]
    ids = {re.search(r"db (\w+)", base)[1]: species[str(i)] for i, base in enumerate(bases, 1)}
    dexes = [{"id": slug, "name": name,
              "entries": [dict(number=n, species=species[s]) for n, s in dex_entries(rows, slug, 251)]}
             for slug, name in (("original-johto", "Johto (New)"), ("national", "National (Old)"))]
    require([ids[t] for t in re.findall(r"db (\w+)", read("data/pokemon/dex_order_new"))] ==
            [e["species"] for e in dexes[0]["entries"]], "Johto order")
    moves, meta, codes = move_tables(rows, read)
    machines = {list(moves)[int(r["move_id"]) - 1]: ("hm", int(r["machine_number"]) - 100)
                if int(r["machine_number"]) > 100 else ("tm", int(r["machine_number"]))
                for r in rows("machines") if r["version_group_id"] == group}
    reference = re.findall(r"^\s*add_(tm|hm|mt) (\w+)", read("constants/item_constants"), re.M)
    require(len(machines) == 57 and len(reference) == 57 + 3 * crystal, "Machines")
    for i, (kind, code) in enumerate(reference):
        if kind == "mt":
            machines[codes[code]] = ("tutor", 0)
        else:
            require(machines[codes[code]] == (kind, i + 1 if i < 50 else i - 49), code)

    pointers = re.findall(r"dw (\w+)", read("data/pokemon/evos_attacks_pointers"))
    egg_ptr = re.findall(r"dw (\w+)", read("data/pokemon/egg_move_pointers"))
    attacks = read("data/pokemon/evos_attacks")
    eggs = read("data/pokemon/egg_moves")
    stats = defaultdict(dict)
    for r in rows("pokemon_stats") + sorted(rows("pokemon_stats_past"), key=lambda r: -int(r["generation_id"])):
        if int(r.get("generation_id", 2)) >= 2:
            stats[r["pokemon_id"]][int(r["stat_id"])] = int(r["base_stat"])
    historical = defaultdict(list)
    for row in rows("pokemon_types"):
        historical[row["pokemon_id"]].append(row["type_id"])
    older = defaultdict(list)
    for row in rows("pokemon_types_past"):
        if int(row["generation_id"]) >= 2:
            older[row["pokemon_id"]].append(row["type_id"])
    historical.update(older)
    catalog, details, methods, edges = [], {}, {}, []
    for i, (key, base, ptr, egg) in enumerate(zip(ids.values(), bases, pointers, egg_ptr, strict=True), 1):
        number = str(i)
        lines = re.findall(r"^\s*db\s+(.+)", base, re.M)
        hp, atk, defense, speed, spa, spd = map(int, lines[1].split(","))
        split = [hp, atk, defense, spa, spd, speed]
        require(split == [stats[number][j] for j in range(1, 7)], key)
        typing = list(dict.fromkeys(t.strip().lower() for t in lines[2].split(",")))
        require(typing == [types[t] for t in historical[number]], key)
        catalog.append(dict(id=key, name=names[number], types=typing))
        block = attacks.split(ptr + ":", 1)[1].split("\n\tdb 0", 2)
        for line in re.findall(r"db (EVOLVE_.*)", block[0]):
            edges.append(evolution(key, [x.strip() for x in line.split(",")], ids))
        levels = [dict(level=int(level), move_id=codes[code])
                  for level, code in re.findall(r"db\s+(\d+),\s+(\w+)", block[1])]
        levels = [r for n, r in enumerate(levels) if r not in levels[:n]]
        require(levels, key)
        details[key] = dict(stats=split, level_up=sorted(levels, key=lambda r: r["level"]))
        compat = re.search(r"^\s*tmhm[ \t]*(.*)", base, re.M)[1]
        methods[key] = [[codes[m], *machines[codes[m]]] for m in re.findall(r"\w+", compat)]
        # Exclude impossible breeding combinations still present in Gold/Silver.
        if egg != "NoEggMoves":
            block = eggs.split(egg + ":", 1)[1].split("db -1", 1)[0]
            for code in re.findall(r"db (\w+)", block):
                if not crystal and (key == "staryu" or code == "LOVELY_KISS"
                                    or (code == "CHARM" and key in {"bulbasaur", "oddish", "snorlax"})):
                    continue
                methods[key].append([codes[code], "egg", 0])
    # Compare normalized tuples for level, machine, tutor and egg methods.
    move_ids = list(moves)
    csv_learns = {(species[r["pokemon_id"]], move_ids[int(r["move_id"]) - 1],
                   int(r["pokemon_move_method_id"]), int(r["level"]))
                  for r in rows("pokemon_moves") if r["version_group_id"] == group and r["pokemon_id"] in species}
    verified = {(k, r["move_id"], 1, r["level"]) for k, v in details.items() for r in v["level_up"]}
    verified.update((k, move, {"tm": 4, "hm": 4, "egg": 2, "tutor": 3}[kind], 0)
                    for k, records in methods.items() for move, kind, _ in records)
    require(not verified - csv_learns and len(csv_learns - verified) == (0 if crystal else 7), "Learnset mismatch")
    require("HAPPINESS_TO_EVOLVE" in read("engine/pokemon/evolve")
            and re.search(r"HAPPINESS_TO_EVOLVE\s+EQU 220", read("constants/pokemon_data_constants")), "Friendship")
    if crystal:
        tutor = read("maps/GoldenrodCity")
        require(all(token in tutor for token in ("EVENT_BEAT_ELITE_FOUR", "WEDNESDAY", "SATURDAY",
                                                 "checkcoins 4000", "COIN_CASE")), "Crystal tutor")
    areas, absent = locations(edition, read, ids)
    seen = {r[0] for area in areas for entries in area["methods"].values() for r in entries}
    originals = {row["identifier"]: row for row in rows("pokemon_species") if row["id"] in species}
    require({(species[r["evolves_from_species_id"]], k) for k, r in originals.items()
             if r["evolves_from_species_id"] in species} == {(r["from"], r["to"]) for r in edges},
            "Evolution family mismatch")
    for edge in edges:
        parent, child = edge["from"], edge["to"]
        if child not in seen:
            absent[child] = "Evolve " + names[str(list(ids.values()).index(parent) + 1)]
        if parent in absent and absent[parent].startswith("Trade"):
            edge["availability"] = dict(kind="restricted", reason=absent[parent])
    require(seen | absent.keys() == set(ids.values()), "Unaccounted availability")
    require(len(details) == 251 and len(edges) == 122, f"Totals {len(details)} {len(edges)}")
    label = edition.title()
    output.mkdir(parents=True, exist_ok=True)
    write_json(output / "manifest.json", dict(schema_version=2, id=edition, label=label, generation=2,
               name="Pokémon " + label, game_version="Original English " + label, language="en",
               data_revision="1", move_split="type", sections=["pokedex", "details"],
               provenance=f"PokéAPI CSV {REVISION}, historical checks in docs/GEN2.md"))
    write_json(output / "pokemon.json", dict(types=[dict(id=t, name=t.title()) for t in types.values()],
                                           species=catalog, dexes=dexes))
    write_json(output / "details.json", dict(species=details, moves=moves, evolutions=edges))
    write_json(output / "guide.json", dict(schema_version=1, matrix=matrix, move_metadata=meta,
                                          learn_methods=methods, areas=areas, unavailable=absent,
                                          tutor_note="Goldenrod after E4, Wed/Sat. Coin Case + 4000 coins" if crystal
                                          else "No tutor in this edition"))
    compile_pack(output)
    print(edition, len(edges), "evolutions", sum(len(s["level_up"]) for s in details.values()), "levels",
          sum(map(len, methods.values())), "other learns", len(areas), "areas",
          sum(len(v) for a in areas for v in a["methods"].values()), "encounters")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "extra", "pokegold", "pokecrystal"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--output", type=Path, help="Write regenerated packs instead of checking tracked files")
    args = parser.parse_args()
    for root, lock in [(args.source, "firered-inputs"), (args.extra, "firered-guide-inputs")]:
        for name, expected in json.loads((SCRIPTS / (lock + ".json")).read_text()).items():
            require(digest(root / name) == expected, name)

    def rows(name):
        path = name + ".csv"
        root = args.source if (args.source / path).exists() else args.extra
        with (root / path).open(encoding="utf8", newline="") as stream:
            return list(csv.DictReader(stream))

    expected_hashes = json.loads(LOCK.read_text())["sha256"]
    pins = {}
    with TemporaryDirectory() as tmp:
        for edition in ("gold", "silver", "crystal"):
            repo = "pokecrystal" if edition == "crystal" else "pokegold"

            def read(name):
                path = getattr(args, repo) / (name + ".asm")
                key = f"{repo}/{name}.asm"
                pins[key] = digest(path)
                require(pins[key] == expected_hashes[key], key)
                data = re.sub(";[^\n]*", "", path.read_text(encoding="utf8"))
                data = data.replace("PSYCHIC_TYPE", "PSYCHIC")
                return re.sub(r"IF DEF\(_GOLD\)(.*?)ELIF DEF\(_SILVER\)(.*?)ENDC",
                              lambda m: m[1 if edition == "gold" else 2], data, flags=re.S)

            output = (args.output or Path(tmp)) / edition
            generate(edition, rows, read, output)
            (output / "POKEAPI-LICENSE.md").write_bytes((args.source / "LICENSE.md").read_bytes())
            if not args.output:
                for path in output.iterdir():
                    require(path.read_bytes() == (ROOT / "data" / edition / path.name).read_bytes(), str(path))
    require(pins == expected_hashes, "Reference input drift")


if __name__ == "__main__":
    main()
