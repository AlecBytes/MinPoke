"""Verify machine and tutor sources against the pinned disassemblies.

The extractor finds every TM, HM and tutor grant in the game scripts. Each one
must match exactly one row in source_labels.py, so missing and invented sources
both fail. Without --write the tracked data/<game>/sources.json must be current.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re

from compile_guide import DEFAULT_PACKS, compile_pack, require
from source_labels import EXCLUDED, LABELS, UNAVAILABLE

LOCK = Path(__file__).with_name("move-sources-reference.json")
GEN1_FILES = ("scripts/*.asm", "data/maps/objects/*.asm", "data/items/marts.asm", "data/items/tm_prices.asm",
              "data/events/prizes.asm", "data/pokemon/base_stats/*.asm", "constants/item_constants.asm")
GEN2_FILES = ("maps/*.asm", "data/items/marts.asm", "data/items/attributes.asm", "data/items/catch_rate_items.asm",
              "constants/item_constants.asm", "engine/link/link.asm")
GEN3_FILES = ("data/maps/*/scripts.inc", "data/maps/*/map.json", "data/scripts/*.inc",
              "src/battle_script_commands.c")
REPOSITORIES = {
    "pokered": GEN1_FILES, "pokeyellow": GEN1_FILES, "pokegold": GEN2_FILES, "pokecrystal": GEN2_FILES,
    "pokeruby": (*GEN3_FILES, "data/item_ball_scripts.inc", "src/data/items_en.h"),
    "pokeemerald": (*GEN3_FILES, "src/data/items.h", "src/data/lilycove_lady.h", "src/trainer_hill.c",
                    "src/field_specials.c", "include/constants/tms_hms.h"),
    "pokefirered": (*GEN3_FILES, "src/data/items.json", "src/field_specials.c"),
}
EDITIONS = {"red": "pokered", "blue": "pokered", "yellow": "pokeyellow", "gold": "pokegold", "silver": "pokegold",
            "crystal": "pokecrystal", "ruby": "pokeruby", "sapphire": "pokeruby", "emerald": "pokeemerald",
            "firered": "pokefirered", "leafgreen": "pokefirered"}
CURRENCIES = {"shop": "money", "coins": "coins"}
GB_MACHINE = re.compile(r"(?<![A-Z0-9_])(?:TM|HM)_[A-Z]")


class Reference:
    def __init__(self, root, name):
        self.files = {}
        digest = hashlib.sha256()
        for pattern in REPOSITORIES[name]:
            paths = sorted(root.glob(pattern), key=lambda path: path.relative_to(root).as_posix())
            require(bool(paths), f"{name} lacks {pattern}")
            for path in paths:
                content = path.read_bytes().replace(b"\r\n", b"\n")
                relative = path.relative_to(root).as_posix()
                digest.update(f"{relative}\0{len(content)}\0".encode() + content)
                self.files[relative] = content.decode("utf-8")
        self.digest = digest.hexdigest()

    def lines(self, prefix):
        """Yield the path, index, line and all lines, without comments."""
        for path, content in self.files.items():
            if path.startswith(prefix) and path.endswith((".asm", ".inc")):
                lines = [re.sub(r"\s*(;|@ ).*", "", line).strip() for line in content.split("\n")]
                for i, line in enumerate(lines):
                    yield path, i, line, lines


class Grants(dict):
    def add(self, place, reward, kind, cost=0, currency=""):
        if (place, reward, kind) not in EXCLUDED:
            value = (kind, cost, currency or CURRENCIES.get(kind, ""))
            require(self.setdefault((place, reward), value) == value, f"Conflicting grant: {place} {reward}")


def nearby(lines, pattern, message):
    for line in lines:
        match = re.search(pattern, line)
        if match:
            return match[1]
    raise ValueError(message)


def move_id(constant):
    return constant.lower().replace("_", "-")


def gb_machines(reference):
    """Map item names to machine codes using the order of the constants."""
    content = reference.files["constants/item_constants.asm"]
    return {f"{kind.upper()}_{name}": f"{kind.upper()}{i:02}" for kind in ("tm", "hm")
            for i, name in enumerate(re.findall(rf"^\tadd_{kind} (\w+)", content, re.M), 1)}


def gen1(reference):
    grants, machines = Grants(), gb_machines(reference)
    prices = [int(n) * 1000 for n in
              re.findall(r"^\tnybble (\d)", reference.files["data/items/tm_prices.asm"], re.M)]
    require(len(prices) == 50, "TM price table changed")
    for path, _, line, _ in reference.lines("scripts/"):
        if not GB_MACHINE.search(line):
            continue
        match = re.match(r"(?:lb bc, |ld a, )((?:TM|HM)_\w+)", line)
        if match:
            grants.add(Path(path).stem.removesuffix("_2"), machines[match[1]], "gift")
        else:  # The robbed house only checks whether TM28 is in the bag.
            require(line == "ld b, TM_DIG", f"Unclassified {path}: {line}")
    for path, _, line, _ in reference.lines("data/maps/objects/"):
        match = re.match(r"object_event .*, ((?:TM|HM)_\w+)$", line)
        if match:
            grants.add(Path(path).stem, machines[match[1]], "found")
        else:
            require(not GB_MACHINE.search(line), f"Unclassified {path}: {line}")
    label = ""
    for _, _, line, _ in reference.lines("data/items/marts.asm"):
        label = line if line.endswith("::") else label
        for item in re.findall(r"\b(?:TM|HM)_\w+", line):
            code = machines[item]
            grants.add(label.split("Clerk")[0], code, "shop", prices[int(code[2:]) - 1])
    prizes = reference.files["data/events/prizes.asm"]
    items = re.findall(r"^\tdb (TM_\w+)", prizes, re.M)
    costs = re.findall(r"bcd2 (\d+)", prizes.split("PrizeMenuTMsCost:")[1])
    require(len(items) == len(costs) == 3, "Game Corner prizes changed")
    for item, cost in zip(items, costs):
        grants.add("PrizeRoom", machines[item], "coins", int(cost))
    return grants


def held_machines(reference, kanto):
    """Find Gen I species whose catch rate byte is a Gen II TM item ID."""
    items = {int(value, 16): name for name, value in re.findall(
        r"^\tadd_tm (\w+)\s*; ([0-9a-f]{2})$", reference.files["constants/item_constants.asm"], re.M)}
    require(len(items) == 50, "TM item IDs changed")
    converted = {int(value, 16) for value in
                 re.findall(r"db ITEM_([0-9A-F]{2}),", reference.files["data/items/catch_rate_items.asm"])}
    require("TimeCapsule_ReplaceTeruSama:" in reference.files["engine/link/link.asm"], "Held item conversion moved")
    machines = gb_machines(reference)
    result = {}
    for path, content in kanto.files.items():
        match = re.search(r"^\tdb (\d+) ; catch rate", content, re.M) if "/base_stats/" in path else None
        if match and int(match[1]) in items and int(match[1]) not in converted:
            result.setdefault(machines["TM_" + items[int(match[1])]], set()).add(Path(path).stem)
    return result


def gen2(reference, kanto, yellow):
    grants, machines = Grants(), gb_machines(reference)
    prices = {code: int(price) for code, price in re.findall(
        r"^; (TM\d\d)\n\titem_attribute (\d+),", reference.files["data/items/attributes.asm"], re.M)}
    require(len(prices) == 50, "Item prices changed")
    for path, i, line, lines in reference.lines("maps/"):
        place = Path(path).stem
        match = re.match(r"(verbosegiveitem|giveitem|itemball) ((?:TM|HM)_\w+)", line)
        if match and any(following.startswith("takecoins") for following in lines[i:i + 4]):
            constant = nearby(lines[i:i + 4], r"^takecoins (\w+)", "Coin price missing")
            cost = nearby(lines, rf"^DEF {constant}\s+EQU (\d+)", "Coin constant missing")
            grants.add(place, machines[match[2]], "coins", int(cost))
        elif match:
            grants.add(place, machines[match[2]], "found" if match[1] == "itemball" else "gift")
        elif GB_MACHINE.search(line):
            require(line.startswith("getitemname "), f"Unclassified {path}: {line}")
        match = re.match(r"setval MOVETUTOR_(\w+)", line)
        if match:
            require("takecoins 4000" in lines, "Tutor price changed")
            grants.add(place, move_id(match[1]), "tutor", 4000, "coins")
    label = ""
    for _, _, line, _ in reference.lines("data/items/marts.asm"):
        match = re.match(r"Mart(\w+?)\d?:$", line)
        label = match[1] if match else label
        match = re.match(r"db ((?:TM|HM)_\w+)", line)
        if match:
            code = machines[match[1]]
            grants.add(label, code, "shop", prices[code])
    held = held_machines(reference, kanto)
    require(held == held_machines(reference, yellow) == {
        "TM09": {"abra"}, "TM33": {"goldeen", "horsea", "krabby", "staryu"}, "TM43": {"nidoranf", "nidoranm"},
    }, f"Time Capsule items changed: {held}")
    for code in held:
        grants.add("TimeCapsule", code, "trade")
    return grants


def gen3(reference):
    grants, names = Grants(), {}
    header = reference.files.get("include/constants/tms_hms.h", "")
    for kind in ("TM", "HM"):
        block = re.search(rf"FOREACH_{kind}\(F\)(.*?)\n\n", header, re.S)
        names.update({f"{kind}_{name}": f"{kind}{i:02}"
                      for i, name in enumerate(re.findall(r"F\((\w+)\)", block[1]) if block else (), 1)})

    def machine(item):
        item = item.removeprefix("ITEM_")
        return names[item] if item in names else re.fullmatch(r"((?:TM|HM)\d\d)\w*", item)[1]

    def array(path, name):
        match = re.search(rf"{name}\[\] =\s*\{{(.*?)\n\}};", reference.files.get(path, ""), re.S)
        return [machine(item) for item in re.findall(r"ITEM_(?:TM|HM)\w+", match[1])] if match else []

    table = reference.files.get("src/data/items.json")
    if table:
        prices = {row["itemId"][5:]: row["price"] for row in json.loads(table)["items"]
                  if re.fullmatch(r"ITEM_TM\d\d", row["itemId"])}
    else:
        table = reference.files.get("src/data/items_en.h") or reference.files["src/data/items.h"]
        prices = {code: int(price) for code, price in re.findall(
            r'name = _\("(TM\d\d)"\).*?price = (\d+)', table, re.S)}
    require(len(prices) == 50, "Item prices changed")

    maps = {path.split("/")[2]: json.loads(content) for path, content in reference.files.items()
            if path.endswith("map.json")}
    balls = {event["script"]: place for place, data in maps.items() for event in data.get("object_events") or ()
             if "script" in event}
    for place, data in maps.items():
        for event in data.get("bg_events") or ():
            if re.match(r"ITEM_(TM|HM)", event.get("item", "")):
                grants.add(place, machine(event["item"]), "hidden")

    label, tutors = "", {}
    for path, i, line, lines in reference.lines("data/"):
        if path.endswith("/debug.inc"):
            continue
        match = re.match(r"(\w+)::", line)
        label = match[1] if match else "" if line == "end" else label
        place = path.split("/")[2] if path.startswith("data/maps/") else ""
        if path.endswith("/secret_power_tm.inc"):
            place = "SecretPower"
        match = re.match(r"setvar VAR_0x8005, (?:MOVETUTOR|TUTOR_MOVE)_(\w+)", line)
        if match:
            tutors[label] = move_id(match[1])
        match = re.search(r"\bITEM_(?:TM|HM)(?:_[A-Z]|\d)\w*", line)
        if not match:
            continue
        if not place and not label:
            continue  # Leftover script that nothing can reference.
        code, command = machine(match[0]), line.split()[0]
        if command in ("giveitem", "giveitem_msg") or line.startswith("setvar VAR_0x8009,"):
            grants.add(place, code, "gift")
        elif command == "finditem":
            require(place or label in balls, f"Item ball is not placed: {label}")
            grants.add(place or balls[label], code, "found")
        elif command == ".2byte":
            grants.add(place, code, "shop", prices[code])
        elif command == "additem":
            amount = nearby(lines[i - 1:i], r"^removecoins (\w+)", "Coin price missing")
            if not amount.isdigit():
                amount = nearby(lines, rf"^\.set {amount},\s*(\d+)", "Coin constant missing")
            grants.add(place, code, "coins", int(amount))
        elif line.startswith("setvar VAR_TEMP_1,"):
            amount = nearby(lines[i + 1:i + 2], r"^setvar VAR_TEMP_2, (\d+)", "Coin price missing")
            grants.add(place, code, "coins", int(amount))
        else:  # Mauville prize menus copy the item ID before the coin check.
            require(command in ("checkitemspace", "bufferitemname") or line.startswith("setvar VAR_0x8004,"),
                    f"Unclassified {path}: {line}")

    for label, move in tutors.items():
        pattern = re.compile(rf"\b{label}\b")
        places = {path.split("/")[2] for path, content in reference.files.items()
                  if path.startswith("data/maps/") and pattern.search(content)}
        require(len(places) == 1, f"Tutor location is ambiguous: {label} {places}")
        grants.add(places.pop(), move, "tutor")

    for place, name in (("Pickup", "sPickupItems"), ("PickupRare", "sRarePickupItems")):
        for code in array("src/battle_script_commands.c", name):
            grants.add(place, code, "pickup")
    specials = reference.files.get("src/field_specials.c", "")
    for move in re.findall(r"gSpecialVar_0x8005 = MOVETUTOR_(\w+);", specials):
        grants.add("TwoIsland_CapeBrink_House", move_id(move), "tutor")
    lounge = reference.files.get("data/maps/BattleFrontier_Lounge7/scripts.inc")
    if lounge:
        moves = [move for block in re.findall(r"sBattleFrontier_TutorMoves\d\[\] =\s*\{(.*?)\};", specials, re.S)
                 for move in re.findall(r"MOVE_(\w+)", block)]
        costs = re.findall(r"setvar VAR_0x8008, (\d+)", lounge)
        require(len(moves) == len(costs) == 20, "Battle Frontier tutors changed")
        for move, cost in zip(moves, costs):
            grants.add("BattleFrontier_Lounge7", move_id(move), "tutor", int(cost), "bp")
        for code in array("src/data/lilycove_lady.h", "sQuizLadyPrizes"):
            grants.add("QuizLady", code, "prize")
        # The reference documents which fixed list each mode selects.
        for item in re.findall(r"//\s+- (ITEM_TM\w+)\s+\(", reference.files["src/trainer_hill.c"]):
            grants.add("TrainerHill", machine(item), "prize")
    return grants


def build(pack, grants):
    """Join labels with grants and return the edition's source document."""
    edition = pack.name
    guide = json.loads((pack / "guide.json").read_text(encoding="utf-8"))
    areas = {area["id"] for area in guide["areas"]}
    machines, tutors = {}, set()
    for rows in guide["learn_methods"].values():
        for move, method, value in rows:
            if method in ("tm", "hm"):
                machines[f"{method.upper()}{value:02}"] = move
            elif method == "tutor":
                tutors.add(move)

    remaining, sources = dict(grants), {}
    for line in LABELS[edition].split("\n"):
        if not line:
            continue
        location, rewards, kind, place, area, detail, *repeat = line.split("|")
        area = "area-" + area if area.isdigit() else area
        require(not area or area in areas, f"{edition}: unknown area {area}")
        default = "repeatable" if kind in ("shop", "coins", "pickup", "trade", "prize") else "once"
        for reward in rewards.split(","):
            require((location, reward) in remaining, f"{edition}: unsupported label {location} {reward}")
            found, cost, currency = remaining.pop((location, reward))
            require(kind == found or (kind, found) == ("gym", "gift"), f"{edition}: {location} {reward} is {found}")
            free = kind == "tutor" and not cost and not detail.startswith("Costs")
            sources.setdefault(reward if kind == "tutor" else machines[reward], []).append({
                "kind": kind, "place": place, "area": area or None, "detail": f"{detail} Free.".strip() if free else detail,
                "cost": cost, "currency": currency or None, "repeat": repeat[0] if repeat else default,
            })
    require(not remaining, f"{edition}: unlabelled grants {sorted(remaining)}")
    unavailable = UNAVAILABLE.get(edition, {})
    rows = [row for entries in sources.values() for row in entries]
    print(f"{edition}: {len(machines)} machines, {len(tutors)} tutor moves, {len(rows)} sources, "
          f"{sum(row['area'] is not None for row in rows)} area links, unavailable: {', '.join(unavailable) or 'none'}")
    return {"schema_version": 1, "unavailable": unavailable, "sources": dict(sorted(sources.items()))}


