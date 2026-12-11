#include "bn_bg_palette_item.h"
#include "bn_core.h"
#include "bn_keypad.h"
#include "bn_regular_bg_item.h"
#include "bn_regular_bg_map_ptr.h"
#include "bn_regular_bg_ptr.h"
#include "bn_regular_bg_tiles_item.h"
#include "bn_tile.h"

#include "compiled_pack.hpp"
#include "font.hpp"
#include "guide.hpp"

namespace
{
constexpr int glyph_count = sizeof(glyphs) / sizeof(glyphs[0]);
constexpr int styles = 8;
constexpr int map_side = 32;

constexpr bn::color palette[] = {
    {0, 0, 0}, {4, 7, 11}, {28, 30, 31}, {17, 20, 23},
    {10, 22, 23}, {31, 21, 8}, {8, 12, 17}, {26, 12, 9},
    {31, 28, 20}, {10, 19, 22}, {31, 31, 31}, {7, 10, 15},
    {14, 27, 29}, {0, 0, 0}, {0, 0, 0}, {0, 0, 0},
};
constexpr unsigned foreground[] = {2, 8, 3, 10, 12, 5, 12, 2};
constexpr unsigned background[] = {1, 7, 1, 9, 1, 1, 6, 11};

struct Font
{
    bn::tile tiles[glyph_count * styles] = {};

    consteval Font()
    {
        for(int style = 0; style < styles; ++style)
        {
            for(int glyph = 0; glyph < glyph_count; ++glyph)
            {
                bn::tile& tile = tiles[style * glyph_count + glyph];
                for(int y = 0; y < 8; ++y)
                {
                    for(int x = 0; x < 8; ++x)
                    {
                        const bool set = y < 7 && x >= 1 && x <= 5 &&
                                         (glyphs[glyph][y] & (1 << (5 - x)));
                        tile.data[y] |= (set ? foreground[style] : background[style]) << (4 * x);
                    }
                }
            }
        }
    }
};

constexpr Font font;
constexpr bn::regular_bg_tiles_item tiles(font.tiles, bn::bpp_mode::BPP_4);
constexpr bn::bg_palette_item colors(palette, bn::bpp_mode::BPP_4);
alignas(4) bn::regular_bg_map_cell cells[map_side * map_side];
const bn::regular_bg_map_item map(cells[0], bn::size(map_side, map_side));
const bn::regular_bg_item background_item(tiles, colors, map);
guide::App app(guide::compiled::packs, guide::compiled::default_game);
guide::Frame frame;

void render(bn::regular_bg_map_ptr& map_ptr)
{
    app.draw(frame);
    for(int y = 0; y < guide::screen_rows; ++y)
    {
        for(int x = 0; x < guide::columns; ++x)
        {
            const guide::Cell& cell = frame.cells[y][x];
            int index = int(cell.glyph) - 32;
            if(index < 0 || index >= glyph_count) { index = '?' - 32; }
            cells[y * map_side + x] = bn::regular_bg_map_cell(cell.ink * glyph_count + index);
        }
    }
    map_ptr.reload_cells_ref();
}

struct Binding
{
    guide::Button button;
    bool (*pressed)();
    bool (*held)();
};

const Binding bindings[] = {
    {guide::Button::a, bn::keypad::a_pressed, nullptr},
    {guide::Button::b, bn::keypad::b_pressed, nullptr},
    {guide::Button::start, bn::keypad::start_pressed, nullptr},
    {guide::Button::select, bn::keypad::select_pressed, nullptr},
    {guide::Button::l, bn::keypad::l_pressed, nullptr},
    {guide::Button::r, bn::keypad::r_pressed, nullptr},
    {guide::Button::up, bn::keypad::up_pressed, bn::keypad::up_held},
    {guide::Button::down, bn::keypad::down_pressed, bn::keypad::down_held},
    {guide::Button::left, bn::keypad::left_pressed, bn::keypad::left_held},
    {guide::Button::right, bn::keypad::right_pressed, bn::keypad::right_held},
};

bool input()
{
    static int repeats[sizeof(bindings) / sizeof(bindings[0])] = {};
    const Binding* active = nullptr;
    int i = 0;
    for(const Binding& binding : bindings)
    {
        int& repeat = repeats[i++];
        const bool vertical = binding.button == guide::Button::up || binding.button == guide::Button::down;
        const bool repeatable = vertical || app.current().view == guide::View::search ||
                                app.current().view == guide::View::types;
        repeat = repeatable && binding.held && binding.held() ? repeat + 1 : 0;
        if(repeat > 24) { repeat = 19; }
        if(!active && (binding.pressed() || repeat == 19)) { active = &binding; }
    }
    if(!active) { return false; }
    app.press(active->button);
    return true;
}
}

int main()
{
    bn::core::init();
    bn::regular_bg_ptr bg = bn::regular_bg_ptr::create(8, 48, background_item);
    bn::regular_bg_map_ptr map_ptr = bg.map();
    render(map_ptr);
    while(true)
    {
        bn::core::update();
        if(input()) { render(map_ptr); }
    }
}
