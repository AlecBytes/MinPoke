use serde::de::{Error, MapAccess, Visitor};
use serde::{Deserialize, Deserializer};
use std::collections::{HashMap, HashSet};
use std::fs::File;
use std::io::Read;
use std::path::Path;

const FILE_LIMIT: u64 = 2 * 1024 * 1024;

#[derive(Deserialize)]
pub struct Manifest {
    schema_version: u32,
    id: String,
    pub name: String,
    game_version: String,
    language: String,
    data_revision: String,
    provenance: String,
    sections: Vec<String>,
}

#[derive(Deserialize)]
pub struct Species {
    id: String,
    pub name: String,
    pub types: Vec<String>,
}

#[derive(Deserialize)]
pub struct Entry {
    pub species: String,
    pub number: u16,
}

#[derive(Deserialize)]
pub struct Dex {
    id: String,
    pub name: String,
    pub entries: Vec<Entry>,
}

#[derive(Deserialize)]
struct Dataset {
    types: Vec<TypeName>,
    species: Vec<Species>,
    dexes: Vec<Dex>,
}

#[derive(Deserialize)]
struct TypeName {
    id: String,
    name: String,
}

pub struct Pack {
    pub manifest: Manifest,
    pub types: HashMap<String, String>,
    pub species: HashMap<String, Species>,
    pub dexes: Vec<Dex>,
    pub details: Details,
}

pub const STAT_LABELS: [&str; 6] = [
    "HP",
    "Attack",
    "Defense",
    "Sp. Attack",
    "Sp. Defense",
    "Speed",
];

