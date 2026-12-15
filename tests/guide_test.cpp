#include "compiled_pack.hpp"
#include "guide.hpp"

#include <cassert>
#include <cstring>
#include <cstdio>
#include <initializer_list>
#include <string>

using namespace guide;
using B = Button;

namespace
{
const Pack& pack = compiled::pack;

void keys(App& app, std::initializer_list<Button> presses)
{
    for(Button press : presses) { app.press(press); }
}

std::string screen(App& app)
{
    Frame frame;
    app.draw(frame);
    std::string output;
    for(const auto& row : frame.cells)
    {
        for(Cell cell : row) { output += char(cell.glyph); }
        output += '\n';
    }
    return output;
}

void shown(App& app, const char* text)
{
    const auto content = screen(app);
    if(content.find(text) == std::string::npos)
    {
        std::fprintf(stderr, "Missing %s from:\n%s", text, content.c_str());
        assert(false);
    }
}

void hidden(App& app, const char* text) { assert(screen(app).find(text) == std::string::npos); }

// Search for one move from Home, then open its Where to Obtain tab.
[[maybe_unused]] void sources(App& app, const char* query)
{
    constexpr const char* alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 -.'";
    while(app.depth()) { app.press(B::b); }
    for(int i = 0; i < 6; ++i) { app.press(B::up); }
    keys(app, {B::down, B::down, B::a, B::start});
    int cursor = 0;
    for(const char* letter = query; *letter; ++letter)
    {
        const int target = int(std::strchr(alphabet, *letter) - alphabet);
        for(; cursor < target; ++cursor) { app.press(B::right); }
        for(; cursor > target; --cursor) { app.press(B::left); }
        app.press(B::a);
    }
    keys(app, {B::start, B::a, B::left});
    assert(app.current().view == View::move && app.current().tab == move_sources);
    shown(app, "Where to Obtain");
}

int type(const char* name)
{
    for(int i = 0; i < pack.types.size; ++i)
    {
        if(std::strcmp(pack.text(pack.types[i]), name) == 0) { return i; }
    }
    assert(false);
    return 0;
}

Id species(const char* name)
{
    for(Id i = 0; i < pack.species.size; ++i)
    {
        if(std::strcmp(pack.text(pack.species[i].name), name) == 0) { return i; }
    }
    assert(false);
    return none;
}

const Move& move(const char* name)
{
    for(int i = 0; i < pack.moves.size; ++i)
    {
        if(std::strcmp(pack.text(pack.moves[i].name), name) == 0) { return pack.moves[i]; }
    }
    assert(false);
    return pack.moves[0];
}

bool learns(Id sid, const Move& target, int method, int value)
{
    const Range range = pack.species[sid].learns;
    for(int i = range.first; i < range.first + range.count; ++i)
    {
        const Learn& row = pack.learns[i];
        if(&pack.moves[row.move] == &target && row.method == method && row.value == value)
        {
            return true;
        }
    }
    return false;
}

[[maybe_unused]] void test_data()
{
    assert(pack.species.size == 386 && pack.moves.size == 354);
    assert(pack.dexes[0].entries.count == 151 && pack.dexes[1].entries.count == 386);
    assert(pack.species[species("Clefairy")].types[0] == type("Normal"));
    assert(pack.multiplier(type("Ghost"), type("Steel")) == 1);
    assert(pack.multiplier(type("Dark"), type("Steel")) == 1);
    assert(pack.multiplier(type("Normal"), type("Ghost")) == 0);
    assert(pack.multiplier(type("Ghost"), type("Normal")) == 0);
    assert(combined_multiplier(pack, type("Rock"), type("Fire"), type("Flying")) == 16);
    assert(combined_multiplier(pack, type("Electric"), type("Water"), type("Ground")) == 0);
    assert(combined_multiplier(pack, type("Fire"), type("Grass"), type("Water")) == 4);
    assert(combined_multiplier(pack, type("Grass"), type("Steel"), type("Flying")) == 1);
    assert(move("Bite").category == special);
    assert(move("Shadow Ball").category == physical);
    assert(move("Shadow Ball").machine == 30);
    assert(move("Toxic").machine == 6);
    assert(move("Surf").machine == hm_offset + 3);
    assert(!move("Growl").machine);
    bool filled[hm_offset + 9] = {};
    for(int i = 0; i < pack.moves.size; ++i)
    {
        const int machine = pack.moves[i].machine;
        if(!machine) { continue; }
        assert(machine < hm_offset + 9 && !filled[machine]);
        filled[machine] = true;
    }
    assert(pack.tm_moves.size == 50 && pack.hm_moves.size == 8);
    for(int i = 0; i < pack.tm_moves.size; ++i)
    {
        assert(filled[i + 1] && pack.moves[pack.tm_moves[i]].machine == i + 1);
    }
    for(int i = 0; i < pack.hm_moves.size; ++i)
    {
        assert(filled[hm_offset + i + 1] && pack.moves[pack.hm_moves[i]].machine == hm_offset + i + 1);
    }
    assert(move("Growl").category == status);
    assert(move("Swift").accuracy_kind == never_miss && move("Swift").power == 60);
    assert(move("Seismic Toss").power_kind == fixed_damage);
    assert(move("Fissure").power_kind == one_hit_ko);
    assert(move("Spit Up").accuracy_kind == no_standard_roll);
    assert(move("Low Kick").power_kind == variable);
    const Id gloom = species("Gloom");
    assert(pack.species[gloom].evolutions.count == 3);
    assert(learns(gloom, move("Acid"), level_up, 24));
    assert(pack.species[species("Eevee")].evolutions.count == 5);
    assert(learns(species("Pikachu"), move("Surf"), hm, 3) == false);
    assert(learns(species("Blastoise"), move("Surf"), hm, 3));
    assert(learns(species("Bulbasaur"), move("Toxic"), guide::tm, 6));
    assert(learns(species("Bulbasaur"), move("Substitute"), tutor, 0));
    assert(learns(species("Bulbasaur"), move("Charm"), egg, 0));
    assert(pack.species[species("Sandshrew")].encounters.count == 0);
    assert(pack.unavailable[species("Sandshrew")] != 0);
    assert(pack.species[species("Ekans")].encounters.count > 0);
    bool route_one = false, safari = false, trade = false, postgame = false, surf = false, fish = false;
    for(int i = 0; i < pack.encounters.size; ++i)
    {
        const Encounter& e = pack.encounters[i];
        const char* area = pack.text(pack.areas[e.area].name);
        const char* method = pack.text(pack.methods[e.method].name);
        if(std::strcmp(area, "Route 1") == 0 && e.species == species("Pidgey"))
        {
            route_one = e.low == 2 && e.high == 5 && e.chance == 50;
        }
        if(std::strstr(area, "Safari Zone")) { safari |= e.chance > 0; }
        if(std::strcmp(method, "In-game trade") == 0) { trade |= e.condition && !e.chance; }
        if(std::strstr(area, "Cerulean Cave")) { postgame |= pack.areas[e.area].access != 0; }
        surf |= std::strcmp(method, "Surf") == 0 && e.chance > 0;
        fish |= std::strcmp(method, "Old Rod") == 0 && e.chance > 0;
    }
    assert(route_one && safari && trade && postgame && surf && fish);
    assert(matches("mr. m", "Mr. Mime"));
    assert(matches("NIDORAN\x7f", "Nidoran\x7f"));
    assert(!matches("NIDORAN\x7f", "Nidoran\x80"));
    assert(matches("025", "Pikachu", 25));
    assert(matches("125", "125 Road"));
    assert(!matches("12", "Pikachu", 25));
}

[[maybe_unused]] void test_navigation()
{
    App app(pack);
    shown(app, "MinPoke");
    keys(app, {B::a, B::right, B::r, B::r});
    const auto before = screen(app);
    keys(app, {B::a, B::right, B::a, B::b, B::r, B::b});
    assert(screen(app) == before);
    keys(app, {B::start, B::a, B::a, B::b});
    shown(app, "No matches");
    shown(app, "Find: AA");
    shown(app, "Select: Type");
    keys(app, {B::start, B::l, B::select, B::b, B::left});
    shown(app, "National");
    keys(app, {B::start, B::down, B::down, B::down, B::down, B::right, B::a, B::right, B::right,
               B::right, B::right, B::right, B::a, B::left, B::left, B::a,
               B::start});
    shown(app, "#386 Deoxys");
    keys(app, {B::a});
    shown(app, "Attack Forme");
    keys(app, {B::b, B::b, B::down, B::a});
    shown(app, "Offense");
    keys(app, {B::a, B::right, B::r});
    shown(app, "Defense");
    keys(app, {B::b, B::down, B::a});
    shown(app, "Absorb");
    const auto all_moves = screen(app);
    keys(app, {B::right});
    shown(app, "Sort Moves");
    keys(app, {B::down, B::b});
    assert(screen(app) == all_moves);
    keys(app, {B::right, B::down, B::down, B::a});
    shown(app, "1/50");
    shown(app, "TM01 Focus Punch");
    shown(app, "TM02 Dragon Claw");
    const auto tm_moves = screen(app);
    keys(app, {B::a});
    shown(app, "Machine");
    shown(app, "TM01");
    keys(app, {B::b});
    assert(screen(app) == tm_moves);
    keys(app, {B::right, B::down, B::a});
    shown(app, "1/8");
    shown(app, "Cut");
    assert(screen(app).find("HM01") == std::string::npos);
    assert(screen(app).find("Focus Punch") == std::string::npos);
    keys(app, {B::right, B::up, B::up, B::up, B::a});
    assert(screen(app) == all_moves);
    keys(app, {B::a, B::right, B::down, B::a});
    assert(app.current().view == View::pokemon);
    keys(app, {B::b, B::b, B::b, B::down, B::a, B::a, B::a, B::a});
    shown(app, "Encounter");
    const auto selected_encounter = screen(app);
    keys(app, {B::a, B::b});
    assert(screen(app) == selected_encounter);
    keys(app, {B::down, B::a});
    assert(app.current().view == View::area);
}

[[maybe_unused]] void test_sources()
{
    App app(pack);
    sources(app, "GIGA DRAIN");
    for(const char* text : {"Celadon Gym", "Gym reward / One time only", "TM19", "Defeat Erika.", "Area: Celadon City"})
    {
        shown(app, text);
    }
    const auto gym = screen(app);
    keys(app, {B::a});
    assert(app.current().view == View::area);
    shown(app, "Celadon City");
    keys(app, {B::b});
    assert(screen(app) == gym);
    keys(app, {B::right});
    shown(app, "Giga Drain");
    shown(app, "Category");
    keys(app, {B::right});
    shown(app, "Known compatible species");
    keys(app, {B::right});
    assert(screen(app) == gym);
    keys(app, {B::b});
    shown(app, "Find: GIGA DRAIN");

    // A ground item and a shop. The selection survives a visit to the area.
    sources(app, "ROAR");
    shown(app, "Ground item / One time only");
    keys(app, {B::down});
    shown(app, "Shop / Repeatable");
    shown(app, "TM05  1000 Pok\x81" "dollars");
    const auto shop = screen(app);
    keys(app, {B::a, B::a, B::b, B::b});
    assert(screen(app) == shop);

    sources(app, "THUNDERBOLT");
    shown(app, "Game Corner / Repeatable");
    shown(app, "TM24  4000 coins");
    sources(app, "FLASH");
    shown(app, "HM05");
    shown(app, "Own 10 species");
    const auto unlinked = screen(app);
    shown(app, "No linked area page");
    keys(app, {B::a});
    assert(screen(app) == unlinked);
    sources(app, "MIMIC");
    shown(app, "Move tutor / One time only");
    shown(app, "Costs one Poke Doll.");
    hidden(app, "TM");

    // Three empty states stay distinct.
    sources(app, "DIVE");
    shown(app, "HM08 cannot be obtained in");
    sources(app, "TACKLE");
    shown(app, "No TM, HM or move tutor");
    shown(app, "Level-up");
    hidden(app, "cannot be obtained");
    keys(app, {B::a});
    assert(app.current().view == View::move && app.current().tab == move_learners);
    shown(app, "Known compatible species");
}

#if TEST_FIXTURE == 4
void test_edition_sources(App& app, const Pack& game)
{
    assert(game.game.sources_verified);
    for(int i = 0; i < game.moves.size; ++i)
    {
        const Move& move = game.moves[i];
        int known = 0;
        for(int j = 0; j < move.learners.count; ++j) { known |= game.learners[move.learners.first + j].methods; }
        const bool taught = move.machine || (known & (1 << tutor));
        assert(taught == (move.sources.count || move.no_source));
        for(int j = 0; j < move.sources.count; ++j)
        {
            const Source& source = game.sources[move.sources.first + j];
            assert(source.area == none || source.area < game.areas.size);
        }
    }
    const std::string name = game.text(game.game.label);
    struct { const char* edition; const char* move; const char* expected; } cases[] = {
        {"LeafGreen", "GIGA DRAIN", "Defeat Erika."}, {"LeafGreen", "DIVE", "HM08 cannot be obtained in"},
        {"Ruby", "WATERFALL", "Cave of Origin B3F"}, {"Sapphire", "WATERFALL", "Cave of Origin B3F"},
        {"Emerald", "WATERFALL", "Talk to Wallace once"}, {"Emerald", "SOFT-BOILED", "16 Battle Points"},
        {"Emerald", "SWAGGER", "Move tutor / One time only"}, {"Ruby", "SWAGGER", "No TM, HM or move tutor"},
        {"Emerald", "DOUBLE TEAM", "Hidden item / One time only"}, {"Emerald", "RETURN", "Prof. Cozmo's"},
        {"Gold", "FLAMETHROWER", "No TM, HM or move tutor"}, {"Crystal", "FLAMETHROWER", "4000 coins"},
        {"Silver", "FRUSTRATION", "Once per week"}, {"Gold", "PSYCH UP", "Held in a trade / Repeatable"},
        {"Red", "ICE BEAM", "Fresh Water."}, {"Blue", "MEGA DRAIN", "Celadon Gym"},
        {"Yellow", "DRAGON RAGE", "3300 coins"},
    };
    for(const auto& entry : cases)
    {
        if(name != entry.edition) { continue; }
        sources(app, entry.move);
        shown(app, entry.expected);
    }
    while(app.depth()) { app.press(B::b); }
    for(int i = 0; i < 6; ++i) { app.press(B::up); }
}

void test_editions()
{
    constexpr const char* names[] = {"FireRed", "LeafGreen", "Ruby", "Sapphire", "Emerald"};
    constexpr const char* forms[] = {"Attack Forme", "Defense Forme", "Normal Forme", "Normal Forme", "Speed Forme"};
    constexpr int speeds[] = {150, 90, 150, 150, 180};
    assert(compiled::packs.size == 11 && compiled::default_game == 6);
    App app(compiled::packs, compiled::default_game);
    for(int game = 0; game < 5; ++game)
    {
        const Pack& edition = *compiled::packs[game + 6];
        assert(edition.game.generation == 3);
        assert(std::strcmp(edition.text(edition.game.label), names[game]) == 0);
        assert(edition.species.size == 386 && edition.moves.size == 354);
        assert(edition.tm_moves.size == 50 && edition.hm_moves.size == 8);
        assert(edition.dexes[0].entries.count == (game < 2 ? 151 : 202));
        assert(edition.dexes[1].entries.count == 386);
        Id treecko = species("Treecko");
        Id deoxys = species("Deoxys");
        assert(edition.numbers[deoxys] == 386);
        assert(std::strcmp(edition.text(edition.species[deoxys].form), forms[game]) == 0);
        assert(edition.species[deoxys].stats[5] == speeds[game]);
        assert(edition.species[deoxys].encounters.count == (game == 2 || game == 3 ? 0 : 1));
        assert((edition.species[species("Ekans")].encounters.count > 0) == (game == 0));
        assert((edition.species[species("Zangoose")].encounters.count > 0) == (game == 2));
        assert((edition.species[species("Seviper")].encounters.count > 0) == (game >= 3));
        if(game >= 2)
        {
            const DexEntry& first = edition.dex_entries[edition.dexes[0].entries.first];
            assert(first.number == 1 && first.species == treecko);
        }

        shown(app, names[game]);
        test_edition_sources(app, edition);
        keys(app, {B::a, B::a});
        shown(app, game < 2 ? "Bulbasaur" : "Treecko");
        keys(app, {B::right, B::a});
        assert(app.current().view == View::move);
        keys(app, {B::b, B::b, B::b, B::r, B::a});
        assert(app.current().view == View::games && app.current().selection == game + 6);
        keys(app, {game == 4 ? B::l : B::down, B::a});
        assert(app.depth() == 0 && app.current().selection == 0);
    }
    constexpr const char* kanto[] = {"Red", "Blue", "Yellow"};
    for(int i = 0; i < 3; ++i)
    {
        const Pack& game = *compiled::packs[i];
        assert(game.game.generation == 1 && game.game.stats == StatLayout::single_special);
        assert(game.species.size == 151 && game.moves.size == 165 && game.types.size == 15);
        assert(game.tm_moves.size == 50 && game.hm_moves.size == 5);
        assert(game.dexes.size == 1 && game.dexes[0].entries.count == 151);
        const Species& magnet = game.species[80];
        assert(magnet.types[1] == no_type && magnet.stats[3] == 95 && !magnet.stats[4]);
        assert(std::strcmp(game.text(game.types[magnet.types[0]]), "Electric") == 0);
        auto type_id = [&](const char* name) {
            for(int t = 0; t < game.types.size; ++t)
            {
                if(std::strcmp(game.text(game.types[t]), name) == 0) { return t; }
            }
            assert(false);
            return -1;
        };
        assert(game.multiplier(type_id("Ghost"), type_id("Psychic")) == 0);
        assert(game.multiplier(type_id("Bug"), type_id("Poison")) == 4);
        assert(game.multiplier(type_id("Poison"), type_id("Bug")) == 4);
        assert(game.multiplier(type_id("Ice"), type_id("Fire")) == 2);
        assert(game.moves[43].category == physical && game.moves[43].type == type_id("Normal"));
        assert(bool(game.species[22].encounters.count) == (i == 0)); // Ekans
        assert(bool(game.species[26].encounters.count) == (i != 0)); // Sandshrew
        assert(!game.species[150].encounters.count && game.unavailable[150]);
        const Species& pika = game.species[24];
        assert(bool(game.evolutions[pika.evolutions.first].availability) == (i == 2));
        bool thunderbolt = false;
        bool fly = false;
        for(int j = 0; j < game.learns.size; ++j)
        {
            const Learn& row = game.learns[j];
            assert(row.method <= hm);
            if(j >= pika.learns.first && j < pika.learns.first + pika.learns.count)
            {
                if(row.method == level_up && row.move == 84 && row.value == 26) { thunderbolt = true; }
            }
        }
        const Range learners = game.moves[18].learners;
        for(int j = learners.first; j < learners.first + learners.count; ++j)
        {
            if(game.learners[j].species == 5) { fly = true; } // Charizard
        }
        assert(thunderbolt == (i == 2) && fly == (i == 2));
        shown(app, kanto[i]);
        test_edition_sources(app, game);
        keys(app, {B::a, B::a});
        shown(app, "Special");
        shown(app, "253"); // Bulbasaur: 45 + 49 + 49 + 65 + 45
        assert(screen(app).find("Sp. Defense") == std::string::npos);
        keys(app, {B::right, B::start, B::start});
        shown(app, "TM/HM");
        keys(app, {B::start});
        shown(app, "All");
        keys(app, {B::a, B::right});
        assert(screen(app).find("Tutor") == std::string::npos);
        keys(app, {B::b, B::b, B::b, B::r, B::a, B::down, B::a});
    }
    constexpr const char* johto[] = {"Gold", "Silver", "Crystal"};
    for(int i = 0; i < 3; ++i)
    {
        const Pack& game = *compiled::packs[i + 3];
        assert(game.game.generation == 2 && game.species.size == 251 && game.moves.size == 251);
        assert(game.types.size == 17 && game.tm_moves.size == 50 && game.hm_moves.size == 7);
        assert(game.dexes[0].entries.count == 251 && game.dexes[1].entries.count == 251);
        const Species& magnet = game.species[80];
        assert(std::strcmp(game.text(game.types[magnet.types[1]]), "Steel") == 0);
        assert(magnet.stats[3] == 95 && magnet.stats[4] == 55);
        assert(game.moves[173].type == no_type && game.moves[173].category == status);
        assert(game.moves[43].category == special); // Bite
        assert(game.moves[1].category == physical);
        assert(game.moves[249].machine == hm_offset + 6);
        assert(game.species[132].evolutions.count == 5);
        assert(bool(game.species[164].encounters.count) == (i != 0)); // Ledyba
        assert(bool(game.species[166].encounters.count) == (i != 1)); // Spinarak
        int tutors = 0;
        for(int j = 0; j < game.learns.size; ++j) { tutors += game.learns[j].method == tutor; }
        assert(tutors == (i == 2 ? 220 : 0));
        shown(app, johto[i]);
        test_edition_sources(app, game);
        keys(app, {B::a, B::a});
        shown(app, "#001 Chikorita");
        keys(app, {B::b, B::left, B::a});
        shown(app, "#001 Bulbasaur");
        keys(app, {B::right, B::a});
        assert(app.current().view == View::move);
        keys(app, {B::b, B::b, B::b, B::r, B::a, B::down, B::a});
    }
    shown(app, "FireRed field guide");
}
#endif

#if TEST_FIXTURE == 3
void test_switching()
{
    App app(compiled::packs, compiled::default_game);
    assert(compiled::packs.size == 2);
    shown(app, "FireRed field guide");
    keys(app, {B::a, B::left, B::right, B::start, B::a, B::b, B::select, B::down, B::a});
    assert(app.current().scope == 1 && app.current().alphabetical);
    assert(app.current().query[0] && app.current().type == 0);
    keys(app, {B::b, B::r, B::a});
    assert(app.current().view == View::games && app.current().selection == compiled::default_game);
    shown(app, "Gen 3");
    shown(app, "Clockwork");
    const auto picker = screen(app);
    keys(app, {B::b, B::a});
    assert(screen(app) == picker);

    keys(app, {B::up, B::a});
    assert(app.depth() == 0 && app.current().selection == 0);
    shown(app, "Clockwork field guide");
    keys(app, {B::a, B::a, B::right, B::right});
    assert(app.current().view == View::pokemon);
    shown(app, "Air Spring");
    keys(app, {B::a});
    assert(app.current().id == 1);
    shown(app, "Align three gears");
    keys(app, {B::b, B::b, B::r, B::a, B::down, B::a});
    shown(app, "FireRed field guide");
    keys(app, {B::a});
    assert(app.current().scope == 0 && !app.current().alphabetical);
    assert(!app.current().query[0] && app.current().type == -1);
    shown(app, "Bulbasaur");
}
#endif

[[maybe_unused]] void test_fixture()
{
    assert(pack.species.size > 0);
#if TEST_FIXTURE == 2
    assert(pack.types.size == 2);
    assert(combined_multiplier(pack, 0, 0, 1) == 8);
#endif
    App app(pack);
    keys(app, {B::a, B::right});
    assert(pack.species.size >= 2);
    keys(app, {B::a});
    shown(app, "Base stats unavailable");
    keys(app, {B::right, B::right, B::right});
#if TEST_FIXTURE == 2
    shown(app, "Type only");
#else
    shown(app, "Type chart unavailable");
#endif
    keys(app, {B::right});
    shown(app, "No verified locations");
    if(pack.moves.size)
    {
        keys(app, {B::b, B::b, B::down, B::down, B::a, B::a, B::left});
        shown(app, "Source data missing.");
    }
}
}

int main()
{
#if TEST_FIXTURE == 4
    test_editions();
#elif TEST_FIXTURE == 3
    test_switching();
#elif TEST_FIXTURE
    test_fixture();
#else
    test_data();
    test_navigation();
    test_sources();
#endif
}
