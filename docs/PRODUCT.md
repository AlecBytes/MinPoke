# Product direction

## Vision
A quick-reference companion that feels natural on MinUI handhelds. The user can look up information without needing a phone or Wi-Fi. Initial game: original Pokémon FireRed (not LeafGreen or a ROM hack).

## Design principles
- Fast launch, short navigation paths, readable small-screen layout.
- D-pad and physical buttons only. A selects; B backs out. Use shoulder buttons for efficient navigation when appropriate.
- Game-version-specific data; never silently mix generations or game versions.
- Offline by default. No user accounts, ads or telemetry.
- Native MinUI tool, not an emulator ROM or a web app.

## Planned FireRed guide
- Pokédex: browse by name or Pokédex number; Kanto/regional scope with clear labeling, and clarify National Dex/postgame coverage when implementing.
- Pokémon details: types, basic stats, level-up moves, evolution methods/levels. Switching between members of an evolution family should retain the current information tab, particularly level-up moves. Handle branches and non-level evolutions explicitly.
- Type matchups: choose one attacking or defending type to see multipliers, strengths, weaknesses and immunities; use Generation III mechanics. Dual-type Pokémon matchups are a candidate for the details view.
- Additional candidate modules: move reference and wild encounter locations. TM/HM details, items, gym leaders and Elite Four are potential later extensions, not committed first-release requirements.

## Milestones (provisional)
1. **0.0.1 / issue #1**: Native launch, one placeholder menu, button input, clean exit and hardware validation.
2. **0.0.2 / issue #4**: Offline FireRed Kanto and National Pokédex, sorting, type details and versioned game packs.
3. Pokémon details, level-up moves and evolution navigation.
4. Interactive type matchups.
5. Additional reference modules and polish, as separately scoped.

Only the assigned issue authorizes implementation. Dex membership describes the scope of the reference list. Encounter availability is a separate feature.
