# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Drakan
"""Add-on preferences: the two vertex limits."""

import bpy
from bpy.props import IntProperty
from bpy.types import AddonPreferences

from .orbis_lab_i18n import CTX

ADDON_ID = __package__

LIVE_LIMIT_DEFAULT = 60000
HARD_LIMIT_DEFAULT = 1000000


class ORBISLAB_AddonPreferences(AddonPreferences):
    bl_idname = ADDON_ID

    live_limit: IntProperty(
        name="Live Limit", translation_context=CTX,
        description="Above this number of vertices the shape is no longer rebuilt in real time: use Build",
        default=LIVE_LIMIT_DEFAULT, min=1000, max=5000000)
    hard_limit: IntProperty(
        name="Hard Limit", translation_context=CTX,
        description="Above this number of vertices the shape is not built at all",
        default=HARD_LIMIT_DEFAULT, min=10000, max=20000000)

    def draw(self, context):
        col = self.layout.column()
        col.prop(self, "live_limit")
        col.prop(self, "hard_limit")


def limits():
    """(live, hard) vertex limits; defaults when the preferences are not reachable."""
    try:
        prefs = bpy.context.preferences.addons[ADDON_ID].preferences
        return int(prefs.live_limit), int(max(prefs.hard_limit, prefs.live_limit))
    except (KeyError, AttributeError):
        return LIVE_LIMIT_DEFAULT, HARD_LIMIT_DEFAULT


classes = (ORBISLAB_AddonPreferences,)
