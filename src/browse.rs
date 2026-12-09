use crate::pack::{Entry, Pack};

pub const ROWS: usize = 8;

pub struct Browse {
    pub pack: Pack,
    pub scope: usize,
    pub alphabetic: bool,
    pub selected: usize,
    pub top: usize,
    order: Vec<usize>,
}

impl Browse {
    pub fn new(pack: Pack) -> Self {
        let mut list = Self {
            pack,
            scope: 0,
            alphabetic: false,
            selected: 0,
            top: 0,
            order: Vec::new(),
        };
        list.reorder(None);
        list
    }

    pub fn len(&self) -> usize {
        self.order.len()
    }

    pub fn entry(&self, index: usize) -> &Entry {
        &self.pack.dexes[self.scope].entries[self.order[index]]
    }

    pub fn move_by(&mut self, amount: isize) {
        self.selected = self
            .selected
            .saturating_add_signed(amount)
            .min(self.len() - 1);
        self.scroll();
    }

    pub fn cycle_scope(&mut self) {
        let id = self.entry(self.selected).species.clone();
        self.scope = (self.scope + 1) % self.pack.dexes.len();
        self.reorder(Some(&id));
    }

    pub fn toggle_order(&mut self) {
        let id = self.entry(self.selected).species.clone();
        self.alphabetic = !self.alphabetic;
        self.reorder(Some(&id));
    }

    fn reorder(&mut self, keep: Option<&str>) {
        let entries = &self.pack.dexes[self.scope].entries;
        self.order = (0..entries.len()).collect();
        if self.alphabetic {
            self.order.sort_by_cached_key(|&i| {
                (
                    self.pack.species[&entries[i].species].name.to_lowercase(),
                    entries[i].number,
                )
            });
        } else {
            self.order.sort_unstable_by_key(|&i| entries[i].number);
        }
        self.selected = keep
            .and_then(|id| self.order.iter().position(|&i| entries[i].species == id))
            .unwrap_or(0);
        self.top = 0;
        self.scroll();
    }

    fn scroll(&mut self) {
        self.top = self
            .top
            .clamp(self.selected.saturating_sub(ROWS - 1), self.selected);
        self.top = self.top.min(self.len().saturating_sub(ROWS));
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::path::Path;

    #[test]
    fn alternate_pack_uses_the_same_scope_and_order_logic() {
        let mut list = Browse::new(Pack::load(Path::new("tests/fixtures"), "clockwork").unwrap());
        assert_eq!(list.pack.types["copper"], "Copper");
        assert_eq!(list.entry(0).number, 8);
        assert_eq!(list.entry(1).number, 95);
        list.toggle_order();
        assert_eq!(list.entry(0).species, "spring-02");
        assert_eq!(list.selected, 1);
        list.cycle_scope();
        assert_eq!(list.entry(list.selected).species, "spring-02");
        list.move_by(ROWS as isize);
        assert_eq!(list.entry(list.selected).species, "cog-variant");
        list.cycle_scope();
        assert_eq!(list.selected, 0);
    }

    #[test]
    fn firered_scroll_keeps_selected_row_visible_at_both_boundaries() {
        let mut list = Browse::new(Pack::load(Path::new("data"), "firered").unwrap());
        list.move_by(-1);
        assert_eq!((list.selected, list.top), (0, 0));
        list.move_by(ROWS as isize);
        assert_eq!((list.selected, list.top), (8, 1));
        list.cycle_scope();
        assert_eq!(list.len(), 386);
        assert_eq!(list.entry(list.selected).number, 9);
        list.move_by(999);
        assert_eq!((list.selected, list.top), (385, 378));
        assert_eq!(list.entry(list.selected).species, "deoxys");
    }
}
