#!/usr/bin/env python3
"""Generate Mountain World's own factor density function (Wave1b, A2).

`factor` multiplies `depth` inside vanilla's sloped_cheese shape

    add(mul(4, quarter_negative(mul(depth, factor))), base_3d_noise)

so it decides how much the 3D base noise is allowed to pull the surface away
from the height the offset spline asks for.  With the surface written as
`y = offset_y - base_noise * 32 / factor`:

  * large factor  -> the surface follows the offset exactly: wide terraces,
                     clean crests, no noise-driven spikes.
  * small factor  -> the base noise dominates: rugged, chaotic relief, and the
                     crests of high terrain overshoot into the build ceiling.
  * factor above ~6 reintroduces stepping and turns coasts into cliffs
    (SlopedDensityDF javadoc), so every value here stays at or below 4.0.

Vanilla amplified leaves the inland factor around 0.6 (which is why its peaks
hit y=319; re-measuring that world with a correct column mapping gives 40.5%
steep columns, not the 51.7% the a1 run reported).  The variants here move
only that axis; offset and jaggedness stay exactly as Wave1a left them.

Spline layout mirrors offset.json so the bands line up: continentalness picks
the ocean plateau, then erosion picks a profile, then ridges_folded picks the
value inside that profile (valley / terrace / crest).

Usage:
  gen_factor.py <variant: p|m|s|m2|s2> <outdir>
"""
import json
import os
import sys

sys.dont_write_bytecode = True  # keep tools/ free of __pycache__
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_offset import spline_node  # noqa: E402  (shared spline emitter)

# The adopted offset (Wave1a variant b) uses these bands; keep them equal so
# factor does not introduce a step the offset does not have.
BAND_ORDER = [
    ("alpine", -1.00), ("alpine", -0.75), ("highland", -0.50),
    ("highland", -0.30), ("foothill", -0.15), ("foothill", 0.10),
    ("plateau", 0.35), ("plateau", 0.55), ("plateau_low", 0.75),
    ("plateau_low", 1.00),
]

LAND_FROM = -0.19  # continentalness where the offset starts using the profiles

# profile -> (valley, terrace, crest) factor values
VARIANTS = {
    # 台地寄り: surface hugs the terraces, crests stay smooth
    "p": {
        "ocean": 3.95,
        "profiles": {
            "alpine": (2.6, 3.0, 3.4),
            "highland": (2.8, 3.2, 3.6),
            "foothill": (3.0, 3.4, 3.8),
            "plateau": (3.2, 3.8, 4.0),
            "plateau_low": (3.2, 3.8, 4.0),
        },
    },
    # 中庸: noise still shapes the slopes, crests do not overshoot
    "m": {
        "ocean": 3.95,
        "profiles": {
            "alpine": (1.5, 1.8, 2.4),
            "highland": (1.6, 2.0, 2.6),
            "foothill": (1.8, 2.2, 2.8),
            "plateau": (2.0, 2.6, 3.0),
            "plateau_low": (2.0, 2.6, 3.0),
        },
    },
    # 鋭い山寄り: closest to vanilla amplified's inland value, hence the most
    # noise-driven relief (and the most build-ceiling risk)
    "s": {
        "ocean": 3.6,
        "profiles": {
            "alpine": (0.9, 1.1, 1.7),
            "highland": (1.0, 1.2, 1.8),
            "foothill": (1.1, 1.4, 2.0),
            "plateau": (1.2, 1.6, 2.0),
            "plateau_low": (1.2, 1.6, 2.0),
        },
    },
    # 中庸 第2案.  Wave1b measured m and found the terraces read *more* flat
    # than the previous world (0.3324 vs 0.309), because a factor of 2+ lets the
    # offset terraces show through cleanly.  The terrace value therefore drops
    # below the previous world's ~0.6 while the crest value rises: the flat
    # shelves get broken up, the crests (where the offset reaches its 232-block
    # peak) stay under the build ceiling.
    "m2": {
        "ocean": 3.95,
        "profiles": {
            "alpine": (0.80, 0.45, 1.80),
            "highland": (0.90, 0.50, 2.00),
            "foothill": (1.00, 0.55, 2.10),
            "plateau": (1.00, 0.50, 2.20),
            "plateau_low": (1.00, 0.50, 2.20),
        },
    },
    # 鋭い山寄り 第2案: same shape as m2 pushed down the factor axis
    "s2": {
        "ocean": 3.60,
        "profiles": {
            "alpine": (0.45, 0.30, 1.20),
            "highland": (0.50, 0.32, 1.30),
            "foothill": (0.55, 0.36, 1.40),
            "plateau": (0.55, 0.35, 1.50),
            "plateau_low": (0.55, 0.35, 1.50),
        },
    },
}

TERRACE_HALF_WIDTH = 0.25


def profile_node(values):
    """Inline (type-less) spline: ridges_folded -> factor for one erosion band."""
    valley, terrace, crest = values
    shoulder = round(valley + (terrace - valley) * 0.75, 6)
    upper = round(terrace + (crest - terrace) * 0.6, 6)
    pts = [
        (-1.0, valley),
        (-0.55, shoulder),
        (-TERRACE_HALF_WIDTH, terrace),
        (TERRACE_HALF_WIDTH, terrace),
        (0.55, upper),
        (1.0, crest),
    ]
    return spline_node("minecraft:overworld/ridges_folded", pts,
                       flat_locations={-TERRACE_HALF_WIDTH, TERRACE_HALF_WIDTH})


def build(variant):
    conf = VARIANTS[variant]
    erosion_points = [(loc, profile_node(conf["profiles"][kind]))
                      for kind, loc in BAND_ORDER]
    land = spline_node("minecraft:overworld/erosion", erosion_points)

    continents_points = [
        (-1.10, conf["ocean"]),
        (-0.40, conf["ocean"]),
        (LAND_FROM, land),
        (0.03, land),
        (0.30, land),
        (1.00, land),
    ]
    continents = spline_node("minecraft:overworld/continents", continents_points,
                             flat_locations={-0.40, LAND_FROM})

    return {
        "type": "minecraft:flat_cache",
        "argument": {
            "type": "minecraft:cache_2d",
            "argument": {"type": "minecraft:spline", "spline": continents},
        },
    }


def main():
    variant, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "factor.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(build(variant), fh, indent=2)
        fh.write("\n")
    print(path)


if __name__ == "__main__":
    main()
