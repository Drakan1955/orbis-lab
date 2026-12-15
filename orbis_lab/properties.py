# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Drakan
"""Settings stored on the Mesh datablock (Mesh.orbis_lab)."""

import math

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, IntProperty, StringProperty
from bpy.types import PropertyGroup

from . import catalog
from .orbis_lab_i18n import CTX

_SUSPEND = [0]


class suspended:
    """Context manager: change many settings with a single rebuild afterwards."""

    def __enter__(self):
        _SUSPEND[0] += 1

    def __exit__(self, *exc):
        _SUSPEND[0] -= 1
        return False


def _changed(self, context):
    if _SUSPEND[0]:
        return
    mesh = self.id_data
    if not isinstance(mesh, bpy.types.Mesh) or not self.is_orbis or mesh.is_editmode:
        return
    if not self.live:
        self.stat_pending = True
        return
    from . import meshio
    meshio.rebuild(mesh)


def _thickness_changed(self, context):
    if _SUSPEND[0]:
        return
    mesh = self.id_data
    if isinstance(mesh, bpy.types.Mesh) and self.is_orbis and not mesh.is_editmode:
        from . import meshio
        meshio.sync_solidify(mesh)


def _smooth_changed(self, context):
    if _SUSPEND[0]:
        return
    mesh = self.id_data
    if isinstance(mesh, bpy.types.Mesh) and self.is_orbis and not mesh.is_editmode:
        from . import meshio
        meshio.set_smooth(mesh, self.smooth)


def _live_changed(self, context):
    if self.live and self.stat_pending:
        _changed(self, context)


BASE_ITEMS = (
    ('TETRA', "Tetrahedron", "4 faces, 4 vertices"),
    ('OCTA', "Octahedron", "8 faces, 6 vertices"),
    ('CUBE', "Cube", "6 faces, 8 vertices"),
    ('ICOSA', "Icosahedron", "20 faces, 12 vertices"),
    ('DODECA', "Dodecahedron", "12 faces, 20 vertices"),
)
WINDOW_ITEMS = (
    ('NONE', "None", "No windows: the surface stays closed"),
    ('FACES', "Faces", "A window in the middle of every face"),
    ('VERTICES', "Vertices", "A window around every vertex"),
)
BODY_ITEMS = (
    ('SHEET', "Sheet", "A single surface without thickness"),
    ('SHELL', "Shell", "A closed double shell with a tunnel for every window"),
)


