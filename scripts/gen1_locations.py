"""Normalize verified Kanto slot tables and scripted acquisitions."""
import re
from collections import Counter, defaultdict
from compile_guide import require


def label(key):
    # Normalize both map filenames and fishing constants before grouping.
    name = re.sub(r"(?<=[a-z])(?=[A-Z0-9])", " ", key).replace("_", " ")
    return " ".join(w.upper() if any(c.isdigit() for c in w) else w.title() for w in name.split())


def fishing(read, yellow):
    source = read("data/wild/super_rod")
    if yellow:
        thresholds = re.findall(r"cp (\d+) percent", read("engine/items/super_rod"))
        require(thresholds == ["40", "70", "90"], "Yellow fishing slots")
        for line in re.findall(r"^\s*db (\w+,.*)", source, re.M):
            area, *fields = map(str.strip, line.split(","))
            require(len(fields) == 8, area)
            yield label(area), list(zip(fields[::2], map(int, fields[1::2]), [40, 30, 20, 10]))
    else:
        require("and %11" in read("engine/items/item_effects"), "Red/Blue rod selection")
        for area, group in re.findall(r"dbw (\w+),\s+\.(Group\d+)", source):
            block = source.split("." + group + ":")[1].split(".Group")[0]
            size = int(re.search(r"db (\d+)", block)[1])
            entries = re.findall(r"db\s+(\d+),\s+(\w+)", block)
            require(len(entries) == size and 1 <= size <= 4, group)
            yield label(area), [(code, int(level), 1) for level, code in entries]


def csv_areas(edition, rows, species):
    version, = [r["id"] for r in rows("versions") if r["identifier"] == edition]
    places = {r["id"]: r["identifier"] for r in rows("locations")}
    names = {}
    for r in rows("location_areas"):
        name = places[r["location_id"]].removeprefix("kanto-")
        name = name.replace("sea-route-", "route-").replace("victory-road-2", "victory-road")
        part = "" if name == "route-2" else r["identifier"]
        if name == "safari-zone":
            part = "center" if part == "middle" else part.split("-")[-1]
        if name == "rock-tunnel":
            part = {"b1f": "1f", "b2f": "b1f"}.get(part, part)
        if part == "ss-anne-dock":
            name, part = "vermilion-dock", ""
        names[r["id"]] = label((name + "-" + part).strip("-").replace("-", "_").upper())
    slots = {r["id"]: r for r in rows("encounter_slots")}
    wild = defaultdict(Counter)
    fish = set()
    for r in rows("encounters"):
        if r["version_id"] != version:
            continue
        area = names[r["location_area_id"]]
        slot = slots[r["encounter_slot_id"]]
        method = slot["encounter_method_id"]
        if method == "2":
            fish.add(area)
        if method in ("1", "5"):
            require(r["min_level"] == r["max_level"], area)
            weight = {20: 51, 15: 39, 10: 25, 5: 13, 4: 11, 1: 3}[int(slot["rarity"])]
            wild[area, "Land" if method == "1" else "Surf"][species[r["pokemon_id"]], int(r["min_level"])] += weight
    return wild, fish


