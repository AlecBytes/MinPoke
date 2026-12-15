#pragma once

#include <cstdint>

namespace guide
{
using Id = std::uint16_t;
using Text = std::uint16_t;
inline constexpr Id none = 65535;
inline constexpr std::uint8_t no_type = 255;
inline constexpr int hm_offset = 100;

struct Range { Id first, count; };

template<class T>
struct Table
{
    const T* data;
    int size;
    constexpr const T& operator[](int index) const { return data[index]; }
};

enum Method : std::uint8_t { level_up, tm, hm, tutor, egg };
enum Category : std::uint8_t { status, physical, special, varies, unknown };
enum Value : std::uint8_t { missing, numeric, inapplicable, variable, fixed_damage, never_miss, one_hit_ko, no_standard_roll };
enum class SourceKind : std::uint8_t { gym, found, hidden, gift, shop, coins, tutor, pickup, prize, trade };
enum class Currency : std::uint8_t { none, money, coins, battle_points };
enum class Repeat : std::uint8_t { unknown, once, repeatable, weekly };
struct Species
{
    Text name, form, learn_note;
    std::uint8_t types[2], stats[6];
    Range learns, evolutions, family, encounters;
};
struct Move
{
    Text name;
    std::uint8_t type, category, pp, power, accuracy, power_kind, accuracy_kind;
    std::uint8_t machine;  // Zero if unknown, TM number, or HM number plus hm_offset.
    Range learners, sources;
    Text no_source;  // Why a machine in the compatibility data cannot be obtained.
};
struct Learn { Id move; std::uint8_t method, value; };
struct Learner { Id species; std::uint8_t methods; };
struct Source { Text place, detail; Id area, cost; std::uint8_t kind, currency, repeat; };
struct Evolution { Id target; Text method, extra, availability; bool incoming; };
struct Dex { Text name; Range entries; };
struct DexEntry { Id species, number; };
struct Area { Text name, parent, access; Range methods; };
struct AreaMethod { Text name; Range encounters; };
struct Encounter
{
    Id species, area, method;
    Text condition;
    std::uint8_t low, high, chance;
};
enum class StatLayout : std::uint8_t { split_special, single_special };
enum class MoveSplit : std::uint8_t { unspecified, by_type, by_move };
struct Game
{
    Text id, label, version, language, revision;
    std::uint8_t generation;
    StatLayout stats;
    MoveSplit move_split;
    Text tutor_note;
    std::uint8_t learn_group_count;  // Includes the unfiltered view.
    bool sources_verified;  // False when the pack has no acquisition table.
};

struct Pack
{
    const char* strings;
    Game game;
    Table<Species> species;
    Table<Move> moves;
    Table<Learn> learns;
    Table<Learner> learners;
    Table<Source> sources;
    Table<Evolution> evolutions;
    Table<Id> families, species_encounters, species_az, moves_az, tm_moves, hm_moves;
    Table<Text> types;
    const std::uint8_t* effectiveness;
    Table<Dex> dexes;
    Table<DexEntry> dex_entries;
    Table<Id> numbers;
    Table<Area> areas;
    Table<AreaMethod> methods;
    Table<Encounter> encounters;
    Table<Text> unavailable;

    const char* text(Text id) const { return strings + id; }
    int multiplier(int attack, int defend) const
    {
        return effectiveness[attack * types.size + defend];
    }
};
}