class OrbisLabProps(PropertyGroup):
    is_orbis: BoolProperty(default=False, options={'HIDDEN'})
    live: BoolProperty(
        name="Live", translation_context=CTX, options=set(), default=True, update=_live_changed,
        description="Rebuild the shape in real time while the settings change")

    base: EnumProperty(name="Base", translation_context=CTX, options=set(), items=BASE_ITEMS, default='ICOSA',
                       description="The solid the pattern starts from", update=_changed)
    size: FloatProperty(name="Size", translation_context=CTX, options=set(), default=1.0, min=0.001, soft_max=10.0,
                        unit='LENGTH', description="Radius of the sphere that contains the shape",
                        update=_changed)

    windows_on: EnumProperty(name="Windows On", translation_context=CTX, options=set(), items=WINDOW_ITEMS,
                             default='FACES', description="Where the windows open", update=_changed)
    window_size: FloatProperty(
        name="Window Size", translation_context=CTX, options=set(), default=0.6, min=0.0, max=1.0,
        description="How large the windows are: at 1 neighbouring windows touch (Shell stops at 0.98)",
        update=_changed)
    roundness: FloatProperty(
        name="Roundness", translation_context=CTX, options=set(), default=1.0, min=0.0, max=1.0,
        description="Shape of the windows: 0 polygon, 1 circle", update=_changed)
    star: FloatProperty(
        name="Star", translation_context=CTX, options=set(), default=0.0, min=-1.0, max=1.0,
        description="Bends the sides of the windows: positive inwards (star), negative outwards",
        update=_changed)
    twist: FloatProperty(
        name="Twist", translation_context=CTX, options=set(), default=0.0, min=math.radians(-60.0), max=math.radians(60.0),
        subtype='ANGLE', description="Turns every window into a pinwheel; the sign sets the direction",
        update=_changed)

    inflate: FloatProperty(
        name="Inflate", translation_context=CTX, options=set(), default=1.0, min=0.0, max=1.0,
        description="0 keeps the flat faces of the solid, 1 turns them into a perfect sphere",
        update=_changed)
    facet_depth: FloatProperty(
        name="Facet Depth", translation_context=CTX, options=set(), default=0.0, min=-1.0, max=1.0,
        description="Without windows only: the centre of every face sinks (negative) or rises (positive)",
        update=_changed)

    body: EnumProperty(name="Body", translation_context=CTX, options=set(), items=BODY_ITEMS, default='SHELL',
                       description="Single sheet or closed double shell", update=_changed)
    inner_radius: FloatProperty(
        name="Inner Radius", translation_context=CTX, options=set(), default=0.9, min=0.3, max=0.98,
        description="Shell only: size of the inner shell compared with the outer one", update=_changed)
    wall_bulge: FloatProperty(
        name="Wall Bulge", translation_context=CTX, options=set(), default=0.0, min=-1.0, max=1.0,
        description="Shell only: tunnel walls straight at 0, bowed into the material or into the hole",
        update=_changed)
    sheet_thickness: FloatProperty(
        name="Sheet Thickness", translation_context=CTX, options=set(), default=0.0, min=0.0, max=0.1,
        description="Sheet only: thickness added towards the inside by the OrbisLab Solidify modifier (0 removes it)",
        update=_thickness_changed)

    layers: IntProperty(name="Layers", translation_context=CTX, options=set(), default=1, min=1, max=3,
                        description="How many shapes nested one inside the other", update=_changed)
    layer_gap: FloatProperty(
        name="Layer Gap", translation_context=CTX, options=set(), default=0.1, min=0.05, max=0.4,
        description="Space between a layer and the next one inside it", update=_changed)
    layer_turn: FloatProperty(
        name="Layer Turn", translation_context=CTX, options=set(), default=math.radians(36.0), min=0.0, max=math.pi,
        subtype='ANGLE', description="Rotation of every inner layer around Z compared with the one outside it",
        update=_changed)
    alternate_twist: BoolProperty(
        name="Alternate Twist", translation_context=CTX, options=set(), default=False,
        description="Inner layers twist the other way: counter-rotating effect (needs Twist other than 0)", update=_changed)

    stretch: FloatProperty(
        name="Stretch", translation_context=CTX, options=set(), default=1.0, min=0.5, max=2.0,
        description="Stretches (egg) or squashes (onion) the shape along Z", update=_changed)

    outline_segments: IntProperty(
        name="Outline Segments", translation_context=CTX, options=set(), default=24, min=3, max=64,
        description="Points around every window: few give sharp corners, many give smooth outlines",
        update=_changed)
    rings: IntProperty(
        name="Rings", translation_context=CTX, options=set(), default=4, min=1, max=16,
        description="Rows of quads between window and cell border, and along the tunnel walls",
        update=_changed)
    smooth: BoolProperty(name="Smooth Shading", translation_context=CTX, options=set(), default=True,
                         description="Smooth or faceted shading", update=_smooth_changed)

    # results of the last build (read only in the panel)
    stat_verts: IntProperty(options={'HIDDEN'})
    stat_faces: IntProperty(options={'HIDDEN'})
    stat_boundary: IntProperty(options={'HIDDEN'})
    stat_nonmanifold: IntProperty(options={'HIDDEN'})
    stat_genus: IntProperty(default=-1, options={'HIDDEN'})
    stat_genus_expected: IntProperty(default=-1, options={'HIDDEN'})
    stat_windows: IntProperty(options={'HIDDEN'})
    stat_layers: IntProperty(default=1, options={'HIDDEN'})
    stat_overlap: StringProperty(options={'HIDDEN'})
    stat_clamped: BoolProperty(options={'HIDDEN'})
    stat_touch: BoolProperty(options={'HIDDEN'})
    stat_pending: BoolProperty(options={'HIDDEN'})
    stat_over_hard: BoolProperty(options={'HIDDEN'})
    stat_estimate: IntProperty(options={'HIDDEN'})
    built_verts: IntProperty(options={'HIDDEN'})
    built_faces: IntProperty(options={'HIDDEN'})
    built_checksum: StringProperty(options={'HIDDEN'})


def apply_settings(props, settings):
    """Write a dictionary of settings without intermediate rebuilds."""
    with suspended():
        for key, value in settings.items():
            setattr(props, key, value)


def apply_preset(props, identifier):
    apply_settings(props, catalog.settings(identifier))


classes = (OrbisLabProps,)


def register_props():
    bpy.types.Mesh.orbis_lab = bpy.props.PointerProperty(type=OrbisLabProps)


def unregister_props():
    del bpy.types.Mesh.orbis_lab
