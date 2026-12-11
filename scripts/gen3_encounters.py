"""Read factual Gen III wild encounter tables for a single edition."""

from collections import Counter, defaultdict
import json

from verify_firered_details import identifier


def encounter_signature(entries):
    return tuple(sorted((species, low, high, chance) for (species, low, high), chance in entries.items()))


def reference_wild(path, suffix):
    data = json.loads(path.read_text(encoding="utf-8"))
    group, = (group for group in data["wild_encounter_groups"] if group["for_maps"])
    methods = {"land_mons": "walk", "water_mons": "surf", "rock_smash_mons": "rock-smash"}
    fields = {field["type"]: field for field in group["fields"]}
    result = defaultdict(dict)
    for entry in group["encounters"]:
        if suffix and not entry["base_label"].endswith("_" + suffix):
            continue
        for field_id, field in fields.items():
            if field_id not in entry:
                continue
            slots = entry[field_id]["mons"]
            groups = field.get("groups")
            if groups is None:
                groups = {methods[field_id]: list(range(len(slots)))}
            for method, indexes in groups.items():
                values = Counter()
                for i in indexes:
                    row = slots[i]
                    values[(identifier(row["species"][8:]), row["min_level"],
                            row["max_level"])] += field["encounter_rates"][i]
                name = method.replace("_", "-")
                map_id = (entry["map"], entry["base_label"])
                if map_id in result[name]:
                    raise ValueError(f"Duplicate encounter table: {map_id} ({name})")
                result[name][map_id] = encounter_signature(values)
    return result
