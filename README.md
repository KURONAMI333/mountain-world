# Mountain World

> A selectable world type: the overworld becomes all mountain, all the time. Y 80..300 is playable, valleys cut down past Y 0 into chasms, peaks reach glacier biomes at Y 280+. Vertical traversal is the game.

[![License: All Rights Reserved](https://img.shields.io/badge/License-All%20Rights%20Reserved-lightgrey.svg)](LICENSE)
[![NeoForge 1.21.1](https://img.shields.io/badge/NeoForge-1.21.1-orange.svg)](https://neoforged.net)
[![Depends on Isekai API](https://img.shields.io/badge/Depends-Isekai%20API%203.0.0-9333ea)](https://github.com/KURONAMI333/isekai-api)

---

## Concept

There is no plain, no flat coast, no horizontal expanse — only slope, valley, and peak. Vanilla ores, structures, and mobs are remapped via [Isekai API](https://github.com/KURONAMI333/isekai-api): villages sit in valleys, glaciers cap the highest peaks.

Pairs naturally with bridge / rope / climbing / glider mods (YUNG's Bridges, Sophisticated Ropes, Iron Jetpacks, Create: Aeronautics).

## How it works

Mountain World ships **only datapack JSON**. The create-world entry is a world preset, and no vanilla file is replaced:

1. **`data/mountain_world/worldgen/world_preset/mountain_world.json`** — the world type shown in the create-world screen, plus `data/mountain_world/dimension_type/mountain.json` (vanilla overworld rules, vanilla sky and clouds). The preset is added to the vanilla `world_preset/normal` tag, so it appears in the world type list alongside Default.
2. **`data/mountain_world/worldgen/noise_settings/mountain.json`** — this world type's own noise settings: vanilla's `amplified` preset (triples vertical scale via tuned `offset` / `factor` density functions). Terrain easily reaches Y=280+ and bottoms out below Y=0. Same terrain as 1.x.
3. **`data/mountain_world/isekai/worldshape/mountain.json`** — the worldshape. It applies only to dimensions using this world type's dimension type (`required_dimension_types`), so vanilla and other world types are left alone:
   - `playable_range` Y=80..300 with `trapezoid` distribution (centre-heavy)
   - `ore_strategy: identity` — every ore keeps its vanilla Y band, so the chasms below Y 80 carry the low bands and the slopes carry the high ones
   - Per-structure predicates: villages low in valleys (Y 80..140 + solid floor); snowy villages high in the glacier band (Y 200..280); strongholds are always allowed; every other structure only needs a solid block under its start position instead of a Y band
   - `applies_to` is the `#minecraft:is_overworld` tag, so ocean, badlands and cave biomes are covered too
   - No sky or fog colour overrides: each biome keeps its vanilla sky and fog
4. **`data/mountain_world/neoforge/{biome_modifier,structure_modifier}/apply_mountain.json`** — point Isekai at the worldshape by reference.

No Mixins, no custom blocks, no custom mobs. Mountain shape comes from vanilla's `amplified` noise; Isekai handles the rule adaptation.

## How to play

1. Install [Isekai API](https://github.com/KURONAMI333/isekai-api) and Mountain World together.
2. Create a new world and pick **Mountain World** in the world type list. Worlds made by an earlier version keep the chunks you already explored, but anything not yet generated comes out as vanilla terrain, so the boundary is a visible seam. An older save is best played on the version that created it.
3. Spawn somewhere on a mountainside around Y=120-180.
4. Climb peaks for glacier biomes. Descend into the chasms for the low ore bands.

## Dependencies

- NeoForge 1.21.1
- [Isekai API 3.0.0+ (below 4.0.0)](https://github.com/KURONAMI333/isekai-api) (required, loaded automatically)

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
