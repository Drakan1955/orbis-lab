# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Drakan
"""Platonic base solids and the cells built on them.

Every solid is inscribed in the unit sphere. A *cell* is the region of the
sphere that belongs to one site (a face or a vertex of the solid). Seen from
the cell centre with a gnomonic projection, each cell is a regular polygon:
the ring of its boundary points alternates corners (A) and side midpoints (B).
"""

import math
import numpy as np


BASES = ('TETRA', 'OCTA', 'CUBE', 'ICOSA', 'DODECA')


def _normalize(v):
    v = np.asarray(v, dtype=float)
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / n


def _icosa_vertices():
    h = 1.0 / math.sqrt(5.0)
    r = 2.0 / math.sqrt(5.0)
    pts = [(0.0, 0.0, 1.0)]
    pts += [(r * math.cos(math.radians(72 * k)), r * math.sin(math.radians(72 * k)), h) for k in range(5)]
    pts += [(r * math.cos(math.radians(36 + 72 * k)), r * math.sin(math.radians(36 + 72 * k)), -h) for k in range(5)]
    pts.append((0.0, 0.0, -1.0))
    return np.array(pts)


def _rotation_to_z(v):
    """Rotation matrix that brings unit vector v onto +Z."""
    v = v / np.linalg.norm(v)
    z = np.array([0.0, 0.0, 1.0])
    axis = np.cross(v, z)
    s = np.linalg.norm(axis)
    c = float(np.dot(v, z))
    if s < 1e-12:
        return np.eye(3) if c > 0 else np.diag([1.0, -1.0, -1.0])
    axis /= s
    x, y, w = axis
    t = 1.0 - c
    return np.array([
        [t * x * x + c, t * x * y - s * w, t * x * w + s * y],
        [t * x * y + s * w, t * y * y + c, t * y * w - s * x],
        [t * x * w - s * y, t * y * w + s * x, t * w * w + c],
    ])


def _hull_faces(V):
    """Faces of a convex polyhedron whose vertices are V, CCW seen from outside."""
    n = len(V)
    planes = {}
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                nrm = np.cross(V[j] - V[i], V[k] - V[i])
                ln = np.linalg.norm(nrm)
                if ln < 1e-9:
                    continue
                nrm /= ln
                d = float(np.dot(nrm, V[i]))
                if d < 0:
                    nrm, d = -nrm, -d
                side = V @ nrm - d
                if np.all(side <= 1e-7):
                    key = tuple(np.round(nrm, 6))
                    planes[key] = (nrm, d)
    faces = []
    for nrm, d in planes.values():
        idx = [i for i in range(n) if abs(float(np.dot(V[i], nrm)) - d) < 1e-6]
        cen = V[idx].mean(axis=0)
        e1 = V[idx[0]] - cen
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(nrm, e1)
        ang = [math.atan2(float(np.dot(V[i] - cen, e2)), float(np.dot(V[i] - cen, e1))) for i in idx]
        order = [i for _, i in sorted(zip(ang, idx))]
        faces.append(order)
    # stable order: by face centre, top to bottom then by angle
    def key(f):
        c = V[f].mean(axis=0)
        return (-round(float(c[2]), 5), round(math.atan2(c[1], c[0]), 5))
    faces.sort(key=key)
    return faces


_SOLIDS = {}


def base_solid(name):
    """Return (V, F): unit-circumradius vertices and CCW faces (cached)."""
    if name not in _SOLIDS:
        _SOLIDS[name] = _make_solid(name)
    V, F = _SOLIDS[name]
    return V.copy(), [list(f) for f in F]


def _make_solid(name):
    if name == 'TETRA':
        V = _normalize(np.array([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)], dtype=float))
        V = V @ _rotation_to_z(V[0]).T
    elif name == 'OCTA':
        V = np.array([(0, 0, 1), (1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, -1)], dtype=float)
    elif name == 'CUBE':
        V = _normalize(np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], dtype=float))
    elif name == 'ICOSA':
        V = _icosa_vertices()
    elif name == 'DODECA':
        IV = _icosa_vertices()
        IF = _hull_faces(IV)
        V = _normalize(np.array([IV[f].mean(axis=0) for f in IF]))
    else:
        raise ValueError(name)
    return V, _hull_faces(V)


class Cell:
    """One site: centre c (unit), ring of 2n unit points A0,B0,A1,B1... (CCW from outside)."""
    __slots__ = ('c', 'ring', 'n')

    def __init__(self, c, ring, n):
        self.c = c
        self.ring = ring
        self.n = n


def cells(base, sites):
    """Cells of base solid for sites 'FACES' or 'VERTICES' ('NONE' uses faces)."""
    V, F = base_solid(base)
    if sites in ('FACES', 'NONE'):
        out = []
        for f in F:
            c = _normalize(V[f].mean(axis=0))
            ring = []
            k = len(f)
            for i in range(k):
                a = V[f[i]]
                b = V[f[(i + 1) % k]]
                ring.append(a)
                ring.append(_normalize((a + b) * 0.5))
            out.append(Cell(c, np.array(ring), k))
        return out
    # vertex sites: corners are the centres of the faces around the vertex
    centers = [_normalize(V[f].mean(axis=0)) for f in F]
    out = []
    for vi in range(len(V)):
        around = [fi for fi, f in enumerate(F) if vi in f]
        c = V[vi]
        # order faces CCW around c
        e1 = centers[around[0]] - np.dot(centers[around[0]], c) * c
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(c, e1)
        around.sort(key=lambda fi: math.atan2(float(np.dot(centers[fi], e2)), float(np.dot(centers[fi], e1))))
        k = len(around)
        ring = []
        for i in range(k):
            a = centers[around[i]]
            b = centers[around[(i + 1) % k]]
            ring.append(a)
            ring.append(_normalize(a + b))
        out.append(Cell(c, np.array(ring), k))
    return out


def face_planes(base):
    """Unit outward normals of the faces and the inradius (plane distance)."""
    V, F = base_solid(base)
    normals = np.array([_normalize(V[f].mean(axis=0)) for f in F])
    h = float(np.dot(normals[0], V[F[0][0]]))
    return normals, h


def radial(dirs, normals, h, inflate):
    """Radius of the surface along unit directions: polyhedron (0) to sphere (1)."""
    dots = dirs @ normals.T
    r_poly = h / np.max(dots, axis=1)
    return (1.0 - inflate) * r_poly + inflate


def site_count(base, sites):
    V, F = base_solid(base)
    return len(V) if sites == 'VERTICES' else len(F)


def cell_valence(base, sites):
    V, F = base_solid(base)
    if sites == 'VERTICES':
        return sum(1 for f in F if 0 in f)
    return len(F[0])
