# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Drakan
"""The 16 forms of the catalog: full settings, angles in degrees."""

import math

DEFAULTS = dict(
    base='ICOSA', windows_on='FACES', window_size=0.6, roundness=1.0, star=0.0, twist=0.0,
    inflate=1.0, facet_depth=0.0, body='SHELL', inner_radius=0.9, wall_bulge=0.0,
    sheet_thickness=0.0, layers=1, layer_gap=0.1, layer_turn=36.0, alternate_twist=False,
    stretch=1.0, outline_segments=24, rings=4, smooth=True,
)

# (identifier, name, group, description, overrides)
PRESETS = (
    ('ICOSA_LACE', "Icosa Lace", 'SHEETS', "Triangular lace: face windows touching at the edge midpoints",
     dict(body='SHEET', windows_on='FACES', window_size=1.0, roundness=0.4, inflate=0.0, smooth=False)),
    ('ROUND_WINDOWS', "Round Windows", 'SHEETS', "Flat plates with a round window in every face",
     dict(body='SHEET', windows_on='FACES', window_size=0.6, roundness=1.0, inflate=0.0,
          sheet_thickness=0.02, smooth=False)),
    ('PINWHEEL', "Pinwheel", 'SHEETS', "Windows twisted into pinwheels",
     dict(body='SHEET', windows_on='FACES', window_size=0.65, roundness=0.3, inflate=0.0,
          sheet_thickness=0.02, twist=35.0, smooth=False)),
    ('SUNKEN_STAR', "Sunken Star", 'SHEETS', "Closed icosahedron with sunken pyramidal faces",
     dict(body='SHEET', windows_on='NONE', facet_depth=-0.3, inflate=0.0, rings=1, smooth=False)),

    ('FACET_PORTALS', "Facet Portals", 'FLAT_SHELLS', "Flat double shell with a tunnel through every face",
     dict(body='SHELL', windows_on='FACES', window_size=0.55, roundness=0.7, inflate=0.0,
          inner_radius=0.85, smooth=False)),
    ('HOLLOW_BUCKY', "Hollow Bucky", 'FLAT_SHELLS', "Hollow truncated icosahedron with pentagonal tunnels",
     dict(body='SHELL', windows_on='VERTICES', window_size=0.45, roundness=0.0, inflate=0.0,
          rings=2, smooth=False)),
    ('TULIP_PORTS', "Tulip Ports", 'FLAT_SHELLS', "Rounded vertex tunnels with bowed walls",
     dict(body='SHELL', windows_on='VERTICES', window_size=0.45, roundness=0.8, inflate=0.0,
          wall_bulge=0.5, smooth=False)),
    ('STAR_PORTS', "Star Ports", 'FLAT_SHELLS', "Large star-shaped vertex tunnels",
     dict(body='SHELL', windows_on='VERTICES', window_size=0.65, star=0.5, roundness=0.3, inflate=0.0,
          smooth=False)),

    ('LANTERN', "Lantern", 'SPHERICAL_SHELLS', "Spherical shell with a round window in every face",
     dict(body='SHELL', windows_on='FACES', window_size=0.6, roundness=1.0, inflate=1.0)),
    ('MOON_PORES', "Moon Pores", 'SPHERICAL_SHELLS', "Spherical shell with round vertex pores",
     dict(body='SHELL', windows_on='VERTICES', window_size=0.5, roundness=1.0, inflate=1.0,
          inner_radius=0.9)),
    ('RIB_GLOBE', "Rib Globe", 'SPHERICAL_SHELLS', "Vertex windows so large that only ribs remain",
     dict(body='SHELL', windows_on='VERTICES', window_size=0.97, roundness=1.0, inflate=1.0,
          outline_segments=40)),
    ('SPIRAL_LANTERN', "Spiral Lantern", 'SPHERICAL_SHELLS', "Lantern with twisted windows",
     dict(body='SHELL', windows_on='FACES', window_size=0.6, roundness=1.0, inflate=1.0, twist=35.0,
          rings=6)),

    ('IVORY_PUZZLE_BALL', "Ivory Puzzle Ball", 'SCULPTURAL', "Three nested shells, turned and counter-twisted",
     dict(body='SHELL', windows_on='FACES', window_size=0.55, roundness=1.0, inflate=1.0,
          inner_radius=0.9, layers=3, layer_gap=0.06, layer_turn=36.0, twist=15.0, alternate_twist=True,
          rings=5)),
    ('DODECA_CAGE', "Dodeca Cage", 'SCULPTURAL', "Light dodecahedral cage with pillowed bars",
     dict(base='DODECA', body='SHELL', windows_on='FACES', window_size=0.85, roundness=0.3, inflate=0.6,
          rings=5)),
    ('PILLOW_OCTA', "Pillow Octa", 'SCULPTURAL', "Pillowed octahedron with eight portholes",
     dict(base='OCTA', body='SHELL', windows_on='FACES', window_size=0.5, roundness=1.0, inflate=0.5,
          rings=6, outline_segments=36)),
    ('SPIRAL_EGG', "Spiral Egg", 'SCULPTURAL', "Twisted lantern stretched into an egg",
     dict(body='SHELL', windows_on='FACES', window_size=0.6, roundness=1.0, inflate=1.0, twist=35.0,
          stretch=1.35, rings=6)),
)

GROUPS = (
    ('SHEETS', "Sheets"),
    ('FLAT_SHELLS', "Flat Shells"),
    ('SPHERICAL_SHELLS', "Spherical Shells"),
    ('SCULPTURAL', "Sculptural"),
)

ANGLE_KEYS = ('twist', 'layer_turn')


def settings(identifier):
    """Complete settings of a preset, angles in radians."""
    for ident, _name, _group, _desc, over in PRESETS:
        if ident == identifier:
            s = dict(DEFAULTS)
            s.update(over)
            for k in ANGLE_KEYS:
                s[k] = math.radians(s[k])
            return s
    raise KeyError(identifier)


def enum_items():
    return [(ident, name, desc, i) for i, (ident, name, _g, desc, _o) in enumerate(PRESETS)]


def name_of(identifier):
    for ident, name, *_ in PRESETS:
        if ident == identifier:
            return name
    return identifier