def serialize(document):
    entries = []
    for move, rows in document["sources"].items():
        body = ",\n".join("      " + json.dumps(row, ensure_ascii=False) for row in rows)
        entries.append(f'    "{move}": [\n{body}\n    ]')
    return "\n".join(["{", '  "schema_version": 1,', f'  "unavailable": {json.dumps(document["unavailable"])},',
                      '  "sources": {', ",\n".join(entries), "  }", "}", ""]).encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in REPOSITORIES:
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--write", action="store_true", help="Replace the tracked source tables")
    args = parser.parse_args()
    references = {name: Reference(getattr(args, name), name) for name in REPOSITORIES}
    digests = {name: reference.digest for name, reference in references.items()}
    require(digests == json.loads(LOCK.read_text(encoding="utf-8"))["sha256"],
            "Reference input drift: " + json.dumps(digests, indent=4))
    grants = {}
    for name, reference in references.items():
        if name in ("pokered", "pokeyellow"):
            grants[name] = gen1(reference)
        elif name in ("pokegold", "pokecrystal"):
            grants[name] = gen2(reference, references["pokered"], references["pokeyellow"])
        else:
            grants[name] = gen3(reference)
    for pack in DEFAULT_PACKS:
        content = serialize(build(pack, grants[EDITIONS[pack.name]]))
        path = pack / "sources.json"
        if args.write:
            path.write_bytes(content)
        require(path.is_file() and path.read_bytes() == content, f"Stale source table: {path}")
        compile_pack(pack)  # Checks references, text limits and machine coverage.


if __name__ == "__main__":
    main()
