use crate::browse::{Browse, ROWS};
use crate::menu::{Menu, ITEMS};

const BACKGROUND: u16 = 0x10a3;
const ROW: u16 = 0x2128;
const SELECTED: u16 = 0xf73c;
const TEXT: u16 = 0xffff;
const MUTED: u16 = 0xbe18;
const ACCENT: u16 = 0x86fe;

pub struct Frame {
    pub pixels: Vec<u16>,
    pub width: usize,
    pub height: usize,
    viewport_width: usize,
    viewport_height: usize,
}

impl Frame {
    pub fn new((width, height): (usize, usize)) -> Self {
        Self {
            pixels: vec![0; width * height],
            width,
            height,
            viewport_width: width.min(height * 640 / 480),
            viewport_height: height.min(width * 480 / 640),
        }
    }

    pub fn draw(&mut self, menu: &Menu, version: &str, miyoo: bool) {
        self.pixels.fill(BACKGROUND);
        self.text(44, 34, "MinPoke", 6, TEXT);
        self.text(506, 49, version, 3, MUTED);

        for (index, label) in ITEMS.iter().enumerate() {
            let y = 105 + index * 54;
            let selected = index == menu.selected;
            self.rect(44, y, 552, 46, if selected { SELECTED } else { ROW });
            self.text(
                68,
                y + 9,
                label,
                4,
                if selected { BACKGROUND } else { TEXT },
            );
        }

        if let Some(index) = menu.activated {
            self.text(44, 387, &format!("Selected: {}", ITEMS[index]), 3, ACCENT);
        }
        self.rect(44, 423, 552, 2, ROW);
        let hints = if miyoo {
            "D-pad  Move     A  Select     B  Back"
        } else {
            "Arrows  Move     Enter  Select     Esc  Back"
        };
        self.text(44, 443, hints, 2, MUTED);
    }

    pub fn draw_list(&mut self, list: &Browse, miyoo: bool) {
        self.pixels.fill(BACKGROUND);
        self.fit_text(44, 24, &list.pack.manifest.name, 4, TEXT, 552);
        let scope = &list.pack.dexes[list.scope].name;
        let order = if list.alphabetic { "Name" } else { "Number" };
        let status = format!(
            "{scope} / {order}    {} of {}",
            list.selected + 1,
            list.len()
        );
        self.fit_text(44, 64, &status, 3, MUTED, 552);
        for (row, index) in (list.top..list.len()).take(ROWS).enumerate() {
            let y = 98 + row * 36;
            let active = index == list.selected;
            let color = if active { BACKGROUND } else { TEXT };
            let entry = list.entry(index);
            self.rect(44, y, 552, 33, if active { SELECTED } else { ROW });
            self.text(58, y + 6, &format!("#{:03}", entry.number), 3, color);
            self.fit_text(
                185,
                y + 6,
                &list.pack.species[&entry.species].name,
                3,
                color,
                397,
            );
        }
        self.text(44, 398, "Dex membership only", 2, MUTED);
        self.text(44, 424, "Left Scope   Right Order   Up/Down Move", 2, MUTED);
        self.text(
            44,
            449,
            if miyoo {
                "A Open   B Back   L/R Page"
            } else {
                "Enter Open   Esc Back   PgUp/PgDn Page"
            },
            2,
            MUTED,
        );
    }

    pub fn draw_detail(&mut self, list: &Browse, miyoo: bool) {
        self.pixels.fill(BACKGROUND);
        let entry = list.entry(list.selected);
        let species = &list.pack.species[&entry.species];
        self.fit_text(44, 30, &list.pack.manifest.name, 3, MUTED, 552);
        self.fit_text(44, 72, &species.name, 5, TEXT, 552);
        let types = species
            .types
            .iter()
            .map(|id| list.pack.types[id].as_str())
            .collect::<Vec<_>>();
        self.fit_text(44, 130, &types.join(" / "), 3, ACCENT, 552);
        for (row, (dex, number)) in list
            .pack
            .dexes
            .iter()
            .filter_map(|dex| {
                dex.entries
                    .iter()
                    .find(|number| number.species == entry.species)
                    .map(|number| (dex, number))
            })
            .enumerate()
        {
            self.fit_text(
                44,
                175 + row * 30,
                &format!("{} #{:03}", dex.name, number.number),
                3,
                TEXT,
                552,
            );
        }
        self.text(44, 449, if miyoo { "B Back" } else { "Esc Back" }, 2, MUTED);
    }

