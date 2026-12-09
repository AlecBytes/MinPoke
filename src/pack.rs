use serde::Deserialize;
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
            if manifest.schema_version != 1 {
                return Err(format!(
                    "Unsupported pack schema {}",
                    manifest.schema_version
                ));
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
            Ok(Self {
                manifest,
                types,
                species: by_id,
                dexes,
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
    fn reports_bad_or_missing_packs() {
        let root = std::env::temp_dir().join(format!("MinPoke pack test {}", std::process::id()));
        let dir = root.join("clockwork");
        fs::create_dir_all(&dir).unwrap();
        let manifest = dir.join("manifest.json");
        let data = dir.join("pokemon.json");
        let fixture = Path::new("tests/fixtures/clockwork");
        assert!(Pack::load(&root, "../clockwork").is_err());
        assert!(Pack::load(&root, "missing").is_err());
        let original = fs::read_to_string(fixture.join("manifest.json")).unwrap();
        fs::write(
            &manifest,
            original.replace("\"schema_version\":1", "\"schema_version\":9"),
        )
        .unwrap();
        assert!(Pack::load(&root, "clockwork")
            .err()
            .unwrap()
            .contains("Unsupported"));
        fs::write(&manifest, original).unwrap();
        let source = fs::read_to_string(fixture.join("pokemon.json")).unwrap();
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
        fs::remove_file(data).unwrap();
        fs::remove_file(manifest).unwrap();
        fs::remove_dir(dir).unwrap();
        fs::remove_dir(root).unwrap();
    }
}
