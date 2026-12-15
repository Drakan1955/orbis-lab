# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Drakan
"""Window outlines inside a cell, in polar gnomonic coordinates.

A cell with valence n is a regular n-gon in the gnomonic plane of its centre:
corners (A) at angles 2*pi*k/n, side midpoints (B) at apothem distance *a*.
A window is a polar curve rho(theta) inside it. Its polygon has its corners
on the cell's side midpoints, so at Window Size 1 neighbouring windows touch.
"""

import math
import numpy as np


def _phi_a(theta, n):
    """Signed angle from the nearest cell corner direction, in [-pi/n, pi/n]."""
    step = 2.0 * math.pi / n
    return np.mod(theta + step * 0.5, step) - step * 0.5


def cell_radius(theta, n, a):
    """Radius of the regular cell polygon (apothem a) along angle theta."""
    phi_b = math.pi / n - np.abs(_phi_a(theta, n))
    return a / np.cos(phi_b)


def window_radius(theta, n, a, size, roundness, star, swirl=0.0):
    """Radius of the (unrotated) window outline along angle theta.

    *swirl* bends every side into a pinwheel blade (chiral, sign = direction).
    """
    phi = _phi_a(theta, n)
    rw = size * a
    apothem = rw * math.cos(math.pi / n)
    rho_poly = apothem / np.cos(phi)
    rho = (1.0 - roundness) * rho_poly + roundness * rw
    bump = np.cos(phi * n * 0.5) ** 2
    rho = rho * (1.0 - 0.8 * star * bump)
    return rho * (1.0 + swirl * np.sin(phi * n))