    pub fn draw_error(&mut self, miyoo: bool) {
        self.pixels.fill(BACKGROUND);
        self.text(44, 52, "Pokédex unavailable", 4, TEXT);
        self.text(44, 132, "Check the data pack", 3, MUTED);
        self.text(44, 169, "See the MinPoke log", 3, MUTED);
        self.text(44, 449, if miyoo { "B Back" } else { "Esc Back" }, 2, MUTED);
    }

    fn fit_text(&mut self, x: usize, y: usize, text: &str, scale: usize, color: u16, width: usize) {
        let limit = width / (6 * scale);
        if text.chars().count() > limit {
            let clipped: String = text.chars().take(limit.saturating_sub(3)).collect();
            self.text(x, y, &format!("{clipped}..."), scale, color);
        } else {
            self.text(x, y, text, scale, color);
        }
    }

    fn rect(&mut self, x: usize, y: usize, w: usize, h: usize, color: u16) {
        let inset_x = (self.width - self.viewport_width) / 2;
        let inset_y = (self.height - self.viewport_height) / 2;
        let left = inset_x + x * self.viewport_width / 640;
        let right = inset_x + (x + w) * self.viewport_width / 640;
        let top = inset_y + y * self.viewport_height / 480;
        let bottom = inset_y + (y + h) * self.viewport_height / 480;
        for row in self
            .pixels
            .chunks_exact_mut(self.width)
            .take(bottom)
            .skip(top)
        {
            row[left..right].fill(color);
        }
    }

    fn text(&mut self, x: usize, y: usize, text: &str, scale: usize, color: u16) {
        for (index, ch) in text.chars().enumerate() {
            for (row, bits) in glyph(ch).iter().enumerate() {
                for col in 0..5 {
                    if bits & (16 >> col) != 0 {
                        self.rect(
                            x + (index * 6 + col) * scale,
                            y + row * scale,
                            scale,
                            scale,
                            color,
                        );
                    }
                }
            }
        }
    }
}

