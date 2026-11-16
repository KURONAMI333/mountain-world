# Mountain World

> A selectable world type: the overworld becomes all mountain, all the time. Y 80..300 is playable, valleys cut down past Y 0 into chasms, and everything above Y 195 is under permanent snow. Vertical traversal is the game.

[![License: All Rights Reserved](https://img.shields.io/badge/License-All%20Rights%20Reserved-lightgrey.svg)](LICENSE)
[![NeoForge 1.21.1](https://img.shields.io/badge/NeoForge-1.21.1-orange.svg)](https://neoforged.net)
[![Depends on Isekai API](https://img.shields.io/badge/Depends-Isekai%20API%203.0.1-9333ea)](https://github.com/KURONAMI333/isekai-api)

---

## Concept

There is no plain, no flat coast, no horizontal expanse — only slope, valley, and peak. Vanilla ores, structures, and mobs are remapped via [Isekai API](https://github.com/KURONAMI333/isekai-api): villages sit in valleys, glaciers cap the highest peaks.

Pairs naturally with bridge / rope / climbing / glider mods (YUNG's Bridges, Sophisticated Ropes, Iron Jetpacks, Create: Aeronautics).

## How it works

Mountain World ships **only datapack JSON** apart from a one-class mod entry point. The create-world entry is a world preset, and no vanilla file is replaced:

1. **`data/mountain_world/worldgen/world_preset/mountain_world.json`** — the world type shown in the create-world screen, plus `data/mountain_world/dimension_type/mountain.json` (vanilla overworld rules, vanilla sky and clouds). The preset is added to the vanilla `world_preset/normal` tag, so it appears in the world type list alongside Default.
2. **`data/mountain_world/worldgen/noise_settings/mountain.json`** — this world type's own noise settings: its own `offset`, `factor` and `jaggedness` density functions (tuned for tall ridged mountains with plateau floors). Terrain easily reaches Y=280+ and bottoms out below Y=0. Its `surface_rule` puts `isekai_api:worldshape_surface_top` ahead of the vanilla overworld rule, gated by `above_preliminary_surface` and `water`, so the snow line only touches the block you can stand on and never a lake bed or a cave floor.
3. **`data/mountain_world/isekai/layered_worldshape/mountain.json`** — the worldshape, split into two Y layers so the snow line exists. It applies only to dimensions using this world type's dimension type (`required_dimension_types`), so vanilla and other world types are left alone:
   - `playable_range` Y=80..300 with `trapezoid` distribution (centre-heavy)
   - Below Y 195: the plain descriptor, so every biome keeps its vanilla surface (grass, sand, red sand, stone…)
   - Above Y 195: the same descriptor plus `content_overrides.block_overrides.surface_top` of `minecraft:snow_block` for all 41 land biomes (oceans and the three 3D cave biomes are left out; the `water` guard already keeps snow off anything submerged)
   - The seam is a `blend` of 16 blocks, so the snow line is a dithered band around Y 195 rather than a ruler-straight edge on every slope
   - `ore_strategy: identity` — every ore keeps its vanilla Y band, so the chasms below Y 80 carry the low bands and the slopes carry the high ones
   - Per-structure predicates: villages low in valleys (Y 80..140 + solid floor); snowy villages high in the glacier band (Y 200..280); strongholds are always allowed; every other structure only needs a solid block under its start position instead of a Y band
   - `applies_to` is the `#minecraft:is_overworld` tag, so ocean, badlands and cave biomes are covered too
   - No sky or fog colour overrides: each biome keeps its vanilla sky and fog. Both layers set the fog distance to 64..256, so far peaks fade into haze a little earlier than vanilla
   - `feature_predicates` cap the 24 overworld tree features at Y 184, so trees stop below the snow line (tree line Y 185). This needs Isekai API 3.0.1, which evaluates feature predicates at the feature's final position
4. **`data/mountain_world/neoforge/{biome_modifier,structure_modifier}/apply_mountain.json`** — point Isekai at the worldshape by reference.

No Mixins, no custom blocks, no custom mobs. Mountain shape comes from this world type's own density functions; Isekai handles the rule adaptation and the snow line.

## How to play

1. Install [Isekai API](https://github.com/KURONAMI333/isekai-api) and Mountain World together.
2. Create a new world and pick **Mountain World** in the world type list. Worlds made by an earlier version keep the chunks you already explored, but anything not yet generated comes out as vanilla terrain, so the boundary is a visible seam. An older save is best played on the version that created it.
3. Spawn somewhere on a mountainside around Y=120-180.
4. Climb past Y 195 for permanent snow, and higher still for the glacier biomes. Descend into the chasms for the low ore bands.

## Dependencies

- NeoForge 1.21.1
- [Isekai API 3.0.1+ (below 4.0.0)](https://github.com/KURONAMI333/isekai-api) (required)

## Building from source

```bash
./gradlew build
```

Produces `build/libs/mountain_world-<version>.jar`.

## Compatibility

Mountain World replaces no vanilla file, so it does not fight overrides from terrain mods (Terralith, BYG, the other Isekai world mods). It only affects worlds created with its own world type.

## License

[All Rights Reserved](LICENSE) — modpack inclusion welcome, no credit required. Source is published so you can read exactly what it does.

## Credits

- Author: KURONAMI
- Built on [Isekai API](https://github.com/KURONAMI333/isekai-api)
- Terrain shape comes from Minecraft's vanilla `amplified` worldgen preset.

## Downloads and support

Downloads: [CurseForge](https://www.curseforge.com/minecraft/mc-mods/mountain-world).

For bugs and questions, comment on the [CurseForge page](https://www.curseforge.com/minecraft/mc-mods/mountain-world) or DM [@kuronami333 on X](https://x.com/kuronami333).

[Source](https://github.com/KURONAMI333/mountain-world) · [License](LICENSE)
