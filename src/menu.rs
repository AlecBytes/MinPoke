pub const ITEMS: [&str; 5] = ["Pokédex", "Type Matchups", "Moves", "Locations", "Exit"];
const EXIT: usize = ITEMS.len() - 1;

pub enum Action {
    Up,
    Down,
    Scope,
    Order,
    PageUp,
    PageDown,
    Accept,
    Back,
}

#[derive(Default)]
pub struct Menu {
    pub selected: usize,
    pub activated: Option<usize>,
}

impl Menu {
    /// Returns true when the application should exit.
    pub fn apply(&mut self, action: Action) -> bool {
        self.selected = match action {
            Action::Up => (self.selected + EXIT) % ITEMS.len(),
            Action::Down => (self.selected + 1) % ITEMS.len(),
            Action::Accept if self.selected != EXIT => {
                self.activated = Some(self.selected);
                return false;
            }
            Action::Accept | Action::Back => return true,
            Action::Scope | Action::Order | Action::PageUp | Action::PageDown => return false,
        };
        self.activated = None;
        false
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn starts_at_pokedex_and_wraps_both_ways() {
        let mut menu = Menu::default();
        assert_eq!(menu.selected, 0);
        assert_eq!(menu.activated, None);
        assert!(!menu.apply(Action::Up));
        assert_eq!(menu.selected, EXIT);
        assert!(!menu.apply(Action::Down));
        assert_eq!(menu.selected, 0);
    }

    #[test]
    fn every_placeholder_confirms_inline_until_selection_moves() {
        let mut menu = Menu::default();
        for entry in 0..EXIT {
            assert!(!menu.apply(Action::Accept));
            assert_eq!(menu.activated, Some(entry));
            assert!(!menu.apply(Action::Down));
            assert_eq!(menu.activated, None);
        }
        assert_eq!(menu.selected, EXIT);
        assert!(menu.apply(Action::Accept));
    }

    #[test]
    fn back_exits_even_after_activating_a_placeholder() {
        let mut menu = Menu::default();
        assert!(!menu.apply(Action::Accept));
        assert!(menu.apply(Action::Back));
    }
}