// Original 5×7 bitmap glyphs for the milestone menu. Lowercase glyphs can use
// the final row for descenders and the first two rows for accented characters.
fn glyph(ch: char) -> [u8; 7] {
    match ch {
        'A' => [14, 17, 17, 31, 17, 17, 17],
        'B' => [30, 17, 17, 30, 17, 17, 30],
        'C' => [14, 17, 16, 16, 16, 17, 14],
        'D' => [30, 17, 17, 17, 17, 17, 30],
        'E' => [31, 16, 16, 30, 16, 16, 31],
        'F' => [31, 16, 16, 30, 16, 16, 16],
        'G' => [14, 17, 16, 23, 17, 17, 15],
        'H' => [17, 17, 17, 31, 17, 17, 17],
        'I' => [14, 4, 4, 4, 4, 4, 14],
        'J' => [7, 2, 2, 2, 2, 18, 12],
        'K' => [17, 18, 20, 24, 20, 18, 17],
        'L' => [16, 16, 16, 16, 16, 16, 31],
        'M' => [17, 27, 21, 21, 17, 17, 17],
        'N' => [17, 25, 25, 21, 19, 19, 17],
        'O' => [14, 17, 17, 17, 17, 17, 14],
        'P' => [30, 17, 17, 30, 16, 16, 16],
        'Q' => [14, 17, 17, 17, 21, 18, 13],
        'R' => [30, 17, 17, 30, 20, 18, 17],
        'S' => [15, 16, 16, 14, 1, 1, 30],
        'T' => [31, 4, 4, 4, 4, 4, 4],
        'U' => [17, 17, 17, 17, 17, 17, 14],
        'V' => [17, 17, 17, 17, 17, 10, 4],
        'W' => [17, 17, 17, 21, 21, 27, 17],
        'X' => [17, 17, 10, 4, 10, 17, 17],
        'Y' => [17, 17, 10, 4, 4, 4, 4],
        'Z' => [31, 1, 2, 4, 8, 16, 31],
        'a' => [0, 0, 14, 1, 15, 17, 15],
        'b' => [16, 16, 30, 17, 17, 17, 30],
        'c' => [0, 0, 14, 17, 16, 17, 14],
        'd' => [1, 1, 15, 17, 17, 17, 15],
        'e' => [0, 0, 14, 17, 31, 16, 14],
        'é' => [2, 4, 14, 17, 31, 16, 14],
        'f' => [6, 9, 8, 28, 8, 8, 8],
        'g' => [0, 0, 15, 17, 15, 1, 14],
        'h' => [16, 16, 30, 17, 17, 17, 17],
        'i' => [4, 0, 12, 4, 4, 4, 14],
        'j' => [2, 0, 6, 2, 2, 18, 12],
        'k' => [16, 16, 18, 20, 24, 20, 18],
        'l' => [12, 4, 4, 4, 4, 4, 14],
        'm' => [0, 0, 26, 21, 21, 21, 21],
        'n' => [0, 0, 30, 17, 17, 17, 17],
        'o' => [0, 0, 14, 17, 17, 17, 14],
        'p' => [0, 0, 30, 17, 30, 16, 16],
        'q' => [0, 0, 15, 17, 15, 1, 1],
        'r' => [0, 0, 22, 25, 16, 16, 16],
        's' => [0, 0, 15, 16, 14, 1, 30],
        't' => [4, 4, 31, 4, 4, 4, 3],
        'u' => [0, 0, 17, 17, 17, 17, 15],
        'v' => [0, 0, 17, 17, 17, 10, 4],
        'w' => [0, 0, 17, 17, 21, 21, 10],
        'x' => [0, 0, 17, 10, 4, 10, 17],
        'y' => [0, 0, 17, 17, 15, 1, 14],
        'z' => [0, 0, 31, 2, 4, 8, 31],
        '0' => [14, 17, 19, 21, 25, 17, 14],
        '1' => [4, 12, 4, 4, 4, 4, 14],
        '2' => [14, 17, 1, 2, 4, 8, 31],
        '3' => [30, 1, 1, 14, 1, 1, 30],
        '4' => [2, 6, 10, 18, 31, 2, 2],
        '5' => [31, 16, 16, 30, 1, 1, 30],
        '6' => [14, 16, 16, 30, 17, 17, 14],
        '7' => [31, 1, 2, 4, 8, 8, 8],
        '8' => [14, 17, 17, 14, 17, 17, 14],
        '9' => [14, 17, 17, 15, 1, 1, 14],
        '♀' => [14, 17, 17, 14, 4, 14, 4],
        '♂' => [7, 3, 5, 10, 17, 17, 14],
        '/' => [1, 2, 2, 4, 8, 8, 16],
        '#' => [10, 10, 31, 10, 31, 10, 10],
        '\'' | '’' => [4, 4, 8, 0, 0, 0, 0],
        '.' => [0, 0, 0, 0, 0, 0, 4],
        ':' => [0, 0, 4, 0, 0, 4, 0],
        '-' => [0, 0, 0, 31, 0, 0, 0],
        ' ' => [0; 7],
        _ => [14, 17, 1, 6, 4, 0, 4],
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn draws_all_labels_and_selection_messages_at_both_sizes() {
        for dimensions in [(640, 480), (752, 560)] {
            let mut frame = Frame::new(dimensions);
            for selected in 0..ITEMS.len() {
                let menu = Menu {
                    selected,
                    activated: Some(selected),
                };
                frame.draw(&menu, "0.0.1", dimensions.0 == 752);
                assert!(frame.pixels.contains(&SELECTED));
                assert!(frame.pixels.contains(&ACCENT));
            }
        }
    }
}
