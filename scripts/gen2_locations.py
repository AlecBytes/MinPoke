"""Verify nominal slot weights within one area, method, time and event context."""
import re
from collections import Counter, defaultdict
from compile_guide import require


def compact(name):
    return name.replace("_", "").lower()


def fish_tables(read):
    source, times = read("data/wild/fish").split("TimeFishGroups:")
    times = re.findall(r"db\s+(\w+),\s+(\d+),\s+(\w+),\s+(\d+)", times)
    tables = {}
    for group, rod, block in re.findall(r"\.(\w+)_(Old|Good|Super):([^.]+)", source):
        if group == "Qwilfish_NoSwarm":
            continue
        variants = []
        for shift in (0, 2):
            entries = []
            previous = 0
            for threshold, slot in re.findall(r"db\s+(\d+) percent[^,]*,\s*(.*)", block):
                if slot.startswith("time_group"):
                    code, level = times[int(slot.split()[1])][shift:shift + 2]
                else:
                    code, level = map(str.strip, slot.split(","))
                entries.append((code, int(level), int(threshold) - previous))
                previous = int(threshold)
            require(previous == 100, group)
            variants.append(entries)
        tables[compact(group), rod] = variants
    for rod in ("Old", "Good", "Super"):
        tables["qwilfishnoswarm", rod] = tables["qwilfish", rod]
    return tables


