# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Drakan
"""Writing the result into the existing Mesh datablock, statistics, Solidify."""

import zlib

import bpy
import numpy as np

from . import builder
from .prefs import limits

SOLIDIFY_NAME = "OrbisLab Solidify"


def write_mesh(mesh, res, smooth):
    """Replace the geometry of *mesh* in place: name, materials and users are kept."""
    mesh.clear_geometry()
    nv = len(res.verts)
    if nv:
        mesh.vertices.add(nv)
        mesh.vertices.foreach_set("co", res.verts.astype(np.float32).ravel())
        mesh.loops.add(len(res.loops))
        mesh.loops.foreach_set("vertex_index", res.loops.astype(np.int32))
        mesh.polygons.add(len(res.sizes))
        mesh.polygons.foreach_set("loop_start", res.starts.astype(np.int32))
    mesh.update(calc_edges=True)
    set_smooth(mesh, smooth)


def set_smooth(mesh, smooth):
    """Smooth or flat shading, valid from Blender 4.2 to 5.x (no auto smooth)."""
    if not len(mesh.polygons):
        return
    if hasattr(mesh, "shade_smooth"):
        if smooth:
            mesh.shade_smooth()
        else:
            mesh.shade_flat()
    else:
        mesh.polygons.foreach_set("use_smooth", [bool(smooth)] * len(mesh.polygons))
    mesh.update()


def mesh_users(mesh):
    return [ob for ob in bpy.data.objects if ob.type == 'MESH' and ob.data == mesh]


def sync_solidify(mesh):
    """Create, update or remove only our own Solidify modifier on every user."""
    props = mesh.orbis_lab
    want = props.body == 'SHEET' and props.sheet_thickness > 0.0
    for ob in mesh_users(mesh):
        mod = ob.modifiers.get(SOLIDIFY_NAME)
        if mod is not None and mod.type != 'SOLIDIFY':
            mod = None
        if want:
            if mod is None:
                mod = ob.modifiers.new(SOLIDIFY_NAME, 'SOLIDIFY')
            mod.thickness = props.sheet_thickness * props.size
            mod.offset = -1.0
            mod.use_even_offset = False
        elif mod is not None:
            ob.modifiers.remove(mod)


def store_stats(props, p, res):
    st = builder.mesh_stats(res)
    props.stat_verts = st['verts']
    props.stat_faces = st['faces']
    props.stat_boundary = st['boundary']
    props.stat_nonmanifold = st['nonmanifold']
    comps = builder.expected_components(p)
    if st['boundary'] == 0 and st['faces']:
        props.stat_genus = int(round((2 * comps - st['chi']) / 2.0))
    else:
        props.stat_genus = -1
    eg = builder.expected_genus(p)
    props.stat_genus_expected = -1 if eg is None else int(eg)
    props.stat_windows = (builder.bases.site_count(p.base, p.sites()) * len(builder.layer_scales(p))
                          if p.has_windows else 0)
    props.stat_layers = len(builder.layer_scales(p))
    props.stat_overlap = ", ".join("%d-%d" % (a + 1, b + 1) for a, b in builder.layer_overlaps(p))
    props.stat_clamped = p.window_clamped
    props.stat_touch = (not p.shell) and p.has_windows and p.window_size >= 0.999
    props.built_verts = len(res.verts)
    props.built_faces = len(res.sizes)


def shape_checksum(mesh):
    """Checksum of the vertex positions: tells if vertices were moved by hand."""
    co = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
    mesh.vertices.foreach_get("co", co)
    return "%08x" % zlib.crc32(co.tobytes())


def apply_result(mesh, p, res):
    props = mesh.orbis_lab
    write_mesh(mesh, res, props.smooth)
    store_stats(props, p, res)
    props.built_checksum = shape_checksum(mesh)
    props.stat_pending = False
    props.stat_over_hard = False
    sync_solidify(mesh)


def check_limits(mesh):
    """Return (params, estimate, state) with state 'OK', 'LIVE' (too big for live) or 'HARD'."""
    props = mesh.orbis_lab
    p = builder.Params.from_props(props)
    est = builder.estimate_vertices(p)
    props.stat_estimate = est
    live, hard = limits()
    if est > hard:
        return p, est, 'HARD'
    if est > live:
        return p, est, 'LIVE'
    return p, est, 'OK'


def rebuild(mesh, allow_big=False):
    """Synchronous rebuild. Returns 'DONE', 'PENDING' or 'HARD'."""
    props = mesh.orbis_lab
    p, est, state = check_limits(mesh)
    if state == 'HARD':
        props.stat_over_hard = True
        props.stat_pending = True
        return 'HARD'
    props.stat_over_hard = False
    if state == 'LIVE' and not allow_big:
        props.stat_pending = True
        return 'PENDING'
    apply_result(mesh, p, builder.build(p))
    return 'DONE'
