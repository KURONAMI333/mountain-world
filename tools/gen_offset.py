#!/usr/bin/env python3
"""Generate Mountain World's own offset density function (Wave1a, A1).

The offset spline maps continentalness -> erosion -> ridges_folded to one
"base height" value.  In vanilla's depth chain the surface sits at

    y ~= 128 * offset + 63.5

(-0.50375 is vanilla's own sea-level normalisation), so the numbers below are
chosen from absolute target heights: peak ~232, valley floor ~40 (below sea
level 63, so aquifers fill them), terraces in between.

Everything is emitted into a single offset.json.  Spline point values in
1.21.1 are Either<number, Spline>, so they cannot be density-function ids;
nested splines must be inline objects without a "type" field.  Only the
outermost density function carries {"type":"minecraft:spline"}.

Variants move exactly the axis this wave is allowed to move: peak height,
valley depth, and how much of the world gets a terrace (flat ground).

Usage:
  gen_offset.py <variant: a|b|c> <outdir>
"""
import json
import os
import sys

SEA_SHIFT = -0.5037500262260437

# variant -> affine scale, affine bias
VARIANTS = {
    "a": {"scale": 0.85, "bias": 0.06},
    "b": {"scale": 1.00, "bias": 0.00},
    "c": {"scale": 1.15, "bias": -0.05},
}

# profile -> (valley, shoulder, terrace/mid, peak) in spline units
PROFILES = {
    "alpine":      (-0.18, 0.20, 0.78, 1.32),
    "highland":    (-0.12, 0.22, 0.70, 1.18),
    "foothill":    (-0.04, 0.24, 0.58, 1.00),
    "plateau":     (0.08, 0.34, 0.56, 0.88),
    "plateau_low": (0.00, 0.26, 0.44, 0.72),
}

TERRACE_HALF_WIDTH = 0.25

# erosion -> profile.  Moving the boundary where "plateau" starts changes how
# much of the world gets terraces, which is the flatness knob.
BANDS = {
    "a": [(-1.00, "alpine"), (-0.75, "alpine"), (-0.50, "highland"),
          (-0.30, "highland"), (-0.15, "foothill"), (0.10, "foothill"),
          (0.20, "plateau"), (0.45, "plateau"), (0.70, "plateau_low"),
          (1.00, "plateau_low")],
    "b": [(-1.00, "alpine"), (-0.75, "alpine"), (-0.50, "highland"),
          (-0.30, "highland"), (-0.15, "foothill"), (0.10, "foothill"),
          (0.35, "plateau"), (0.55, "plateau"), (0.75, "plateau_low"),
          (1.00, "plateau_low")],
    "c": [(-1.00, "alpine"), (-0.75, "alpine"), (-0.50, "highland"),
          (-0.30, "highland"), (-0.15, "foothill"), (0.10, "foothill"),
          (0.35, "foothill"), (0.55, "plateau"), (0.80, "plateau_low"),
          (1.00, "plateau_low")],
}

# continentalness -> ocean floor height (fixed across variants)
OCEAN = [
    (-1.10, -0.36),
    (-0.85, -0.34),
    (-0.60, -0.32),
    (-0.40, -0.28),
    (-0.24, -0.24),
]
LAND_FROM = -0.19  # continentalness where the coast rises out of the sea


def numeric_slope(points, i):
    """Central difference against the nearest numeric neighbours, so the curve
    stays close to linear.  Vanilla's zero derivatives flatten the curve near
    every control point, which is the flat terrain this world must not have."""
    prev = next((points[j] for j in range(i - 1, -1, -1)
                 if isinstance(points[j][1], (int, float))), None)
    nxt = next((points[j] for j in range(i + 1, len(points))
                if isinstance(points[j][1], (int, float))), None)
    if prev is None or nxt is None:
        return 0.0
    return (nxt[1] - prev[1]) / (nxt[0] - prev[0])


def spline_node(coordinate, points, flat_locations=()):
    """points: [(location, value)] where value is a number or a DF id/nested spline."""
    out = []
    for i, (loc, val) in enumerate(points):
        if isinstance(val, (dict, str)) or loc in flat_locations:
            deriv = 0.0
        else:
            deriv = round(numeric_slope(points, i), 8)
        out.append({"location": round(loc, 5), "derivative": deriv, "value": val})
    return {"coordinate": coordinate, "points": out}


def profile_node(kind):
    """Inline (type-less) spline: ridges_folded -> height for one erosion band."""
    valley, shoulder, mid, peak = PROFILES[kind]
    tw = TERRACE_HALF_WIDTH
    slope = mid + (peak - mid) * 0.65
    pts = [
        (-1.0, valley),
        (-0.55, shoulder),
        (-tw, mid),
        (tw, mid),
        (0.55, round(slope, 6)),
        (1.0, peak),
    ]
    return spline_node("minecraft:overworld/ridges_folded", pts,
                       flat_locations={-tw, tw})


def build(variant):
    v = VARIANTS[variant]
    scale, bias = v["scale"], v["bias"]

    def undo(x):
        """Emit a value that lands on `x` after the wrapper applies scale/bias."""
        return round((x - bias) / scale, 6)

    land_points = [(loc, profile_node(kind)) for loc, kind in BANDS[variant]]
    land = spline_node("minecraft:overworld/erosion", land_points)

    continents_points = [(loc, undo(val)) for loc, val in OCEAN]
    continents_points.append((LAND_FROM, land))
    continents_points.append((0.03, land))
    continents_points.append((0.30, land))
    continents_points.append((1.00, land))
    continents = spline_node("minecraft:overworld/continents", continents_points)

    files = {}
    files["offset.json"] = {
        "type": "minecraft:flat_cache",
        "argument": {
            "type": "minecraft:cache_2d",
            "argument": {
                "type": "minecraft:add",
                "argument1": SEA_SHIFT,
                "argument2": {
                    "type": "minecraft:add",
                    "argument1": bias,
                    "argument2": {
                        "type": "minecraft:mul",
                        "argument1": scale,
                        "argument2": {"type": "minecraft:spline", "spline": continents},
                    },
                },
            },
        },
    }
    return files


def main():
    variant, outdir = sys.argv[1], sys.argv[2]
    files = build(variant)
    os.makedirs(outdir, exist_ok=True)
    for name, data in sorted(files.items()):
        path = os.path.join(outdir, name)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)
            fh.write("\n")
        print(path)


if __name__ == "__main__":
    main()
