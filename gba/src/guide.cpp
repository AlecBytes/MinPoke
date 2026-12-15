#include "guide.hpp"

namespace guide
{
namespace
{
constexpr const char keys[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 -.'\x7f\x80";
constexpr int key_columns = 7;
constexpr int key_count = sizeof(keys) - 1;
constexpr const char* home_names[] = {"Pok\x81" "dex", "Type Matchups", "Moves", "Locations", "Controls", "Switch Game"};
constexpr const char* home_notes[] = {
    "Species and evolutions", "Offense and defense", "Values, learners and where to obtain TMs and tutors",
    "Areas and encounter methods", "Buttons and search", "Choose another guide",
};
constexpr View destinations[] = {View::dex, View::types, View::moves, View::locations, View::help, View::games};
constexpr const char* move_order_labels[] = {"A-Z", "Catalog order", "TM moves only", "HM moves only"};
constexpr int move_order_count = sizeof(move_order_labels) / sizeof(move_order_labels[0]);
constexpr const char* tabs[] = {"Overview", "Learnset", "Evolution", "Defense", "Locations"};
constexpr const char* methods[] = {"Start", "TM", "HM", "Tutor", "Egg"};
constexpr const char* source_labels[] = {"Gym", "Item", "Hidden", "Gift", "Shop", "Coins", "Tutor", "Pickup", "Prize", "Trade"};
constexpr const char* source_names[] = {
    "Gym reward", "Ground item", "Hidden item", "Gift", "Shop", "Game Corner", "Move tutor", "Pickup ability", "Prize", "Held in a trade",
};
constexpr const char* repeat_names[] = {"Repeat unknown", "One time only", "Repeatable", "Once per week"};
constexpr const char* currencies[] = {"", " Pok\x81" "dollars", " coins", " Battle Points"};
constexpr const char* learn_groups[] = {"All", "Level-up", "TM/HM", "Tutor", "Egg"};
constexpr const char* categories[] = {"Status", "Physical", "Special", "Varies by type", "Unknown"};
constexpr const char* value_names[] = {"Unknown", "", "N/A", "Variable", "Fixed damage", "Never misses", "One-hit KO", "No standard roll"};

int length(const char* s)
{
    int size = 0;
    while(s[size]) { ++size; }
    return size;
}

int clamp(int value, int low, int high)
{
    return value < low ? low : (value > high ? high : value);
}

char fold(char ch)
{
    if(ch >= 'A' && ch <= 'Z') { return char(ch + ('a' - 'A')); }
    return static_cast<unsigned char>(ch) == 129 ? 'e' : ch;
}

struct Line
{
    char* text;
    int capacity;
    int size = 0;

    Line(char* target, int limit) : text(target), capacity(limit) { text[0] = 0; }

    Line& add(char ch)
    {
        if(size + 1 < capacity)
        {
            text[size++] = ch;
            text[size] = 0;
        }
        return *this;
    }

    Line& add(const char* value)
    {
        while(*value && size + 1 < capacity) { add(*value++); }
        return *this;
    }

    Line& number(int value, int width = 0)
    {
        char digits[10];
        int count = 0;
        do
        {
            digits[count++] = char('0' + value % 10);
            value /= 10;
        }
        while(value);
        while(width-- > count) { add('0'); }
        while(count) { add(digits[--count]); }
        return *this;
    }

    Line& machine(int code)
    {
        if(code > hm_offset) { return add("HM").number(code - hm_offset, 2); }
        return add("TM").number(code, 2);
    }

    Line& dex_number(int value)
    {
        return add('#').number(value, 3).add(' ');
    }

    Line& levels(int low, int high)
    {
        if(!low) { return add("Lv ?"); }
        add("Lv ").number(low);
        if(high != low) { add('-').number(high); }
        return *this;
    }

    Line& multiplier(int factor)
    {
        switch(factor)
        {
        case 1: return add("1/4x");
        case 2: return add("1/2x");
        default: return number(factor / 4).add('x');
        }
    }
};

bool learn_group(int method, int group)
{
    return !group || (group == 1 && method == level_up) ||
           (group == 2 && (method == tm || method == hm)) ||
           (group == 3 && method == tutor) || (group == 4 && method == egg);
}

const char* value_label(int value, int kind, char* buffer)
{
    if(kind != numeric) { return value_names[kind]; }
    Line(buffer, 8).number(value);
    return buffer;
}

bool list_view(View view)
{
    return view == View::dex || view == View::moves || view == View::locations;
}

void wrapped(Frame& frame, int row, const char* label, Ink ink, int lines = 2)
{
    while(*label && lines--)
    {
        int count = length(label);
        if(count > 28 && lines)
        {
            count = 28;
            while(count > 16 && label[count] != ' ') { --count; }
            if(count == 16) { count = 28; }
        }
        frame.put(row++, 1, label, ink, clamp(count, 0, 28));
        label += count;
        if(*label == ' ') { ++label; }
    }
}
}

bool matches(const char* query, const char* label, int number)
{
    if(!*query) { return true; }
    const char* digits = *query == '#' ? query + 1 : query;
    int value = 0;
    int count = 0;
    while(digits[count] >= '0' && digits[count] <= '9' && count < 4)
    {
        value = value * 10 + digits[count++] - '0';
    }
    if(number && count && !digits[count]) { return number == value; }
    while(*query && *label && fold(*query) == fold(*label))
    {
        ++query;
        ++label;
    }
    return !*query;
}

int combined_multiplier(const Pack& pack, int attack, int first, int second)
{
    const int one = pack.multiplier(attack, first);
    return one * (second == no_type ? 2 : pack.multiplier(attack, second));
}

void Frame::fill(int row, Ink ink)
{
    for(Cell& cell : cells[row]) { cell = {' ', ink}; }
}

void Frame::put(int row, int column, const char* text, Ink ink, int limit)
{
    while(column < columns && limit-- > 0 && *text)
    {
        cells[row][column++] = {static_cast<unsigned char>(*text++), ink};
    }
}

void App::grouped_types(int attack, int defend, int second)
{
    if(!pack().effectiveness) { return; }
    constexpr int factors[] = {16, 8, 4, 2, 1, 0};
    for(int factor : factors)
    {
        for(int i = 0; i < pack().types.size; ++i)
        {
            int actual = attack < 0 ? combined_multiplier(pack(), i, defend, second) :
                                      pack().multiplier(attack, i) * 2;
            if(actual == factor)
            {
                _results[_count] = Id(i);
                _multipliers[_count++] = std::uint8_t(actual);
            }
        }
    }
}

void App::collect(const Page& p)
{
    _count = 0;
    switch(p.view)
    {
    case View::dex:
    {
        const Range range = pack().dexes[p.scope].entries;
        for(int i = 0; i < pack().species.size; ++i) { _scope_numbers[i] = 0; }
        for(int i = 0; i < range.count; ++i)
        {
            const DexEntry& entry = pack().dex_entries[range.first + i];
            _scope_numbers[entry.species] = entry.number;
        }
        const int limit = p.alphabetical ? pack().species.size : range.count;
        for(int i = 0; i < limit; ++i)
        {
            const Id id = p.alphabetical ? pack().species_az[i] : pack().dex_entries[range.first + i].species;
            const Species& species = pack().species[id];
            if(_scope_numbers[id] && (p.type < 0 || species.types[0] == p.type || species.types[1] == p.type)
               && matches(p.query, pack().text(species.name), _scope_numbers[id]))
            {
                _results[_count++] = id;
            }
        }
        break;
    }
    case View::moves:
    {
        Table<Id> order = pack().moves_az;
        switch(p.move_order)
        {
        case MoveOrder::name: break;
        case MoveOrder::catalog: order = {nullptr, pack().moves.size}; break;
        case MoveOrder::tm: order = pack().tm_moves; break;
        case MoveOrder::hm: order = pack().hm_moves; break;
        }
        for(int i = 0; i < order.size; ++i)
        {
            const Id id = order.data ? order[i] : Id(i);
            const Move& move = pack().moves[id];
            if((p.type < 0 || p.type == move.type) && matches(p.query, pack().text(move.name)))
            {
                _results[_count++] = id;
            }
        }
        break;
    }
    case View::locations:
        for(int i = 0; i < pack().areas.size; ++i)
        {
            const Area& area = pack().areas[i];
            if(matches(p.query, pack().text(area.name)) || matches(p.query, pack().text(area.parent)))
            {
                _results[_count++] = Id(i);
            }
        }
        break;
    case View::types:
        grouped_types(p.tab ? -1 : p.id, p.id, no_type);
        break;
    case View::pokemon:
        if(p.tab == 1)
        {
            const Range range = pack().species[p.id].learns;
            for(int i = range.first; i < range.first + range.count; ++i)
            {
                if(learn_group(pack().learns[i].method, p.scope)) { _results[_count++] = Id(i); }
            }
        }
        if(p.tab == 3)
        {
            const Species& species = pack().species[p.id];
            grouped_types(-1, species.types[0], species.types[1]);
        }
        break;
    default:
        break;
    }
}

int App::count(const Page& p)
{
    switch(p.view)
    {
    case View::home: return _packs.size > 1 ? 6 : 5;
    case View::games: return _packs.size;
    case View::filter: return pack().types.size + 1;
    case View::move_sort: return move_order_count;
    case View::dex: case View::moves: case View::locations: case View::types: return _count;
    case View::move:
        return p.tab == move_learners ? pack().moves[p.id].learners.count :
               p.tab == move_sources ? pack().moves[p.id].sources.count : 0;
    case View::area: return pack().areas[p.id].methods.count;
    case View::method: return pack().methods[p.id].encounters.count;
    case View::encounter: return 2;
    case View::pokemon:
        switch(p.tab)
        {
        case 1: case 3: return _count;
        case 2: return pack().species[p.id].evolutions.count;
        case 4: return pack().species[p.id].encounters.count;
        default: return 0;
        }
    default: return 0;
    }
}

void App::jump(Page& p, int delta, int total)
{
    if(!total) { p.selection = p.top = 0; return; }
    p.selection = clamp(p.selection + delta, 0, total - 1);
    if(p.selection < p.top) { p.top = p.selection; }
    if(p.selection >= p.top + page_rows) { p.top = p.selection - page_rows + 1; }
}

void App::open(View view, Id id)
{
    if(_depth + 1 == int(sizeof(_pages) / sizeof(_pages[0])))
    {
        _stack_full = true;
        return;
    }
    Page next;
    next.view = view;
    next.id = id;
    _pages[++_depth] = next;
}

void App::select_game(int index)
{
    _game = index;
    _pack = _packs[index];
    for(Page& entry : _pages) { entry = {}; }
    for(Id& result : _results) { result = none; }
    for(Id& number : _scope_numbers) { number = 0; }
    for(auto& multiplier : _multipliers) { multiplier = 0; }
    _depth = _count = 0;
}

void App::activate(Page& p)
{
    if(p.view == View::move && p.tab == move_sources && !count(p))
    {
        // Without a machine or tutor, the learners are the only way to get the move.
        p.tab = move_learners;
        p.selection = p.top = 0;
        return;
    }
    if(!count(p)) { return; }
    const Row item = row(p, p.selection);
    switch(p.view)
    {
    case View::home:
        open(destinations[p.selection]);
        if(!_stack_full && page().view == View::games) { jump(page(), _game, count(page())); }
        break;
    case View::games: select_game(p.selection); break;
    case View::dex: open(View::pokemon, item.id); break;
    case View::moves: open(View::move, item.id); break;
    case View::move_sort:
    {
        Page& moves = _pages[_depth - 1];
        const auto order = static_cast<MoveOrder>(p.selection);
        if(moves.move_order != order)
        {
            moves.move_order = order;
            moves.selection = moves.top = 0;
        }
        --_depth;
        break;
    }
    case View::locations: open(View::area, item.id); break;
    case View::area: open(View::method, item.id); break;
    case View::method: open(View::encounter, item.id); break;
    case View::encounter: open(p.selection == 0 ? View::pokemon : View::area, item.id); break;
    case View::move:
        if(p.tab == move_learners) { open(View::pokemon, item.id); }
        else if(item.id != none) { open(View::area, item.id); }
        break;
    case View::pokemon:
        if(p.tab == 1) { open(View::move, item.id); }
        if(p.tab == 2) { p.id = item.id; p.selection = p.top = 0; }
        if(p.tab == 4) { open(View::encounter, item.id); }
        break;
    default: break;
    }
}

void App::search(Button button)
{
    Page& keyboard = page();
    Page& list = _pages[_depth - 1];
    int cursor = keyboard.selection;
    if(button == Button::up)
    {
        cursor = cursor >= key_columns ? cursor - key_columns :
                 clamp(cursor + key_columns * ((key_count - 1) / key_columns), 0, key_count - 1);
    }
    if(button == Button::down) { cursor = (cursor + key_columns < key_count) ? cursor + key_columns : cursor % key_columns; }
    if(button == Button::left) { cursor = (cursor + key_count - 1) % key_count; }
    if(button == Button::right) { cursor = (cursor + 1) % key_count; }
    keyboard.selection = cursor;
    if(button == Button::b || button == Button::start || button == Button::r)
    {
        --_depth;
        return;
    }
    const int size = length(list.query);
    if(button == Button::a && size + 1 < int(sizeof(list.query)))
    {
        list.query[size] = keys[cursor];
        list.query[size + 1] = 0;
        list.selection = list.top = 0;
    }
    if(button == Button::select && size)
    {
        list.query[size - 1] = 0;
        list.selection = list.top = 0;
    }
    if(button == Button::l && size)
    {
        list.query[0] = 0;
        list.selection = list.top = 0;
    }
}

void App::filter(Button button)
{
    Page& panel = page();
    Page& list = _pages[_depth - 1];
    if(button == Button::up || button == Button::down || button == Button::l || button == Button::r)
    {
        const int delta = button == Button::up ? -1 : button == Button::down ? 1 :
                          button == Button::l ? -page_rows : page_rows;
        jump(panel, delta, count(panel));
    }
    if(button == Button::a)
    {
        if(list.type != panel.selection - 1)
        {
            list.type = panel.selection - 1;
            list.selection = list.top = 0;
        }
        --_depth;
    }
}

void App::shift_family(int delta)
{
    Page& p = page();
    const Range family = pack().species[p.id].family;
    if(family.count <= 1) { return; }
    for(int i = 0; i < family.count; ++i)
    {
        if(pack().families[family.first + i] == p.id)
        {
            p.id = pack().families[family.first + (i + delta + family.count) % family.count];
            p.selection = p.top = 0;
            return;
        }
    }
}

void App::press(Button button)
{
    Page& p = page();
    _stack_full = false;
    if(p.view == View::search) { search(button); return; }
    if(button == Button::b)
    {
        if(_depth) { --_depth; }
        return;
    }
    if(p.view == View::filter) { filter(button); return; }
    if(list_view(p.view))
    {
        if(button == Button::start) { open(View::search); return; }
        if(button == Button::select && p.view != View::locations)
        {
            int selected_type = p.type + 1;
            open(View::filter);
            if(!_stack_full) { jump(page(), selected_type, count(page())); }
            return;
        }
        if(button == Button::left && p.view == View::dex)
        {
            p.scope = (p.scope + 1) % pack().dexes.size;
            p.selection = p.top = 0;
            return;
        }
        if(button == Button::right && p.view == View::moves)
        {
            const int selected_order = static_cast<int>(p.move_order);
            open(View::move_sort);
            if(!_stack_full) { page().selection = selected_order; }
            return;
        }
        if(button == Button::right && p.view == View::dex)
        {
            p.alphabetical = !p.alphabetical;
            p.selection = p.top = 0;
            return;
        }
    }
    if(p.view == View::types)
    {
        if(button == Button::left || button == Button::right)
        {
            const int delta = button == Button::left ? -1 : 1;
            p.id = Id((p.id + delta + pack().types.size) % pack().types.size);
            p.selection = p.top = 0;
            return;
        }
        if(button == Button::a || button == Button::start || button == Button::select)
        {
            p.tab ^= 1;
            p.selection = p.top = 0;
            return;
        }
    }
    if(p.view == View::pokemon)
    {
        if(button == Button::l || button == Button::r)
        {
            shift_family(button == Button::l ? -1 : 1);
            return;
        }
        if(button == Button::left || button == Button::right)
        {
            p.tab = (p.tab + (button == Button::left ? 4 : 1)) % 5;
            p.selection = p.top = 0;
            return;
        }
        if(button == Button::start && p.tab == 1)
        {
            p.scope = (p.scope + 1) % pack().game.learn_group_count;
            p.selection = p.top = 0;
            return;
        }
    }
    if(p.view == View::move && (button == Button::left || button == Button::right || button == Button::start))
    {
        p.tab = (p.tab + (button == Button::left ? move_tab_count - 1 : 1)) % move_tab_count;
        p.selection = p.top = 0;
        return;
    }
    collect(p);
    if(button == Button::a) { activate(p); return; }
    if(button == Button::up || button == Button::down || button == Button::l || button == Button::r)
    {
        const int delta = button == Button::up ? -1 : button == Button::down ? 1 :
                          button == Button::l ? -page_rows : page_rows;
        jump(p, delta, count(p));
    }
}

Row App::row(Page& p, int index)
{
    Row output;
    Line title(output.left, int(sizeof(output.left)));
    Line right(output.right, int(sizeof(output.right)));
    const auto species_label = [&](Id id, int dex)
    {
        output.id = id;
        title.dex_number(dex).add(pack().text(pack().species[id].name));
    };
    switch(p.view)
    {
    case View::home: title.add(home_names[index]); break;
    case View::games:
    {
        const Pack& entry = *_packs[index];
        title.add(entry.text(entry.game.label));
        if(entry.game.generation) { right.add("Gen ").number(entry.game.generation); }
        if(index == _game) { output.ink = accent; }
        break;
    }
    case View::filter: title.add(index ? pack().text(pack().types[index - 1]) : "All types"); break;
    case View::move_sort: title.add(move_order_labels[index]); break;
    case View::dex:
    {
        Id id = _results[index];
        species_label(id, _scope_numbers[id]);
        right.add(pack().text(pack().types[pack().species[id].types[0]]));
        break;
    }
    case View::moves:
    {
        output.id = _results[index];
        const Move& move = pack().moves[output.id];
        if(p.move_order == MoveOrder::tm) { title.machine(move.machine).add(' '); }
        title.add(pack().text(move.name));
        right.add(move.type != no_type ? pack().text(pack().types[move.type]) :
                  (move.category == varies ? "Variable" : "???"));
        break;
    }
    case View::locations:
        output.id = _results[index];
        title.add(pack().text(pack().areas[output.id].name));
        break;
    case View::area:
        output.id = Id(pack().areas[p.id].methods.first + index);
        title.add(pack().text(pack().methods[output.id].name));
        right.number(pack().methods[output.id].encounters.count);
        break;
    case View::method:
    {
        output.id = Id(pack().methods[p.id].encounters.first + index);
        const Encounter& encounter = pack().encounters[output.id];
        title.add(pack().text(pack().species[encounter.species].name));
        right.levels(encounter.low, encounter.high);
        break;
    }
    case View::encounter:
    {
        const Encounter& encounter = pack().encounters[p.id];
        if(!index) { species_label(encounter.species, number(encounter.species)); }
        else
        {
            output.id = encounter.area;
            title.add(pack().text(pack().areas[encounter.area].name));
        }
        break;
    }
    case View::move:
    {
        if(p.tab == move_sources)
        {
            const Source& source = pack().sources[pack().moves[p.id].sources.first + index];
            output.id = source.area;
            title.add(pack().text(source.place));
            right.add(source_labels[source.kind]);
            break;
        }
        const Learner& learner = pack().learners[pack().moves[p.id].learners.first + index];
        species_label(learner.species, number(learner.species));
        constexpr const char* marks[] = {"L", "T", "H", "U", "E"};
        for(int i = 0; i < 5; ++i)
        {
            if(learner.methods & (1 << i)) { right.add(marks[i]); }
        }
        break;
    }
    case View::pokemon:
        if(p.tab == 1)
        {
            const Learn& learn = pack().learns[_results[index]];
            output.id = learn.move;
            title.add(pack().text(pack().moves[output.id].name));
            if(learn.method == level_up && learn.value > 1) { right.levels(learn.value, learn.value); }
            else
            {
                if(learn.method == tm || learn.method == hm)
                {
                    right.machine(learn.value + (learn.method == hm ? hm_offset : 0));
                }
                else { right.add(methods[learn.method]); }
            }
        }
        if(p.tab == 2)
        {
            const Evolution& evolution = pack().evolutions[pack().species[p.id].evolutions.first + index];
            output.id = evolution.target;
            title.add(pack().text(pack().species[evolution.target].name));
            right.add(evolution.incoming ? "From" : "To");
        }
        if(p.tab == 4)
        {
            output.id = pack().species_encounters[pack().species[p.id].encounters.first + index];
            const Encounter& encounter = pack().encounters[output.id];
            title.add(pack().text(pack().areas[encounter.area].name));
        }
        if(p.tab != 3) { break; }
        [[fallthrough]];
    case View::types:
    {
        const int factor = _multipliers[index];
        title.add(pack().text(pack().types[_results[index]]));
        right.multiplier(factor);
        output.ink = factor > 4 ? warning : factor < 4 ? accent : body;
        break;
    }
    default: break;
    }
    return output;
}

void App::header(Frame& frame, Page& p)
{
    char title[65];
    char sub[65];
    Line heading(title, sizeof(title));
    Line subtitle(sub, sizeof(sub));
    const char* hint = "A Open   B Back";
    switch(p.view)
    {
    case View::home:
        heading.add("MinPoke");
        subtitle.add(pack().text(pack().game.label)).add(" field guide");
        hint = "D-pad Browse       A Open";
        break;
    case View::dex:
        heading.add("Pok\x81" "dex");
        subtitle.add(pack().text(pack().dexes[p.scope].name)).add(p.alphabetical ? " / A-Z" : " / Number");
        if(p.type >= 0) { subtitle.add(" / ").add(pack().text(pack().types[p.type])); }
        hint = "A Open  B Back  L/R Page";
        break;
    case View::moves:
        heading.add("Moves");
        subtitle.add(move_order_labels[static_cast<int>(p.move_order)]);
        if(p.type >= 0) { subtitle.add(" / ").add(pack().text(pack().types[p.type])); }
        hint = "A Open  B Back  L/R Page";
        break;
    case View::locations:
        heading.add("Locations");
        subtitle.add("Encounter areas");
        hint = "A Open  B Back  L/R Page";
        break;
    case View::types:
        heading.add("Type Matchups");
        subtitle.add(p.tab ? "Defense / " : "Offense / ").add(pack().text(pack().types[p.id]));
        hint = "</> Type  A View  L/R Page";
        break;
    case View::pokemon:
    {
        const Species& species = pack().species[p.id];
        heading.dex_number(number(p.id)).add(pack().text(species.name));
        subtitle.add(tabs[p.tab]);
        if(p.tab == 1) { subtitle.add(" / ").add(learn_groups[p.scope]); }
        if(p.tab == 3) { subtitle.add(" / Type only"); }
        hint = p.tab == 1 ? "A Move </> Tabs L/R Family" :
               p.tab == 4 ? "A Open </> Tabs L/R Family" :
               p.tab == 2 ? "A Link </> Tabs L/R Family" : "</> Tabs  L/R Family  B Back";
        break;
    }
    case View::move:
        heading.add(pack().text(pack().moves[p.id].name));
        subtitle.add(p.tab == move_learners ? "Known compatible species" :
                     p.tab == move_sources ? "Where to Obtain" : "Move data");
        if(p.tab == move_info) { hint = "< Obtain  > Learners  B Back"; }
        else if(p.tab == move_learners) { hint = "A Species </> Tabs L/R Page"; }
        else if(!count(p)) { hint = "A Learners  </> Tabs  B Back"; }
        else { hint = row(p, p.selection).id != none ? "A Area  </> Tabs  B Back" : "</> Tabs  B Back"; }
        break;
    case View::area:
    {
        const Area& area = pack().areas[p.id];
        heading.add(pack().text(area.name));
        subtitle.add(area.parent ? pack().text(area.parent) : "Encounter methods");
        break;
    }
    case View::method:
    {
        const Encounter& encounter = pack().encounters[pack().methods[p.id].encounters.first];
        heading.add(pack().text(pack().methods[p.id].name));
        subtitle.add(pack().text(pack().areas[encounter.area].name));
        hint = "A Details   L/R Page  B Back";
        break;
    }
    case View::encounter:
        heading.add("Encounter");
        subtitle.add(pack().text(pack().methods[pack().encounters[p.id].method].name));
        break;
    case View::games:
        heading.add("Switch Game");
        subtitle.add("Choose an edition");
        hint = "A Switch            B Cancel";
        break;
    case View::move_sort:
        heading.add("Sort Moves");
        subtitle.add("TM/HM views: number order");
        hint = "A Apply             B Cancel";
        break;
    case View::filter:
        heading.add("Filter by type");
        subtitle.add("Pick one type");
        hint = "A Apply             B Cancel";
        break;
    case View::help:
        heading.add("Controls");
        subtitle.add(pack().text(pack().game.label)).add(" field guide");
        hint = "B Back";
        break;
    default: break;
    }
    if(heading.size > 28)
    {
        frame.fill(2, banner);
        wrapped(frame, 1, title, banner);
        frame.put(3, 1, sub, muted, 28);
    }
    else
    {
        frame.put(1, 1, title, banner, 28);
        wrapped(frame, 2, sub, muted);
    }
    frame.put(19, 1, _stack_full ? "Trail full. Press B to back." : hint, footer, 28);
}

void App::build_rows(Frame& frame, Page& p)
{
    const int total = count(p);
    if(!total && p.view == View::move && p.tab == move_sources)
    {
        no_sources(frame, pack().moves[p.id]);
        return;
    }
    if(list_view(p.view))
    {
        if(p.view != View::locations)
        {
            frame.put(17, 1, p.view == View::dex ? "< Scope  > Sort" : "> Sort", muted);
        }
        frame.put(18, 1, p.view == View::locations ? "Start: Find" : "Start: Find  Select: Type", muted);
    }
    if(!total)
    {
        const char* empty = "No matches";
        if(p.view == View::types || (p.view == View::pokemon && p.tab == 3)) { empty = "Type chart unavailable"; }
        if(p.view == View::move) { empty = "No verified learners"; }
        if(p.view == View::moves && !pack().moves.size) { empty = "Move catalog unavailable"; }
        if(p.view == View::locations && !pack().areas.size) { empty = "Encounter data unavailable"; }
        if(p.view == View::pokemon)
        {
            const Species& species = pack().species[p.id];
            if(p.tab == 1)
            {
                empty = p.scope <= 1 && species.learn_note ? pack().text(species.learn_note) : "No moves in this view";
                if(p.scope == 3 && pack().game.tutor_note)
                {
                    empty = "No compatible tutor moves";
                    wrapped(frame, 9, pack().text(pack().game.tutor_note), muted);
                }
            }
            if(p.tab == 2) { empty = "No known evolution links"; }
            if(p.tab == 4)
            {
                const Text reason = pack().unavailable[p.id];
                empty = reason ? pack().text(reason) : "No verified locations";
            }
        }
        wrapped(frame, 6, empty, muted);
        if(list_view(p.view) && *p.query)
        {
            char query[29];
            Line(query, sizeof(query)).add("Find: ").add(p.query);
            frame.put(8, 1, query, accent, 28);
        }
        if(p.view == View::pokemon && p.tab == 1)
        {
            frame.put(16, 1, "Start: change learn method", muted);
        }
        return;
    }
    const int visible = clamp(total - p.top, 0, page_rows);
    for(int i = 0; i < visible; ++i)
    {
        const int index = p.top + i;
        const int y = p.view == View::home ? 5 + i * 2 : 4 + i;
        const Row entry = row(p, index);
        const bool active = index == p.selection;
        Ink ink = active ? selected : (entry.ink != body ? entry.ink : (i % 2 ? stripe : body));
        frame.fill(y, ink);
        if(active) { frame.put(y, 1, ">", ink); }
        const int right_size = length(entry.right);
        const int right_start = 29 - right_size;
        const int budget = right_size ? right_start - 3 : 27;
        frame.put(y, 2, entry.left, ink, budget);
        if(length(entry.left) > budget) { frame.put(y, 2 + budget - 1, "~", ink); }
        frame.put(y, right_start, entry.right, ink);
    }
    if(p.view == View::home)
    {
        wrapped(frame, 16, home_notes[p.selection], accent);
        return;
    }
    if(p.view == View::move && p.tab == move_sources)
    {
        source_details(frame, p);
        return;
    }
    char summary[30];
    Line display(summary, sizeof(summary));
    display.number(p.selection + 1).add('/').number(total);
    if(list_view(p.view) && *p.query) { display.add("  Find: ").add(p.query); }
    if(p.top) { frame.put(15, 26, "^", accent); }
    if(p.top + visible < total) { frame.put(15, 28, "v", accent); }
    frame.put(15, 1, summary, muted, 24);
    if(p.view == View::types) { frame.put(17, 1, "Type only", muted); }
    if(p.view == View::pokemon && p.tab == 1)
    {
        frame.put(16, 1, "Start: change learn method", muted);
        if(p.scope == 3 && pack().game.tutor_note) { wrapped(frame, 17, pack().text(pack().game.tutor_note), muted, 2); }
        else if(p.scope >= 2) { frame.put(17, 1, "Verified compatibility", muted); }
    }
    if(p.view == View::pokemon && p.tab == 2)
    {
        const Evolution& e = pack().evolutions[pack().species[p.id].evolutions.first + p.selection];
        char details[110];
        Line label(details, sizeof(details));
        label.add(pack().text(e.method));
        if(e.extra) { label.add(" / ").add(pack().text(e.extra)); }
        if(e.availability) { label.add(" / ").add(pack().text(e.availability)); }
        wrapped(frame, 16, details, e.availability ? warning : accent, 3);
    }
    if(p.view == View::pokemon && p.tab == 4)
    {
        Id id = pack().species_encounters[pack().species[p.id].encounters.first + p.selection];
        const Encounter& e = pack().encounters[id];
        wrapped(frame, 16, pack().text(pack().areas[e.area].name), accent);
        frame.put(18, 1, pack().text(pack().methods[e.method].name), muted);
    }
    if(p.view == View::move)
    {
        const bool machines_only = pack().game.learn_group_count == 3;
        frame.put(16, 1, machines_only ? "L Level T TM H HM" : "L Level T TM H HM U Tutor", muted);
        frame.put(17, 1, machines_only ? "Known entries only" : "E Egg / known entries only", muted);
    }
    if(p.view == View::area && pack().areas[p.id].access)
    {
        wrapped(frame, 16, pack().text(pack().areas[p.id].access), warning);
    }
    if(p.view == View::locations)
    {
        const Area& area = pack().areas[_results[p.selection]];
        wrapped(frame, 16, pack().text(area.name), accent);
    }
    if(p.view == View::method)
    {
        const Encounter& e = pack().encounters[pack().methods[p.id].encounters.first + p.selection];
        char rate[32];
        if(e.chance)
        {
            Line(rate, sizeof(rate)).number(e.chance).add("% of method encounters");
            frame.put(17, 1, rate, accent);
        }
        if(e.condition) { wrapped(frame, 16, pack().text(e.condition), muted); }
    }
}

void App::source_details(Frame& frame, const Page& p)
{
    const Move& move = pack().moves[p.id];
    const Source& source = pack().sources[move.sources.first + p.selection];
    int y = 5 + move.sources.count;
    frame.put(y++, 1, pack().text(source.place), accent, 28);
    char label[65];
    Line(label, sizeof(label)).add(source_names[source.kind]).add(" / ").add(repeat_names[source.repeat]);
    frame.put(y++, 1, label, body, 28);
    Line price(label, sizeof(label));
    if(source.kind != std::uint8_t(SourceKind::tutor)) { price.machine(move.machine); }
    if(source.cost)
    {
        if(price.size) { price.add("  "); }
        price.number(source.cost).add(currencies[source.currency]);
    }
    if(price.size) { frame.put(y++, 1, label, body, 28); }
    wrapped(frame, y, pack().text(source.detail), muted, 3);
    Line area(label, sizeof(label));
    if(source.area != none) { area.add("Area: ").add(pack().text(pack().areas[source.area].name)); }
    else { area.add("No linked area page"); }
    wrapped(frame, 17, label, source.area != none ? accent : muted);
}

void App::no_sources(Frame& frame, const Move& move)
{
    if(!pack().game.sources_verified)
    {
        wrapped(frame, 5, "Source data missing. Nothing is verified for this pack.", warning);
        return;
    }
    if(move.no_source)
    {
        wrapped(frame, 5, pack().text(move.no_source), warning, 3);
        return;
    }
    wrapped(frame, 5, "No TM, HM or move tutor teaches this in this edition.", muted);
    int known = 0;
    for(int i = 0; i < move.learners.count; ++i) { known |= pack().learners[move.learners.first + i].methods; }
    if(!known)
    {
        frame.put(8, 1, "No verified learners", muted);
        return;
    }
    frame.put(8, 1, "Pok\x81" "mon learn it by:", body);
    int y = 9;
    if(known & (1 << level_up)) { frame.put(y++, 2, "Level-up", accent); }
    if(known & (1 << egg)) { frame.put(y, 2, "Breeding (Egg move)", accent); }
}

void App::help(Frame& frame)
{
    constexpr const char* help_lines[] = {
        "D-pad       Move or change", "A / B       Open / back", "L / R       Page lists",
        "", "Start       Find in lists", "Select      Type filter",
        "Search A    Add character", "Select      Delete character", "L           Clear query",
        "B/Start/R   View results", "", "Details </> Tabs", "L/R         Evolution family",
        "Start       Learn method", "Home        Switch Game", "Exit from the emulator menu.",
    };
    const int controls = _packs.size > 1 ? 15 : 14;
    for(int i = 0; i < controls; ++i) { frame.put(4 + i, 1, help_lines[i], body); }
    frame.put(18, 1, help_lines[15], body);
}

void App::keyboard(Frame& frame)
{
    Page& p = page();
    const Page& list = _pages[_depth - 1];
    char heading[30];
    Line(heading, sizeof(heading)).add("Find: ").add(list.query).add('_');
    frame.put(1, 1, heading, banner);
    collect(list);
    char count_label[30];
    Line(count_label, sizeof(count_label)).number(_count).add(" matches");
    frame.put(2, 1, count_label, muted);
    frame.put(3, 1, list.view == View::dex ? "Name prefix or dex number" : "Enter a name prefix", muted);
    for(int i = 0; i < key_count; ++i)
    {
        const int x = (i % key_columns) * 4 + 1;
        const int y = (i / key_columns) * 2 + 5;
        const Ink ink = i == p.selection ? selected : stripe;
        const char label[] = {' ', keys[i] == ' ' ? '_' : keys[i], ' ', 0};
        frame.put(y, x, label, ink);
    }
    frame.put(18, 1, "A Add  Select Delete L Clear", muted);
    frame.put(19, 1, "B / Start / R  View results", footer);
}

void App::draw(Frame& frame)
{
    for(int i = 0; i < screen_rows; ++i)
    {
        frame.fill(i, (i == 0 || i == 1) ? banner : i == 19 ? footer : body);
    }
    Page& p = page();
    if(p.view != View::home)
    {
        const char* game_label = pack().text(pack().game.label);
        frame.put(0, 29 - length(game_label), game_label, banner);
    }
    if(p.view == View::search) { keyboard(frame); return; }
    header(frame, p);
    if(p.view == View::help) { help(frame); return; }
    if(p.view == View::pokemon && !p.tab)
    {
        const Species& species = pack().species[p.id];
        char label[30];
        Line type(label, sizeof(label));
        type.add(pack().text(pack().types[species.types[0]]));
        if(species.types[1] != no_type) { type.add(" / ").add(pack().text(pack().types[species.types[1]])); }
        frame.put(4, 1, label, accent);
        if(species.form) { wrapped(frame, 5, pack().text(species.form), muted); }
        constexpr const char* labels[] = {"HP", "Attack", "Defense", "Sp. Attack", "Sp. Defense", "Speed"};
        if(species.stats[0])
        {
            const bool single_special = pack().game.stats == StatLayout::single_special;
            int total = 0;
            for(int i = 0; i < (single_special ? 5 : 6); ++i)
            {
                const int stat = single_special && i == 4 ? 5 : i;
                total += species.stats[stat];
                const int y = 7 + i;
                const Ink ink = i % 2 ? stripe : body;
                frame.fill(y, ink);
                frame.put(y, 1, single_special && i == 3 ? "Special" : labels[stat], ink);
                Line(label, sizeof(label)).number(species.stats[stat]);
                frame.put(y, 13, label, ink);
                const int blocks = (species.stats[stat] + 14) / 15;
                for(int j = 0; j < blocks && j < 12; ++j) { frame.put(y, 17 + j, "=", ink); }
            }
            if(single_special)
            {
                frame.put(13, 1, "Total", muted);
                Line(label, sizeof(label)).number(total);
                frame.put(13, 13, label, accent);
            }
        }
        else { frame.put(7, 1, "Base stats unavailable", muted); }
        frame.put(16, 1, "Catalog entry / see Locations", muted);
        return;
    }
    if(p.view == View::move && !p.tab)
    {
        const Move& move = pack().moves[p.id];
        char buffer[8];
        frame.put(5, 1, "Type", muted);
        frame.put(5, 13, move.type != no_type ? pack().text(pack().types[move.type]) :
                  (move.category == varies ? "Variable" : "???"), accent);
        frame.put(7, 1, "Category", muted);
        frame.put(7, 13, categories[move.category], body);
        frame.put(9, 1, "Power", muted);
        frame.put(9, 13, value_label(move.power, move.power_kind, buffer), body);
        frame.put(11, 1, "Accuracy", muted);
        frame.put(11, 13, value_label(move.accuracy, move.accuracy_kind, buffer), body);
        if(move.accuracy_kind == numeric) { frame.put(11, 13 + length(buffer), "%", body); }
        frame.put(13, 1, "PP", muted);
        frame.put(13, 13, value_label(move.pp, move.pp ? numeric : missing, buffer), body);
        if(move.machine)
        {
            frame.put(15, 1, "Machine", muted);
            Line(buffer, sizeof(buffer)).machine(move.machine);
            frame.put(15, 13, buffer, accent);
        }
        if(pack().game.move_split == MoveSplit::by_type)
        {
            frame.put(17, 1, "Category follows type", accent);
        }
        frame.put(18, 1, "Where to Obtain: press Left", muted);
        return;
    }
    collect(p);
    jump(p, 0, count(p));
    build_rows(frame, p);
    if(p.view == View::encounter)
    {
        const Encounter& encounter = pack().encounters[p.id];
        const Area& area = pack().areas[encounter.area];
        char label[29];
        Line line(label, sizeof(label));
        line.levels(encounter.low, encounter.high);
        if(encounter.chance) { line.add(" / ").number(encounter.chance).add("% of method"); }
        frame.put(8, 1, label, accent);
        if(encounter.condition) { wrapped(frame, 10, pack().text(encounter.condition), muted); }
        if(area.access) { wrapped(frame, 12, pack().text(area.access), warning); }
        frame.put(17, 1, "Known encounter", muted);
    }
}
}
