# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Drakan
#
# This program is free software: you can redistribute it and/or modify it
# under the terms of the GNU General Public License as published by the Free
# Software Foundation, either version 3 of the License, or (at your option)
# any later version. It is distributed WITHOUT ANY WARRANTY; see the GNU
# General Public License for more details: <https://www.gnu.org/licenses/>.

bl_info = {
    "name": "Orbis Lab",
    "author": "Drakan",
    "version": (1, 0, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Add > Mesh > Orbis Lab, View3D > Sidebar > Orbis",
    "description": "Sculptural pierced spheres and shells built on the Platonic solids",
    "category": "Add Mesh",
}

import bpy

from . import orbis_lab_i18n, prefs, properties, operators, ui

_classes = prefs.classes + properties.classes + operators.classes + ui.classes


def register():
    orbis_lab_i18n.register()
    for cls in _classes:
        bpy.utils.register_class(cls)
    properties.register_props()
    ui.register_menu()


def unregister():
    ui.unregister_menu()
    properties.unregister_props()
    for cls in reversed(_classes):
        bpy.utils.unregister_class(cls)
    orbis_lab_i18n.unregister()
