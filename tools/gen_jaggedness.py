#!/usr/bin/env python3
"""Generate Mountain World's own jaggedness density function (Wave1c, A3).

`jaggedness` scales the long-wavelength `minecraft:jagged` noise that is
subtracted from `depth` inside vanilla's sloped_cheese shape

    add(mul(4, quarter_negative(mul(
            add(depth, mul(jaggedness, half_negative(jagged_noise))), factor))),
        base_3d_noise)

so a column's surface moves vertically by roughly

    dy ~= jaggedness * half_negative(jagged_noise) * 128

(128 = 1 / 0.0078125, the slope of `depth` in y).  The noise has xz_scale
1500, so the shift is a smooth, range-sized offset.  What makes a crest read
as a blade rather than a dome is *where the coefficient jumps*:

  * 0.0 up to ridges_folded ~0.2   valleys and terraces stay flat, which is
    the axis the offset/factor waves already settled (A3 must not re-open it).
  * a step at ridges_folded 0.35-0.45   the crest band gets jaggedness while
    the shoulder right next to it does not: that contour is the knife edge.
  * a sign step on `ridges` at +-0.01   one side of every ridge gets the full
    coefficient and the other side half of it (vanilla's asymmetry).  With no
    asymmetry (A == B) the same amplitude reads as a rounded dome.

Vanilla amplified keeps (A, B) = (1.26, 0.60) on the alpine band, ramping up
from 0.0 at ridges_folded 0.45.  The variants here move only this axis; offset
and factor are untouched.

Spline point values in 1.21.1 are Either<number, Spline>, so nested splines are
inline objects without a "type" field; only the outermost density function
carries {"type":"minecraft:spline"}.

Usage:
  gen_jaggedness.py <variant: dome|mid|blade> <outdir>
"""
import json
import os
import sys

sys.dont_write_bytecode = True  # keep tools/ free of __pycache__
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_offset import spline_node  # noqa: E402  (shared spline emitter)

# Same erosion -> profile bands as the adopted offset (Wave1a b) and the
# adopted factor (Wave1b m2), so a band edge in one spline is an edge in the
# other two.
BAND_ORDER = [
    ("alpine", -1.00), ("alpine", -0.75), ("highland", -0.50),
    ("highland", -0.30), ("foothill", -0.15), ("foothill", 0.10),
    ("plateau", 0.35), ("plateau", 0.55), ("plateau_low", 0.75),
    ("plateau_low", 1.00),
]

LAND_FROM = -0.19  # continentalness where the offset starts using the profiles

# profile -> crest coefficient on the (ridges < 0, ridges > 0) sides.
# This is the adopted (mid) table; the variants scale it below.
CREST = {
    "alpine": (1.05, 0.50),
    "highland": (0.62, 0.30),
    "foothill": (0.40, 0.19),
    "plateau": (0.0, 0.0),
    "plateau_low": (0.0, 0.0),
}

# variant -> amplitude scale, crest step location (None = smooth dome ramp),
# and the ridges>0 / ridges<0 ratio
VARIANTS = {
    # ドーム寄り: half the amplitude, symmetric (A == B) and a gradual ramp
    # from folded 0.2 to 1.0, so crests round over instead of breaking.
    "dome": {"scale": 0.52, "step": None, "ratio": 1.0},
    # 中庸: vanilla amplified's shape (flat to 0.45, then a ramp into an
    # asymmetric sign step) with the alpine crest pulled from 1.26 to 1.05 so
    # the peaks stay under the build ceiling the factor wave left room for.
    "mid": {"scale": 1.00, "step": 0.45, "ratio": 0.476},
    # 刃寄り: 1.75x the adopted amplitude, the crest band starting at 0.35 so
    # the jump sits closer to the shoulder, and a sharper A/B split.
    "blade": {"scale": 1.75, "step": 0.35, "ratio": 0.40},
}


def ridge_step(a, b):
    """Inline spline over `ridges`: one side of the ridge gets a, the other b."""
    pts = [(-0.01, round(a, 6)), (0.01, round(b, 6))]
    return spline_node("minecraft:overworld/ridges", pts,
                       flat_locations={-0.01, 0.01})


def profile_node(crest, variant):
    conf = VARIANTS[variant]
    a = crest[0] * conf["scale"]
    step = conf["step"]

    if step is None:  # dome: symmetric, smooth ramp, no sign step
        pts = [
            (-1.0, 0.0),
            (0.20, 0.0),
            (0.45, round(a * 0.25, 6)),
            (0.75, round(a * 0.62, 6)),
            (1.0, round(a, 6)),
        ]
        return spline_node("minecraft:overworld/ridges_folded", pts,
                           flat_locations={0.20})

    b = a * conf["ratio"]
    pts = [
        (-1.0, 0.0),
        (0.20, 0.0),
        (step, 0.0),
        (1.0, ridge_step(a, b)),
    ]
    return spline_node("minecraft:overworld/ridges_folded", pts,
                       flat_locations={0.20, step})


def build(variant):
    erosion_points = [(loc, profile_node(CREST[kind], variant))
                      for kind, loc in BAND_ORDER]
    land = spline_node("minecraft:overworld/erosion", erosion_points)

    continents_points = [
        (-1.10, 0.0),
        (-0.40, 0.0),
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
    path = os.path.join(outdir, "jaggedness.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(build(variant), fh, indent=2)
        fh.write("\n")
    print(path)


if __name__ == "__main__":
    main()
