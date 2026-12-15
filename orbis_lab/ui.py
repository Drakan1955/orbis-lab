# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Drakan
"""Sidebar tab "Orbis" and the Add > Mesh > Orbis Lab menu."""

import bpy
from bpy.types import Menu, Panel

from . import catalog
from .a_capo import scrivi
from .meshio import shape_checksum
from .orbis_lab_i18n import CTX, T
from .operators import orbis_mesh


class ORBISLAB_MT_add(Menu):
    bl_idname = "ORBISLAB_MT_add"
    bl_label = "Orbis Lab"
    bl_translation_context = CTX

    def draw(self, context):
        layout = self.layout
        for gi, (group, gname) in enumerate(catalog.GROUPS):
            if gi:
                layout.separator()
            layout.label(text=gname, text_ctxt=CTX)
            for ident, name, g, _desc, _o in catalog.PRESETS:
                if g == group:
                    op = layout.operator("orbis_lab.add", text=name, text_ctxt=CTX, icon='MESH_ICOSPHERE')
                    op.preset = ident


def menu_add(self, context):
    self.layout.menu(ORBISLAB_MT_add.bl_idname, icon='MESH_ICOSPHERE')


def _box(layout, title, icon):
    box = layout.box()
    box.label(text=title, text_ctxt=CTX, icon=icon)
    return box.column(align=True)


class ORBISLAB_PT_main(Panel):
    bl_label = "Orbis Lab"
    bl_idname = "ORBISLAB_PT_main"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Orbis"
    bl_translation_context = CTX

    def draw(self, context):
        layout = self.layout
        mesh = orbis_mesh(context)
        if mesh is None:
            scrivi(layout, T("Select an Orbis Lab object"), 'INFO')
            layout.menu(ORBISLAB_MT_add.bl_idname, text="Add Orbis Lab", text_ctxt=CTX, icon='ADD')
            return
        props = mesh.orbis_lab
        if mesh.is_editmode:
            scrivi(layout, T("Exit Edit Mode to regenerate"), 'ERROR')
        col = layout.column()
        col.enabled = not mesh.is_editmode

        row = col.row(align=True)
        row.operator_menu_enum("orbis_lab.apply_preset", "preset", text="Catalog", text_ctxt=CTX,
                               icon='PRESET')
        row = col.row(align=True)
        row.prop(props, "live", toggle=True, icon='PLAY')
        label = "Build" if (props.stat_pending or props.stat_over_hard) else "Rebuild"
        row.operator("orbis_lab.build", text=label, text_ctxt=CTX, icon='FILE_REFRESH')
        if props.stat_pending and not props.stat_over_hard:
            scrivi(col, T("Real time paused: press Build"), 'TIME')

        c = _box(col, "Shape", 'MESH_ICOSPHERE')
        c.prop(props, "base", text_ctxt=CTX)
        c.prop(props, "size")

        c = _box(col, "Windows", 'MOD_WIREFRAME')
        c.label(text="Windows On", text_ctxt=CTX)
        c.prop(props, "windows_on", text="")
        if props.windows_on != 'NONE':
            c.prop(props, "window_size")
            c.prop(props, "roundness")
            c.prop(props, "star")
        c.prop(props, "twist")

        c = _box(col, "Surface", 'SPHERE')
        c.prop(props, "inflate")
        if props.windows_on == 'NONE':
            c.prop(props, "facet_depth")

        c = _box(col, "Body", 'MOD_SOLIDIFY')
        c.prop(props, "body", text_ctxt=CTX)
        if props.body == 'SHELL':
            c.prop(props, "inner_radius")
            if props.windows_on != 'NONE':
                c.prop(props, "wall_bulge")
        else:
            c.prop(props, "sheet_thickness")

        c = _box(col, "Layers", 'SHADING_WIRE')
        c.prop(props, "layers")
        if props.layers > 1:
            c.prop(props, "layer_gap")
            c.prop(props, "layer_turn")
            sub = c.column()
            sub.active = abs(props.twist) > 1e-6     # nothing to invert at 0
            sub.enabled = sub.active
            sub.prop(props, "alternate_twist")

        c = _box(col, "Form", 'EMPTY_SINGLE_ARROW')
        c.prop(props, "stretch")

        c = _box(col, "Detail", 'MOD_SUBSURF')
        c.prop(props, "outline_segments")
        c.prop(props, "rings")
        c.prop(props, "smooth")

        self.draw_info(col, mesh, props)

        col.separator()
        col.operator("orbis_lab.freeze", icon='FREEZE', text_ctxt=CTX)
        note = col.column(align=True)
        note.scale_y = 0.8
        scrivi(note, T("Settings cannot be animated in this version"), 'INFO')

    @staticmethod
    def draw_info(layout, mesh, props):
        box = layout.box()
        box.label(text="Info", text_ctxt=CTX, icon='INFO')
        c = box.column(align=True)

        def line(text, icon='NONE'):
            scrivi(c, text, icon)

        if props.stat_over_hard:
            line(T("Too many vertices (%d): lower Outline Segments, Rings or Layers") % props.stat_estimate,
                 'ERROR')
            return
        if props.stat_pending:
            line(T("Values of the last build"), 'TIME')
        line(T("Vertices: %d   Faces: %d") % (props.stat_verts, props.stat_faces))
        if props.stat_windows:
            line(T("Windows: %d") % props.stat_windows)
        if props.stat_faces == 0:
            line(T("Windows fill the whole surface: nothing is left"), 'ERROR')
        closed = props.stat_boundary == 0 and props.stat_faces > 0
        if closed:
            line(T("Closed surface: yes"))
            if props.stat_genus >= 0:
                if props.stat_genus_expected >= 0:
                    line(T("Genus: %d (expected %d)") % (props.stat_genus, props.stat_genus_expected))
                else:
                    line(T("Genus: %d") % props.stat_genus)
        else:
            line(T("Open surface: %d border edges") % props.stat_boundary)
        if props.stat_nonmanifold:
            line(T("Non-manifold edges: %d") % props.stat_nonmanifold, 'ERROR')
        if props.stat_touch:
            line(T("Windows touch: the mesh is not manifold at the contacts"), 'ERROR')
        if props.stat_clamped:
            line(T("Shell: Window Size limited to 0.98"), 'INFO')
        if props.stat_overlap:
            line(T("Layers may interpenetrate: %s") % props.stat_overlap, 'ERROR')
        if not mesh.is_editmode and props.built_faces and (
                len(mesh.vertices) != props.built_verts or len(mesh.polygons) != props.built_faces
                or (props.built_checksum and shape_checksum(mesh) != props.built_checksum)):
            line(T("Mesh edited by hand: rebuilding will overwrite it"), 'ERROR')


classes = (ORBISLAB_MT_add, ORBISLAB_PT_main)


def register_menu():
    bpy.types.VIEW3D_MT_mesh_add.append(menu_add)


def unregister_menu():
    bpy.types.VIEW3D_MT_mesh_add.remove(menu_add)
