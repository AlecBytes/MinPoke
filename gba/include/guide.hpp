#pragma once

#include "guide_data.hpp"

namespace guide
{
constexpr int columns = 30;
constexpr int screen_rows = 20;
constexpr int page_rows = 11;
enum MoveTab { move_info, move_learners, move_sources, move_tab_count };

enum Ink : std::uint8_t { body, banner, muted, selected, accent, warning, footer, stripe };

struct Cell
{
    unsigned char glyph;
    Ink ink;
};

struct Frame
{
    Cell cells[screen_rows][columns];
    void fill(int row, Ink ink);
    void put(int row, int column, const char* text, Ink ink, int limit = columns);
};

enum class Button { up, down, left, right, a, b, l, r, start, select };
enum class View
{
    home, dex, moves, locations, types, help, filter, search, pokemon,
    move, area, method, encounter, move_sort, games,
};

enum class MoveOrder { name, catalog, tm, hm };

struct Page
{
    View view = View::home;
    Id id = 0;
    int selection = 0;
    int top = 0;
    int tab = 0;
    int scope = 0;
    int type = -1;
    bool alphabetical = false;
    MoveOrder move_order = MoveOrder::name;
    char query[23] = {};
};

struct Row
{
    char left[65] = {};
    char right[16] = {};
    Id id = none;
    Ink ink = body;
};

class App
{
public:
    explicit App(const Pack& pack) : _pack(&pack) {}
    App(Table<const Pack*> packs, int default_game)
        : _packs(packs), _pack(packs[default_game]), _game(default_game) {}
    void press(Button button);
    void draw(Frame& frame);
    const Page& current() const { return _pages[_depth]; }
    int depth() const { return _depth; }

private:
    Page& page() { return _pages[_depth]; }
    int count(const Page& page);
    void collect(const Page& page);
    void jump(Page& page, int delta, int count);
    void open(View view, Id id = 0);
    void activate(Page& page);
    void search(Button button);
    void filter(Button button);
    void shift_family(int delta);
    void build_rows(Frame& frame, Page& page);
    Row row(Page& page, int index);
    void grouped_types(int attack, int defend, int second);
    void header(Frame& frame, Page& page);
    void source_details(Frame& frame, const Page& page);
    void no_sources(Frame& frame, const Move& move);
    void help(Frame& frame);
    void keyboard(Frame& frame);
    const Pack& pack() const { return *_pack; }
    int number(Id id) const
    {
        // A complete regional order can differ from National even at equal size.
        return pack().dexes[0].entries.count == pack().species.size && _scope_numbers[id] ? _scope_numbers[id] : pack().numbers[id];
    }
    void select_game(int index);

    Table<const Pack*> _packs = {};
    const Pack* _pack;
    int _game = 0;
    Page _pages[24] = {};
    int _depth = 0;
    bool _stack_full = false;
    Id _results[512] = {};
    Id _scope_numbers[512] = {};
    std::uint8_t _multipliers[24] = {};
    int _count = 0;
};

bool matches(const char* query, const char* label, int number = 0);
int combined_multiplier(const Pack& pack, int attack, int first, int second);
}