def locations(edition, read, ids, rows, species):
    wild, fish = csv_areas(edition, rows, species)
    yellow = edition == "yellow"
    areas = defaultdict(dict)

    def add(area, method, code, level, note="", rate=0):
        areas[area].setdefault(method, []).append([ids[code], level, level, rate, note])

    def slots(area, method, entries, denominator):
        require(method not in areas[area], (area, method))
        counts = Counter()
        for code, level, weight in entries:
            counts[code, level] += weight
        require(sum(counts.values()) == denominator, (area, method, counts))
        if denominator == 256:
            facts = {(ids[m], level): weight for (m, level), weight in counts.items()}
            require(facts == wild.pop((area, method)), (area, method))
        for (code, level), weight in counts.items():
            note = f"{weight}/{denominator} slots" if denominator != 100 else ""
            add(area, method, code, level, note, round(100 * weight / denominator))

    weights = list(map(int, re.findall(r"wild_chance\s+(\d+)", read("data/wild/probabilities"))))
    require(len(weights) == 10 and sum(weights) == 256, "Wild distribution")
    source = read("data/wild/grass_water")
    for name in re.findall(r'INCLUDE "data/wild/maps/(\w+)\.asm"', source):
        if name == "nothing":
            continue
        table = read("data/wild/maps/" + name)
        maps = ["Route 19", "Route 20"] if name == "SeaRoutes" else [label(name)]
        require(source.count("dw " + name + "WildMons") == len(maps), name)
        for terrain, method in (("grass", "Land"), ("water", "Surf")):
            part = re.search(r"def_" + terrain + r"_wildmons (\d+)(.*?)end_" + terrain + "_wildmons", table, re.S)
            if not int(part[1]):
                continue
            pairs = re.findall(r"db\s+(\d+),\s+(\w+)", part[2])
            entries = [(code, int(level), weight) for (level, code), weight in zip(pairs, weights, strict=True)]
            for area in maps:
                slots(area, method, entries, 256)

    require("lb bc, 5, MAGIKARP" in read("engine/items/item_effects"), "Old Rod")
    good = re.findall(r"db\s+(\d+),\s+(\w+)", read("data/wild/good_rod"))
    for area, entries in fishing(read, yellow):
        # A Super Rod group alone does not establish reachable water.
        if area not in fish:
            continue
        fish.remove(area)
        add(area, "Old Rod", "MAGIKARP", 5, rate=100)
        slots(area, "Good Rod", [(m, int(n), 50) for n, m in good], 100)
        slots(area, "Super Rod", entries, 100 if yellow else len(entries))

    require(not wild and not fish, (wild, fish))
    trades = re.findall(r"npctrade (\w+),\s+(\w+),.*?; used in (\w+)", read("data/events/trades"))
    require(len(trades) == (7 if yellow else 9), "NPC trades")
    for wanted, offered, area in trades:
        note = "Give " + ids[wanted].replace("-", " ").title()
        if offered == "MACHOKE":
            note += ". Evolves into Machamp."
            add(label(area), "Trade evolution", "MACHAMP", 0, "Give Cubone for Machoke")
        add(label(area), "NPC trade", offered, 0, note)
    for code, level in re.findall(r"db (\w+),\s+(\d+)", read("data/events/prize_mon_levels")):
        add("Celadon Game Corner", "Prize", code, int(level))
    for name in ("PowerPlant", "SeafoamIslandsB4F", "VictoryRoad2F", "CeruleanCaveB1F"):
        data = read("data/maps/objects/" + name)
        records = re.findall(r"object_event .*, (VOLTORB|ELECTRODE|MEWTWO|MOLTRES|ARTICUNO|ZAPDOS), (\d+)", data)
        require(records, name)
        for code, level in dict.fromkeys(records):
            add(label(name), "Static", code, int(level), "After League" if code == "MEWTWO" else "")
    for route in ("Route12", "Route16"):
        data = read("scripts/" + route)
        require("ld a, SNORLAX" in data and "ld a, 30" in data, route)
        add(label(route), "Poke Flute", "SNORLAX", 30)
    for name, area in [("MtMoonPokecenter_2" if yellow else "MtMoonPokecenter", "Mt Moon Center"),
                       ("CeladonMansionRoofHouse", "Celadon Mansion Roof"), ("SilphCo7F", "Silph Co 7F")] + (
                       [("Route24", "Route 24"), ("VermilionCity_2", "Vermilion City"),
                        ("CeruleanMelaniesHouse", "Cerulean City")] if yellow else []):
        data = read("scripts/" + name)
        code, level = re.search(r"lb bc, (\w+), (\d+)\s+call GivePokemon", data).groups()
        note = ""
        if code == "BULBASAUR":
            require("cp 147" in data and "wPikachuHappiness" in data, name)
            note = "Pikachu happiness 147+"
        if code == "SQUIRTLE":
            require("BIT_THUNDERBADGE" in data, name)
            note = "Need Thunder Badge"
        add(area, "Purchase" if code == "MAGIKARP" else "Gift", code, int(level), note)
    require("ld c, 30" in read("scripts/CinnabarLabFossilRoom"), "Fossils")
    for item, code in [("Dome Fossil", "KABUTO"), ("Helix Fossil", "OMANYTE"), ("Old Amber", "AERODACTYL")]:
        add("Cinnabar Lab Fossil Room", "Revive", code, 30, item)
    dojo = read("scripts/FightingDojo")
    for code in ("HITMONLEE", "HITMONCHAN"):
        require(code in dojo and "ld c, 30" in dojo, code)
        add("Saffron Fighting Dojo", "Choose one", code, 30)
    starters = re.findall(r"DEF STARTER\d* EQU (\w+)", read("constants/pokemon_constants"))
    require(len(starters) == (1 if yellow else 3) and "ld a, 5" in read("scripts/OaksLab"), "Starters")
    if yellow:
        require(re.search(r"call CheckEvolveWithUsedStone.*?callfar IsThisPartyMonStarterPikachu.*?RefusingText",
                          read("engine/items/item_effects"), re.S), "Yellow starter")
    for code in starters:
        add("Pallet Town", "Starter", code, 5, "Refuses Thunder Stone" if yellow else "Choose one")

    absent = {"mew": "Event or trade only"}
    trades_only = {
        "red": "bellsprout magmar meowth pinsir sandshrew vulpix",
        "blue": "ekans electabuzz growlithe mankey oddish scyther",
        "yellow": "ekans electabuzz jynx koffing magmar meowth weedle",
    }
    for key in trades_only[edition].split():
        absent[key] = "Trade from another edition"
    if yellow:
        absent["raichu"] = "Trade or evolve a traded Pikachu"
    return [dict(id=k.lower().replace(" ", "-"), name=k, methods=areas[k]) for k in sorted(areas)], absent
