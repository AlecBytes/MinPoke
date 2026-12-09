use crate::menu::Action;
use crate::pack::Pack;
use std::collections::{HashMap, HashSet};

pub const ROWS: usize = 6;

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Tab {
    Overview,
    Moves,
    Evolution,
}

impl Tab {
    pub const ALL: [Self; 3] = [Self::Overview, Self::Moves, Self::Evolution];
}

pub struct Detail {
    pub tab: Tab,
    pub selected: usize,
    pub top: usize,
    pub family: Vec<String>,
    member: usize,
    pub edges: Vec<usize>,
}

impl Detail {
    pub fn new(id: &str, pack: &Pack) -> Self {
        let mut family = vec![id];
        let mut edges = Vec::new();
        if let Some(rules) = &pack.details.evolutions {
            let mut neighbors = HashMap::new();
            for edge in rules {
                neighbors
                    .entry(edge.from.as_str())
                    .or_insert_with(Vec::new)
                    .push(edge.to.as_str());
                neighbors
                    .entry(edge.to.as_str())
                    .or_insert_with(Vec::new)
                    .push(edge.from.as_str());
            }
            let mut visited = HashSet::from([id]);
            let mut next = 0;
            while next < family.len() {
                for &neighbor in neighbors.get(family[next]).into_iter().flatten() {
                    if visited.insert(neighbor) {
                        family.push(neighbor);
                    }
                }
                next += 1;
            }
            edges.extend(
                rules.iter().enumerate().filter_map(|(index, edge)| {
                    visited.contains(edge.from.as_str()).then_some(index)
                }),
            );
        }
        Self {
            tab: Tab::Overview,
            selected: 0,
            top: 0,
            family: family.into_iter().map(str::to_owned).collect(),
            member: 0,
            edges,
        }
    }

    pub fn species(&self) -> &str {
        &self.family[self.member]
    }

    pub fn member_number(&self) -> usize {
        self.member + 1
    }

    pub fn apply(&mut self, action: Action, pack: &Pack) {
        match action {
            Action::Scope | Action::Order => {
                let index = self.tab as usize;
                let step = if matches!(action, Action::Scope) {
                    2
                } else {
                    1
                };
                self.tab = Tab::ALL[(index + step) % Tab::ALL.len()];
            }
            Action::PageUp | Action::PageDown if self.family.len() > 1 => {
                let count = self.family.len();
                let step = if matches!(action, Action::PageUp) {
                    count - 1
                } else {
                    1
                };
                self.member = (self.member + step) % count;
                if self.tab == Tab::Evolution {
                    return;
                }
            }
            Action::Accept if self.tab == Tab::Evolution && !self.edges.is_empty() => {
                let edge = &pack.details.evolutions.as_ref().unwrap()[self.edges[self.selected]];
                let jump = if self.species() == edge.to {
                    &edge.from
                } else {
                    &edge.to
                };
                self.member = self.family.iter().position(|id| id == jump).unwrap();
                return;
            }
            Action::Up | Action::Down => {
                let len = match self.tab {
                    Tab::Overview => 0,
                    Tab::Moves => pack
                        .details
                        .species(self.species())
                        .and_then(|record| record.level_up.as_ref())
                        .map_or(0, Vec::len),
                    Tab::Evolution => self.edges.len(),
                };
                let step = if matches!(action, Action::Up) { -1 } else { 1 };
                self.selected = self
                    .selected
                    .saturating_add_signed(step)
                    .min(len.saturating_sub(1));
                self.top = self
                    .top
                    .clamp(self.selected.saturating_sub(ROWS - 1), self.selected);
                return;
            }
            _ => return,
        }
        self.selected = 0;
        self.top = 0;
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::browse::Browse;
    use std::path::Path;

    #[test]
    fn family_navigation_retains_tab_and_original_list() {
        let mut list = Browse::new(Pack::load(Path::new("tests/fixtures"), "clockwork").unwrap());
        list.toggle_order();
        let original = (list.scope, list.alphabetic, list.selected, list.top);
        let mut detail = Detail::new(&list.entry(list.selected).species, &list.pack);
        assert_eq!(detail.species(), "cog-01");
        detail.apply(Action::Order, &list.pack);
        assert_eq!(detail.tab, Tab::Moves);
        detail.apply(Action::Down, &list.pack);
        assert_eq!(detail.selected, 1);
        detail.apply(Action::PageUp, &list.pack);
        assert_eq!(
            (detail.species(), detail.tab, detail.selected),
            ("cog-variant", Tab::Moves, 0)
        );
        detail.apply(Action::Order, &list.pack);
        assert_eq!(detail.edges.len(), 2);
        detail.apply(Action::Accept, &list.pack);
        assert_eq!(
            (detail.species(), detail.tab),
            ("spring-02", Tab::Evolution)
        );
        detail.apply(Action::Down, &list.pack);
        detail.apply(Action::Accept, &list.pack);
        assert_eq!(detail.species(), "cog-variant");
        detail.apply(Action::Accept, &list.pack);
        assert_eq!(detail.species(), "cog-01");
        drop(detail);
        assert_eq!(
            (list.scope, list.alphabetic, list.selected, list.top),
            original
        );
    }

    #[test]
    fn long_learnsets_scroll_and_clamp() {
        let pack = Pack::load(Path::new("data"), "firered").unwrap();
        let mut detail = Detail::new("bulbasaur", &pack);
        detail.apply(Action::Order, &pack);
        for _ in 0..20 {
            detail.apply(Action::Down, &pack);
        }
        assert_eq!((detail.selected, detail.top), (10, 5));
        for _ in 0..20 {
            detail.apply(Action::Up, &pack);
        }
        assert_eq!((detail.selected, detail.top), (0, 0));
        detail.apply(Action::PageDown, &pack);
        assert_eq!((detail.species(), detail.tab), ("ivysaur", Tab::Moves));
    }
}