#[derive(Default, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Details {
    #[serde(default, deserialize_with = "unique_records")]
    pub species: Option<HashMap<String, SpeciesDetails>>,
    #[serde(default, deserialize_with = "unique_records")]
    pub moves: Option<HashMap<String, Move>>,
    pub evolutions: Option<Vec<Evolution>>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SpeciesDetails {
    pub form: Option<String>,
    pub stats: Option<[u16; 6]>,
    pub level_up: Option<Vec<LearnedMove>>,
    pub level_up_unavailable: Option<String>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub struct LearnedMove {
    pub level: u8,
    pub move_id: String,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Move {
    pub name: String,
    pub type_id: Option<String>,
    pub power: Option<u16>,
    pub accuracy: Option<u8>,
    pub pp: Option<u8>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Evolution {
    pub from: String,
    pub to: String,
    pub condition: Condition,
    pub availability: Availability,
}

#[derive(Deserialize, Eq, Hash, PartialEq)]
#[serde(tag = "kind", rename_all = "snake_case", deny_unknown_fields)]
pub enum Condition {
    Level { level: u8, extra: Option<String> },
    Item { item: String },
    Trade { held_item: Option<String> },
    Friendship { minimum: u8, extra: Option<String> },
    Beauty { minimum: u8 },
    Other { label: String },
    Unknown,
}

impl Condition {
    fn valid(&self) -> bool {
        match self {
            Self::Level { level, extra } => (1..=100).contains(level) && optional_text(extra),
            Self::Friendship { minimum, extra } => *minimum > 0 && optional_text(extra),
            Self::Item { item } => valid_text(item),
            Self::Trade { held_item } => optional_text(held_item),
            Self::Beauty { minimum } => *minimum > 0,
            Self::Other { label } => valid_text(label),
            Self::Unknown => true,
        }
    }

    pub fn label(&self) -> String {
        match self {
            Self::Level { level, extra } => match extra {
                Some(extra) => format!("Lv {level} / {extra}"),
                None => format!("Level {level}"),
            },
            Self::Friendship { minimum, extra } => match extra {
                Some(extra) => format!("Level up, friendship {minimum}+, {extra}"),
                None => format!("Level up, friendship {minimum}+"),
            },
            Self::Item { item } => format!("Use {item}"),
            Self::Trade { held_item } => match held_item {
                Some(item) => format!("Trade holding {item}"),
                None => "Trade".into(),
            },
            Self::Beauty { minimum } => format!("Level up, Beauty {minimum}+"),
            Self::Other { label } => label.clone(),
            Self::Unknown => "Method unknown".into(),
        }
    }
}

#[derive(Deserialize, Eq, Hash, PartialEq)]
#[serde(tag = "kind", rename_all = "snake_case", deny_unknown_fields)]
pub enum Availability {
    Available,
    Restricted { reason: String },
    Unavailable { reason: String },
    Unknown,
}

impl Availability {
    pub fn label(&self) -> Option<String> {
        match self {
            Self::Available => None,
            Self::Restricted { reason } => Some(reason.clone()),
            Self::Unavailable { reason } => Some(format!("Unavailable: {reason}")),
            Self::Unknown => Some("Availability unknown".into()),
        }
    }
}

fn optional_text(value: &Option<String>) -> bool {
    value.as_deref().is_none_or(valid_text)
}

fn unique_records<'de, D, T>(deserializer: D) -> Result<Option<HashMap<String, T>>, D::Error>
where
    D: Deserializer<'de>,
    T: Deserialize<'de>,
{
    struct Records<T>(std::marker::PhantomData<T>);

    impl<'de, T: Deserialize<'de>> Visitor<'de> for Records<T> {
        type Value = Option<HashMap<String, T>>;

        fn expecting(&self, formatter: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
            formatter.write_str("records with unique IDs")
        }

        fn visit_unit<E: Error>(self) -> Result<Self::Value, E> {
            Ok(None)
        }

        fn visit_map<M: MapAccess<'de>>(self, mut map: M) -> Result<Self::Value, M::Error> {
            let mut records = HashMap::new();
            while let Some((id, item)) = map.next_entry::<String, T>()? {
                if records.contains_key(&id) {
                    return Err(M::Error::custom(format!("Duplicate record ID {id:?}")));
                }
                records.insert(id, item);
            }
            Ok(Some(records))
        }
    }

    deserializer.deserialize_any(Records(std::marker::PhantomData))
}

impl Details {
    pub fn species(&self, id: &str) -> Option<&SpeciesDetails> {
        self.species.as_ref()?.get(id)
    }

    fn validate(
        &self,
        species: &HashMap<String, Species>,
        types: &HashMap<String, String>,
    ) -> Result<(), String> {
        if let Some(moves) = &self.moves {
            for (id, item) in moves {
                if !valid_id(id)
                    || !valid_text(&item.name)
                    || item
                        .type_id
                        .as_ref()
                        .is_some_and(|id| !types.contains_key(id))
                    || item.power == Some(0)
                    || item.pp == Some(0)
                    || item
                        .accuracy
                        .is_some_and(|value| !(1..=100).contains(&value))
                {
                    return Err(format!("Invalid move {id:?}"));
                }
            }
        }
        if let Some(records) = &self.species {
            for (id, record) in records {
                if !species.contains_key(id)
                    || !optional_text(&record.form)
                    || record.stats.is_some_and(|stats| stats.contains(&0))
                    || !optional_text(&record.level_up_unavailable)
                    || (record.level_up.is_some() && record.level_up_unavailable.is_some())
                {
                    return Err(format!("Invalid detail record for {id:?}"));
                }
                if let Some(learnset) = &record.level_up {
                    let mut seen = HashSet::new();
                    let mut previous = 0;
                    for entry in learnset {
                        if !(1..=100).contains(&entry.level)
                            || entry.level < previous
                            || !seen.insert((entry.level, &entry.move_id))
                            || !self
                                .moves
                                .as_ref()
                                .is_some_and(|m| m.contains_key(&entry.move_id))
                        {
                            return Err(format!("Invalid level-up move for {id:?}"));
                        }
                        previous = entry.level;
                    }
                }
            }
        }
        if let Some(edges) = &self.evolutions {
            let mut seen = HashSet::new();
            for edge in edges {
                if edge.from == edge.to
                    || !species.contains_key(&edge.from)
                    || !species.contains_key(&edge.to)
                    || !edge.condition.valid()
                    || !seen.insert((&edge.from, &edge.to, &edge.condition, &edge.availability))
                    || match &edge.availability {
                        Availability::Restricted { reason }
                        | Availability::Unavailable { reason } => !valid_text(reason),
                        _ => false,
                    }
                {
                    return Err(format!("Invalid evolution {} to {}", edge.from, edge.to));
                }
            }
        }
        Ok(())
    }
}

fn read_json<T: serde::de::DeserializeOwned>(path: &Path) -> Result<T, String> {
    let result = (|| {
        let mut bytes = Vec::new();
        File::open(path)
            .and_then(|f| f.take(FILE_LIMIT + 1).read_to_end(&mut bytes))
            .map_err(|error| error.to_string())?;
        if bytes.len() as u64 > FILE_LIMIT {
            return Err("file exceeds 2 MiB limit".into());
        }
        serde_json::from_slice(&bytes).map_err(|error| error.to_string())
    })();
    result.map_err(|error| format!("{}: {error}", path.display()))
}

fn valid_id(value: &str) -> bool {
    !value.is_empty()
        && value.len() <= 64
        && value.as_bytes()[0].is_ascii_alphanumeric()
        && value
            .bytes()
            .all(|c| c.is_ascii_lowercase() || c.is_ascii_digit() || c == b'-')
}

fn valid_text(value: &str) -> bool {
    !value.trim().is_empty() && value.len() <= 512 && !value.chars().any(char::is_control)
}

impl Pack {
    pub fn load(root: &Path, id: &str) -> Result<Self, String> {
        if !valid_id(id) {
            return Err(format!("Invalid pack ID {id:?}"));
        }
        let dir = root.join(id);
        let manifest: Manifest = read_json(&dir.join("manifest.json"))?;
        let result = (|| {
            if !matches!(manifest.schema_version, 1 | 2) {
                return Err(format!(
                    "Unsupported pack schema {}",
                    manifest.schema_version
                ));
            }
            let has_details = manifest.sections.iter().any(|section| section == "details");
            if has_details && manifest.schema_version < 2 {
                return Err("The details section requires schema 2".into());
            }
            if manifest.id != id
                || ![
                    &manifest.name,
                    &manifest.game_version,
                    &manifest.language,
                    &manifest.data_revision,
                    &manifest.provenance,
                ]
                .into_iter()
                .all(|v| valid_text(v))
                || !manifest.sections.iter().any(|section| section == "pokedex")
            {
                return Err("Invalid manifest identity, metadata, or sections".into());
            }
            let Dataset {
                types: definitions,
                species,
                dexes,
            } = read_json(&dir.join("pokemon.json"))?;
            let mut types = HashMap::new();
            for item in definitions {
                if !valid_id(&item.id)
                    || !valid_text(&item.name)
                    || types.insert(item.id, item.name).is_some()
                {
                    return Err("Invalid or duplicate type definition".into());
                }
            }
            let mut by_id = HashMap::new();
            for item in species {
                if !valid_id(&item.id)
                    || !valid_text(&item.name)
                    || item.types.is_empty()
                    || item.types.iter().collect::<HashSet<_>>().len() != item.types.len()
                    || item.types.iter().any(|id| !types.contains_key(id))
                {
                    return Err(format!(
                        "Invalid species or type reference for {:?}",
                        item.id
                    ));
                }
                let id = item.id.clone();
                if by_id.insert(id.clone(), item).is_some() {
                    return Err(format!("Duplicate species ID {id}"));
                }
            }
            if dexes.is_empty() || dexes.len() > 8 {
                return Err("Pack must contain one to eight dex lists".into());
            }
            let mut dex_ids = HashSet::new();
            for dex in &dexes {
                if !valid_id(&dex.id)
                    || !valid_text(&dex.name)
                    || !dex_ids.insert(&dex.id)
                    || dex.entries.is_empty()
                {
                    return Err(format!("Invalid, empty, or duplicate dex {:?}", dex.id));
                }
                let mut numbers = HashSet::new();
                let mut members = HashSet::new();
                for entry in &dex.entries {
                    if entry.number == 0
                        || !numbers.insert(entry.number)
                        || !members.insert(&entry.species)
                        || !by_id.contains_key(&entry.species)
                    {
                        return Err(format!(
                            "Invalid or duplicate membership in {}: {} #{}",
                            dex.id, entry.species, entry.number
                        ));
                    }
                }
            }
            let details: Details = if has_details {
                read_json(&dir.join("details.json"))?
            } else {
                Details::default()
            };
            details.validate(&by_id, &types)?;
            Ok(Self {
                manifest,
                types,
                species: by_id,
                dexes,
                details,
            })
        })();
        result.map_err(|error: String| format!("{}: {error}", dir.display()))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::fs;

    #[test]
    fn firered_has_expected_dexes_and_historical_types() {
        let pack = Pack::load(Path::new("data"), "firered").unwrap();
        assert_eq!(pack.species.len(), 386);
        assert_eq!(
            pack.dexes
                .iter()
                .map(|dex| dex.entries.len())
                .collect::<Vec<_>>(),
            [151, 386]
        );
        assert!(!pack.types.contains_key("fairy"));
        for (id, expected) in [
            ("clefairy", &["normal"][..]),
            ("magnemite", &["electric", "steel"]),
            ("charizard", &["fire", "flying"]),
            ("gardevoir", &["psychic"]),
        ] {
            assert_eq!(pack.species[id].types, expected);
        }
        assert_eq!(pack.species["nidoran-f"].name, "Nidoran♀");
        assert_eq!(pack.species["nidoran-m"].name, "Nidoran♂");
        assert!(!pack.dexes[0].entries.iter().any(|e| e.species == "deoxys"));
        assert_eq!(pack.dexes[1].entries[385].number, 386);
    }

    #[test]
    fn firered_details_preserve_game_values_and_branch_rules() {
        let pack = Pack::load(Path::new("data"), "firered").unwrap();
        let moves = pack.details.moves.as_ref().unwrap();
        let rules = pack.details.evolutions.as_ref().unwrap();
        assert_eq!((moves.len(), rules.len()), (354, 184));
        for id in pack.species.keys() {
            let record = pack.details.species(id).unwrap();
            assert!(record.stats.is_some());
            assert!(!record.level_up.as_ref().unwrap().is_empty());
        }
        let bulbasaur = pack.details.species("bulbasaur").unwrap();
        assert_eq!(bulbasaur.stats, Some([45, 49, 49, 65, 65, 45]));
        assert_eq!(
            bulbasaur
                .level_up
                .as_ref()
                .unwrap()
                .iter()
                .filter(|m| m.level == 15)
                .map(|m| m.move_id.as_str())
                .collect::<Vec<_>>(),
            ["poison-powder", "sleep-powder"],
        );
        let deoxys = pack.details.species("deoxys").unwrap();
        assert_eq!(deoxys.form.as_deref(), Some("Attack Forme"));
        assert_eq!(deoxys.stats, Some([50, 180, 20, 180, 20, 150]));
        assert_eq!(deoxys.level_up.as_ref().unwrap()[4].move_id, "taunt");
        assert_eq!(moves["tackle"].power, Some(35));
        assert_eq!(moves["tackle"].accuracy, Some(95));
        assert_eq!(moves["swift"].accuracy, None);
        assert_eq!(moves["luster-purge"].power, Some(70));
        assert_eq!(moves["spit-up"].power, None);

        let edge = |from, to| {
            rules
                .iter()
                .find(|edge| edge.from == from && edge.to == to)
                .unwrap()
        };
        for (from, to, level) in [
            ("bulbasaur", "ivysaur", 16),
            ("ivysaur", "venusaur", 32),
            ("charmander", "charmeleon", 16),
            ("charmeleon", "charizard", 36),
            ("squirtle", "wartortle", 16),
            ("wartortle", "blastoise", 36),
        ] {
            assert_eq!(edge(from, to).condition.label(), format!("Level {level}"));
        }
        assert_eq!(
            edge("pikachu", "raichu").condition.label(),
            "Use Thunder Stone"
        );
        assert_eq!(edge("kadabra", "alakazam").condition.label(), "Trade");
        assert_eq!(
            edge("golbat", "crobat").condition.label(),
            "Level up, friendship 220+"
        );
        assert_eq!(
            edge("golbat", "crobat").availability.label().as_deref(),
            Some("Requires National Dex")
        );
        assert_eq!(
            edge("scyther", "scizor").condition.label(),
            "Trade holding Metal Coat"
        );
        assert_eq!(
            edge("scyther", "scizor").availability.label().as_deref(),
            Some("Requires National Dex")
        );
        assert_eq!(rules.iter().filter(|edge| edge.from == "eevee").count(), 5);
        for id in ["jolteon", "vaporeon", "flareon"] {
            assert!(matches!(
                edge("eevee", id).availability,
                Availability::Available
            ));
        }
        for id in ["espeon", "umbreon"] {
            assert!(matches!(
                edge("eevee", id).availability,
                Availability::Unavailable { .. }
            ));
        }
    }

    #[test]
    fn reports_bad_or_missing_packs() {
        let root = std::env::temp_dir().join(format!("MinPoke pack test {}", std::process::id()));
        let dir = root.join("clockwork");
        fs::create_dir_all(&dir).unwrap();
        let manifest = dir.join("manifest.json");
        let data = dir.join("pokemon.json");
        let details = dir.join("details.json");
        let fixture = Path::new("tests/fixtures/clockwork");
        assert!(Pack::load(&root, "../clockwork").is_err());
        assert!(Pack::load(&root, "missing").is_err());
        let original = fs::read_to_string(fixture.join("manifest.json")).unwrap();
        fs::write(
            &manifest,
            original.replace("\"schema_version\":2", "\"schema_version\":9"),
        )
        .unwrap();
        assert!(Pack::load(&root, "clockwork")
            .err()
            .unwrap()
            .contains("Unsupported"));
        let source = fs::read_to_string(fixture.join("pokemon.json")).unwrap();
        fs::write(&data, &source).unwrap();
        let legacy = original
            .replace("\"schema_version\":2", "\"schema_version\":1")
            .replace(",\"details\"", "");
        fs::write(&manifest, legacy).unwrap();
        let old = Pack::load(&root, "clockwork").unwrap();
        assert!(
            old.details.species.is_none()
                && old.details.moves.is_none()
                && old.details.evolutions.is_none()
        );

        fs::write(&manifest, &original).unwrap();
        assert!(Pack::load(&root, "clockwork")
            .err()
            .unwrap()
            .contains("details.json"));
        let supplemental = fs::read_to_string(fixture.join("details.json")).unwrap();
        for (bad, expected) in [
            (
                supplemental.replace("\"move_id\": \"spin\"", "\"move_id\": \"unknown\""),
                "level-up move",
            ),
            (
                supplemental.replace("\"type_id\": \"copper\"", "\"type_id\": \"unknown\""),
                "Invalid move",
            ),
            (
                supplemental.replace("\"to\": \"spring-02\"", "\"to\": \"absent\""),
                "Invalid evolution",
            ),
            (
                supplemental.replace("\"kind\": \"other\"", "\"kind\": \"level\""),
                "details.json",
            ),
            (
                supplemental.replace(
                    "\"kind\": \"other\", \"label\": \"Align three gears\"",
                    "\"kind\": \"level\", \"level\": 0",
                ),
                "Invalid evolution",
            ),
            (
                supplemental.replace("\"steam-pulse\": {", "\"spin\": {"),
                "Duplicate record ID",
            ),
        ] {
            fs::write(&details, bad).unwrap();
            assert!(
                Pack::load(&root, "clockwork")
                    .err()
                    .unwrap()
                    .contains(expected),
                "{expected}"
            );
        }
        let mut empty: serde_json::Value = serde_json::from_str(&source).unwrap();
        empty["dexes"][0]["entries"] = serde_json::json!([]);
        for (bad, expected) in [
            ("{broken".to_string(), "pokemon.json"),
            (
                source.replace("\"id\":\"cog-variant\"", "\"id\":\"cog-01\""),
                "Duplicate species",
            ),
            (
                source.replace("\"species\":\"cog-variant\"", "\"species\":\"absent\""),
                "membership",
            ),
            (
                source.replace("\"number\":95", "\"number\":8"),
                "membership",
            ),
            (
                source.replace("\"types\":[\"steam\"]", "\"types\":[\"unknown\"]"),
                "type reference",
            ),
            (empty.to_string(), "empty"),
            (" ".repeat(FILE_LIMIT as usize + 1), "2 MiB"),
        ] {
            fs::write(&data, bad).unwrap();
            assert!(
                Pack::load(&root, "clockwork")
                    .err()
                    .unwrap()
                    .contains(expected),
                "{expected}"
            );
        }
        fs::remove_file(details).unwrap();
        fs::remove_file(data).unwrap();
        fs::remove_file(manifest).unwrap();
        fs::remove_dir(dir).unwrap();
        fs::remove_dir(root).unwrap();
    }
}
