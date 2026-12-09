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
        'D' => [30, 17, 17, 17, 17, 17, 30],
        'E' => [31, 16, 16, 30, 16, 16, 31],
        'L' => [16, 16, 16, 16, 16, 16, 31],
        'M' => [17, 27, 21, 21, 17, 17, 17],
        'P' => [30, 17, 17, 30, 16, 16, 16],
        'S' => [15, 16, 16, 14, 1, 1, 30],
        'T' => [31, 4, 4, 4, 4, 4, 4],
        'a' => [0, 0, 14, 1, 15, 17, 15],
        'c' => [0, 0, 14, 17, 16, 17, 14],
        'd' => [1, 1, 15, 17, 17, 17, 15],
        'e' => [0, 0, 14, 17, 31, 16, 14],
        'é' => [2, 4, 14, 17, 31, 16, 14],
        'h' => [16, 16, 30, 17, 17, 17, 17],
        'i' => [4, 0, 12, 4, 4, 4, 14],
        'k' => [16, 16, 18, 20, 24, 20, 18],
        'l' => [12, 4, 4, 4, 4, 4, 14],
        'n' => [0, 0, 30, 17, 17, 17, 17],
        'o' => [0, 0, 14, 17, 17, 17, 14],
        'p' => [0, 0, 30, 17, 30, 16, 16],
        'r' => [0, 0, 22, 25, 16, 16, 16],
        's' => [0, 0, 15, 16, 14, 1, 30],
        't' => [4, 4, 31, 4, 4, 4, 3],
        'u' => [0, 0, 17, 17, 17, 17, 15],
        'v' => [0, 0, 17, 17, 17, 10, 4],
        'w' => [0, 0, 17, 17, 21, 21, 10],
        'x' => [0, 0, 17, 10, 4, 10, 17],
        'y' => [0, 0, 17, 17, 15, 1, 14],
        '0' => [14, 17, 19, 21, 25, 17, 14],
        '1' => [4, 12, 4, 4, 4, 4, 14],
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
