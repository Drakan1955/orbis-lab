# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Drakan
"""Operators: Add, Apply Preset, Build (modal with timer heartbeat), Freeze."""

import time

import bpy
from bpy.props import EnumProperty
from bpy.types import Operator

from . import builder, catalog, meshio, properties
from .orbis_lab_i18n import CTX, T

TIMER_STEP = 0.02
TIME_BUDGET = 0.05


def orbis_mesh(context):
    ob = context.active_object
    if ob is None or ob.type != 'MESH':
        return None
    mesh = ob.data
    if not mesh.orbis_lab.is_orbis:
        return None
    return mesh


class ORBISLAB_OT_add(Operator):
    bl_idname = "orbis_lab.add"
    bl_label = "Orbis Lab"
    bl_description = "Add an Orbis Lab shape from the catalog"
    bl_translation_context = CTX
    bl_options = {'REGISTER', 'UNDO'}

    preset: EnumProperty(name="Form", translation_context=CTX, items=catalog.enum_items(),
                         default='LANTERN', options={'SKIP_SAVE'})

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT'

    def execute(self, context):
        name = catalog.name_of(self.preset)
        mesh = bpy.data.meshes.new(name)
        ob = bpy.data.objects.new(name, mesh)
        context.collection.objects.link(ob)
        ob.location = context.scene.cursor.location
        for other in context.selected_objects:
            other.select_set(False)
        ob.select_set(True)
        context.view_layer.objects.active = ob
        props = mesh.orbis_lab
        properties.apply_preset(props, self.preset)
        props.is_orbis = True
        state = meshio.rebuild(mesh)
        if state != 'DONE':
            self.report({'INFO'}, T("Shape too large for real time: press Build"))
        return {'FINISHED'}


class ORBISLAB_OT_apply_preset(Operator):
    bl_idname = "orbis_lab.apply_preset"
    bl_label = "Apply Form"
    bl_description = "Set all the settings of the active Orbis Lab object to a form of the catalog"
    bl_translation_context = CTX
    bl_options = {'REGISTER', 'UNDO'}

    preset: EnumProperty(name="Form", translation_context=CTX, items=catalog.enum_items(),
                         options={'SKIP_SAVE'})

    @classmethod
    def poll(cls, context):
        mesh = orbis_mesh(context)
        return mesh is not None and not mesh.is_editmode

    def execute(self, context):
        mesh = orbis_mesh(context)
        props = mesh.orbis_lab
        properties.apply_preset(props, self.preset)
        if props.live:
            state = meshio.rebuild(mesh)
            if state != 'DONE':
                self.report({'INFO'}, T("Shape too large for real time: press Build"))
        else:
            props.stat_pending = True
        return {'FINISHED'}


class ORBISLAB_OT_build(Operator):
    bl_idname = "orbis_lab.build"
    bl_label = "Build"
    bl_description = "Build the shape now; large shapes are built in steps, Esc cancels"
    bl_translation_context = CTX
    bl_options = {'REGISTER', 'UNDO'}

    _timer = None
    _gen = None
    _job = None
    _mesh_name = ""

    @classmethod
    def poll(cls, context):
        mesh = orbis_mesh(context)
        return mesh is not None and not mesh.is_editmode

    def _prepare(self, context):
        mesh = orbis_mesh(context)
        p, est, state = meshio.check_limits(mesh)
        if state == 'HARD':
            mesh.orbis_lab.stat_over_hard = True
            mesh.orbis_lab.stat_pending = True
            self.report({'WARNING'}, T("Too many vertices: lower Outline Segments, Rings or Layers"))
            return None
        return mesh, p

    def execute(self, context):
        prep = self._prepare(context)
        if prep is None:
            return {'CANCELLED'}
        mesh, p = prep
        meshio.apply_result(mesh, p, builder.build(p))
        return {'FINISHED'}

    def invoke(self, context, event):
        if context.window is None:
            return self.execute(context)
        prep = self._prepare(context)
        if prep is None:
            return {'CANCELLED'}
        mesh, p = prep
        self._mesh_name = mesh.name
        self._job = builder.Job(p)
        self._gen = self._job.steps(batch=1)
        wm = context.window_manager
        self._timer = wm.event_timer_add(TIMER_STEP, window=context.window)
        wm.modal_handler_add(self)
        wm.progress_begin(0, 100)
        return {'RUNNING_MODAL'}

    def modal(self, context, event):
        if event.type == 'ESC':
            self.cancel(context)
            self.report({'INFO'}, T("Build cancelled: the mesh is unchanged"))
            return {'CANCELLED'}
        if event.type != 'TIMER':
            return {'PASS_THROUGH'}
        try:
            mesh = bpy.data.meshes.get(self._mesh_name)
            if mesh is None or mesh.is_editmode or self._gen is None:
                self.cancel(context)
                return {'CANCELLED'}
            start = time.perf_counter()
            while time.perf_counter() - start < TIME_BUDGET:
                try:
                    frac = next(self._gen)
                except StopIteration:
                    job = self._job
                    self.cancel(context)
                    meshio.apply_result(mesh, job.p, job.result)
                    return {'FINISHED'}
                context.window_manager.progress_update(int(frac * 100))
        except Exception as exc:
            self.cancel(context)
            self.report({'ERROR'}, T("Build failed: %s") % exc)
            return {'CANCELLED'}
        return {'RUNNING_MODAL'}

    def _finish(self, context):
        wm = context.window_manager
        if self._timer is not None:
            wm.event_timer_remove(self._timer)
            self._timer = None
            wm.progress_end()
        self._gen = None

    def cancel(self, context):
        self._finish(context)
        self._job = None


class ORBISLAB_OT_freeze(Operator):
    bl_idname = "orbis_lab.freeze"
    bl_label = "Freeze"
    bl_description = ("Detach the settings: the object becomes an ordinary mesh "
                      "(the OrbisLab Solidify modifier stays in the stack)")
    bl_translation_context = CTX
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        mesh = orbis_mesh(context)
        return mesh is not None and not mesh.is_editmode

    def execute(self, context):
        orbis_mesh(context).orbis_lab.is_orbis = False
        return {'FINISHED'}


classes = (ORBISLAB_OT_add, ORBISLAB_OT_apply_preset, ORBISLAB_OT_build, ORBISLAB_OT_freeze)