def locations(edition, read, ids):
    crystal = edition == "crystal"
    areas = defaultdict(dict)

    def add(area, method, code, level=0, note="", rate=0, high=None):
        areas[area].setdefault(method, []).append([ids[code], level, high or level, rate, note])

    def slots(area, method, entries, note=""):
        weights = Counter()
        for code, level, rate in entries:
            weights[code, level] += rate
        require(sum(weights.values()) == 100 and method not in areas[area], (area, method))
        for (code, level), rate in weights.items():
            add(area, method, code, level, note, rate)

    probabilities = list(map(int, re.findall(r"mon_prob\s+(\d+),", read("data/wild/probabilities"))))
    require(probabilities == [30, 60, 80, 90, 95, 99, 100, 60, 90, 100], "Wild slots")
    water = []
    for region in ("johto", "kanto", "swarm"):
        for terrain in ("grass", "water"):
            land = terrain == "grass"
            prefix = "Swarm " if region == "swarm" else ""
            source = read("data/wild/" + region + "_" + terrain)
            parts = re.split(r"(?:def_\w+_wildmons|map_id) (\w+)", source)
            for area, body in zip(parts[1::2], parts[2::2]):
                data = re.findall(r"db\s+(\d+),\s+(\w+)", body)
                require(len(data) == (21 if land else 3), (area, len(data)))
                if not land and not prefix:
                    water.append(area)
                rates = [30, 30, 20, 10, 5, 4, 1] if land else [60, 30, 10]
                for i, method in enumerate(["Land morning", "Land day", "Land night"] if land else ["Surf"]):
                    entries = [(code, int(level), rate) for (level, code), rate in zip(data[7*i:], rates)]
                    slots(area, prefix + method, entries, "Solve a puzzle" if area.endswith("INNER_CHAMBER") else "")

    groups = {compact(k): compact(v) for k, v in re.findall(
        r"^\s*map (\w+),.*FISHGROUP_(\w+)", read("data/maps/maps"), re.M)}
    fish = fish_tables(read)
    for area in water:
        group = groups[compact(area)]
        if group == "none":
            continue
        variants = [group] + ([group + "swarm"] if group in ("qwilfish", "remoraid") else [])
        for variant in variants:
            for rod in ("Old", "Good", "Super"):
                day, night = fish[variant, rod]
                name = ("Swarm " if variant != group else "") + rod + " Rod"
                if day == night:
                    slots(area, name, day)
                else:
                    slots(area, name + " morn/day", day)
                    slots(area, name + " night", night)

    # Gold/Silver's map assignments include a city set rejected by the engine.
    engine = read("engine/events/treemons")
    require(("cp NUM_TREEMON_SETS - 2" in engine) == (not crystal), "Tree group cutoff")
    trees = read("data/wild/treemons")
    for area, group in re.findall(r"treemon_map (\w+),\s+TREEMON_SET_(\w+)", read("data/wild/treemon_maps")):
        if group == "NONE" or (not crystal and group in {"CITY", "UNUSED"}):
            continue
        body = trees.split("TreeMonSet_" + group.title() + ":")[1].split("TreeMonSet_")[0]
        names = ["Rock Smash"] if group == "ROCK" else ["Headbutt common", "Headbutt rare"]
        for method, block in zip(names, body.split("db -1")[:-1], strict=True):
            slots(area, method, [(code, int(level), int(rate)) for rate, code, level in
                                re.findall(r"db\s+(\d+),\s+(\w+),\s+(\d+)", block)])
    for rate, code, low, high in re.findall(r"db\s+(\d+),\s+(\w+),\s+(\d+),\s+(\d+)",
                                           read("data/wild/bug_contest_mons")):
        add("NATIONAL_PARK", "Bug Contest", code, int(low), "Tue/Thu/Sat", int(rate), int(high))
    for area in re.findall(r"roam_map (ROUTE_\d+),", read("data/wild/roammon_maps")):
        for code in ["RAIKOU", "ENTEI"] + ([] if crystal else ["SUICUNE"]):
            add(area, "Roaming", code, 40, "After Burned Tower")

    trades = ["GOLDENROD_DEPT_STORE_5F", "VIOLET_CITY", "OLIVINE_CITY", "BLACKTHORN_CITY",
              "PEWTER_CENTER", "ROUTE_14", "POWER_PLANT"]
    pairs = re.findall(r"npctrade \w+,\s+(\w+),\s+(\w+),", read("data/events/npc_trades"))
    for area, (wanted, offered) in zip(trades[:6 + crystal], pairs, strict=True):
        add(area, "NPC trade", offered, note="Give " + ("female " if wanted == "DRAGONAIR" else "")
            + wanted.title())
    for path, area, method in [
        ("ElmsLab", "NEW_BARK_TOWN", "Starter choice"), ("BillsFamilysHouse", "GOLDENROD_CITY", "Bill"),
        ("GoldenrodGameCorner", "GOLDENROD_GAME_CORNER", "Prize"),
        ("CeladonGameCornerPrizeRoom", "CELADON_GAME_CORNER", "Prize"),
        ("MountMortarB1F", "MOUNT_MORTAR_B1F", "Karate King"),
        ("Route35GoldenrodGate", "ROUTE_35_GATE", "Mail errand"),
        ("LakeOfRage", "LAKE_OF_RAGE", "Red Gyarados"), ("Route36", "ROUTE_36", "SquirtBottle"),
        ("TeamRocketBaseB1F", "ROCKET_BASE_B1F", "Trap"), ("TeamRocketBaseB2F", "ROCKET_BASE_B2F", "Static"),
        ("UnionCaveB2F", "UNION_CAVE_B2F", "Friday"), ("VermilionCity", "VERMILION_CITY", "Poke Flute radio"),
        ("TinTowerRoof", "TIN_TOWER_ROOF", "Rainbow Wing"),
        ("WhirlIslandLugiaChamber", "WHIRL_ISLAND_LUGIA_CHAMBER", "Silver Wing"),
    ] + ([("DragonShrine", "DRAGON_SHRINE", "Gift"), ("TinTower1F", "TIN_TOWER_1F", "Clear Bell")]
         if crystal else []):
        records = re.findall(r"(?:givepoke|loadwildmon) (\w+), (\d+)", read("maps/" + path))
        if not crystal and path in ("TinTowerRoof", "WhirlIslandLugiaChamber", "GoldenrodGameCorner"):
            size = len(records) // 2
            records = records[:size] if edition == "gold" else records[size:]
        require(records, path)
        for code, level in dict.fromkeys(records):
            note = "Quiz for ExtremeSpeed" if code == "DRATINI" and crystal else ""
            if code == "HO_OH" and crystal:
                note = "Catch all three beasts"
            add(area, method, code, int(level), note)
    require("giveegg TOGEPI" in read("maps/VioletPokecenter1F")
            and re.search(r"EGG_LEVEL\s+EQU 5\b", read("constants/battle_constants")), "Egg")
    require(re.search(r"ld a, SHUCKLE.*?ld a, 15", read("engine/events/shuckle"), re.S), "Shuckle")
    add("VIOLET_CITY", "Gift egg", "TOGEPI", 5, "Elm's aide")
    add("CIANWOOD_CITY", "On loan", "SHUCKLE", 15)
    if crystal:
        odd = read("data/events/odd_eggs")
        weights = list(map(int, re.findall(r"odd_egg_prob (\d+)", odd)))
        require(sum(weights) == 100 and len(weights) == 14, "Odd Egg")
        for i, code in enumerate("PICHU CLEFFA IGGLYBUFF SMOOCHUM MAGBY ELEKID TYROGUE".split()):
            add("ROUTE_34", "Odd Egg", code, 5, "Day Care, Dizzy Punch", sum(weights[2*i:2*i+2]))

    absent = dict.fromkeys("bulbasaur charmander squirtle omanyte kabuto articuno zapdos moltres mewtwo".split(),
                           "Trade from Gen I")
    absent.update(mew="Event trade only", celebi="Event trade, no US/EU GS Ball")
    for code in "PICHU CLEFFA IGGLYBUFF SMOOCHUM MAGBY ELEKID".split():
        add("ROUTE_34", "Breed at Day Care", code, 5, "Hatch an egg")
    for code in {"gold": "vulpix meowth ledyba delibird skarmory phanpy",
                  "silver": "mankey growlithe spinarak gligar teddiursa mantine",
                  "crystal": "vulpix mankey mareep girafarig remoraid"}[edition].split():
        absent[code] = "Trade from another edition"

    def label(key):
        name = key.replace("SILVER_CAVE", "MT._SILVER").replace("MOUNT_", "MT._")
        return " ".join(word if any(c.isdigit() for c in word) or word in {"SW", "NE", "SE", "NW"}
                        else word.title() for word in name.split("_"))

    return [dict(id=k.lower().replace("_", "-"), name=label(k), methods=areas[k], access="Full access rules unverified")
            for k in sorted(areas, key=label)], absent
