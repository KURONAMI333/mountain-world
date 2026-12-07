# Changelog

All notable changes to Mountain World follow this file. Versions before 1.0.0
were development-only and not released.

## [3.0.0] — 2026-12-07

Requires Isekai API 3.0.1. Custom mountain terrain (offset, factor and
jaggedness), a snow line at Y 195, a tree line at Y 185, mountain fog, and a
world-type preset replace the 1.x overworld override.

### Changed
- **Mountain World is now a world type, not an overworld replacement.** Create a
  new world with the vanilla world untouched, then pick **Mountain World** in
  the world type list. The vanilla overworld noise-settings override
  (`data/minecraft/worldgen/noise_settings/overworld.json`) is gone, so Mountain
  World no longer fights other terrain mods (Tropical, Tundra, Terralith, BYG)
  over the same file. Worlds made by an earlier version keep their explored
  chunks but generate vanilla terrain in unvisited areas, so the boundary is a
  visible seam — play an old save on the version that created it.
- The mountain noise settings moved to
  `data/mountain_world/worldgen/noise_settings/mountain.json` with custom
  offset, factor and jaggedness density functions (replacing vanilla amplified
  terrain) and a two-layer snow line at Y 195, with its own dimension type at
  `data/mountain_world/dimension_type/mountain.json` (vanilla overworld rules,
  vanilla sky and clouds) and a world preset at
  `data/mountain_world/worldgen/world_preset/mountain_world.json`. The preset is
  merged into the vanilla `world_preset/normal` tag, which is what puts it in the
  create-world list.
- The worldshape applies only to dimensions using the Mountain World dimension
  type (`required_dimension_types`), so a vanilla world in the same save is left
  alone.
- The biome and structure modifiers now reference the worldshape
  (`apply_worldshape_ref` / `apply_worldshape_structures_ref`) instead of
  carrying an inline copy, so the worldshape JSON is the single source of truth.
- **Ore bands are no longer stretched.** `ore_strategy` is `identity`, so every
  ore keeps its vanilla Y band and the chasms below Y 80 carry the low bands
  (diamond, redstone, lapis, gold) again.
- **The worldshape covers every overworld biome.** `applies_to` is the
  `#minecraft:is_overworld` tag instead of a 38-biome list, so the ocean,
  badlands and cave biomes that were missing now get the same rules.
- **Ocean structures are back.** The `never` predicates for monument, shipwreck,
  shipwreck_beached, buried_treasure and the two ocean ruins are gone, so the
  sea generates its vanilla content.
- **The sky and fog colours are gone.** The worldshape no longer overrides
  `sky_color` / `fog_color`, so each biome shows its vanilla sky and fog.
- **The fog closes in on the mountain.** Both worldshape layers set the fog to
  start at 64 blocks and end at 256, so the far peaks fade into haze a little
  earlier than vanilla. The fog colour is still each biome's vanilla colour.
- **Trees stop below the snow line.** Trees no longer grow from Y185 upward, so
  the snowy peaks are bare snow and rock instead of carrying forest.

### Fixed
- **The blanket Y gate on structures is gone.**
  `default_structure_predicate` is `solid_floor` with `min_clearance` 0. The
  previous `y_in_range 80..300` rejected every structure whose generation stub
  sat below Y 80, so mineshafts, ancient cities, trial chambers and ocean
  structures never generated.
- **Strongholds always generate.** The old predicate tested a constant Y and
  could never move a stronghold; it is replaced by `isekai_api:always`, so the
  End stays reachable. The README no longer claims strongholds sit in chasms.

## [1.1.0] — 2026-08-05

Requires Isekai API 2.x. No world-generation change: terrain, biomes, ores,
structures and surface blocks are identical to 1.0.0.

### Changed
- `data/minecraft/worldgen/noise_settings/overworld.json` states the surface
  as Isekai's `isekai_api:vanilla_overworld_surface` delegate instead of an
  expanded copy of the vanilla surface-rule tree — 2541 → 389 lines. The
  delegate reconstructs the same vanilla overworld surface at runtime, so the
  emitted blocks are unchanged. `aquifers_enabled` and `ore_veins_enabled`
  stay `true`, so no router axis is zeroed.
- Worldshape and biome-source `"type"` ids use the canonical `isekai_api:`
  prefix (the bare `isekai:` prefix is deprecated in Isekai API 2.x).
- The build resolves Isekai API from its raw-URL maven repo, so this repo
  builds without a sibling checkout.

## [1.0.0] — 2026-05-28

First public release. Datapack-only all-mountain overworld built on Isekai API.

### World transformation
- `data/minecraft/worldgen/noise_settings/overworld.json` — overlay using
  vanilla `amplified` preset (3× vertical scale; peaks Y 280+, chasms below 0).
- `data/mountain_world/neoforge/biome_modifier/apply_mountain.json` — Isekai
  `apply_worldshape` modifier:
  - `playable_range` Y=80..300, trapezoid distribution
  - `ore_strategy: linear` — vanilla ore Y bands stretch across the mountain
  - per-structure predicates:
    - `village_{plains,savanna,taiga,desert}` → valleys (Y 80..140 + solid_floor 4)
    - `village_snowy` → high glacier band (Y 200..280 + solid_floor 4)
    - `stronghold` → deepest chasms (Y &lt;= 30)
    - ocean / shipwreck / buried_treasure → never
  - 36 surface biomes in `applies_to`
  - sky color #79CCFD, fog color #AF00FF (cold high-altitude tint)
- `data/mountain_world/neoforge/structure_modifier/apply_mountain.json` —
  clears biome filters for ocean structures.

### Java surface
- Single `MountainWorld.java` `@Mod` entry. Smoke-tests Isekai facade only.

### Known limitations
- New worlds only — already-generated chunks keep prior terrain.
- Conflicts with any mod that overlays
  `data/minecraft/worldgen/noise_settings/overworld.json`.
