# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Drakan
"""Geometry engine of Orbis Lab (pure numpy, no bpy).

Pipeline for every layer: cells of the base solid -> window outline and rings
of quads in each cell (on the unit sphere of directions) -> radius from the
polyhedron/sphere blend -> optional inner shell and tunnel walls. Then all
layers are welded, cleaned and returned as flat polygon arrays.
"""

import math
import numpy as np

from . import bases
from .windows import cell_radius, window_radius

SHELL_MAX_WINDOW = 0.98
SWIRL_MAX = 0.45
TWIST_FULL = math.radians(60.0)
NO_WINDOW = 1e-3
FACET_DEPTH_SCALE = 0.6
WELD_SCALE = 1.0e6


class Params:
    """Plain copy of the generator settings (read from the property group)."""
    FIELDS = (
        'base', 'size', 'windows_on', 'window_size', 'roundness', 'star', 'twist',
        'inflate', 'facet_depth', 'body', 'inner_radius', 'wall_bulge',
        'layers', 'layer_gap', 'layer_turn', 'alternate_twist', 'stretch',
        'outline_segments', 'rings',
    )

    def __init__(self, **kw):
        self.base = 'ICOSA'
        self.size = 1.0
        self.windows_on = 'FACES'
        self.window_size = 0.6
        self.roundness = 1.0
        self.star = 0.0
        self.twist = 0.0
        self.inflate = 1.0
        self.facet_depth = 0.0
        self.body = 'SHELL'
        self.inner_radius = 0.9
        self.wall_bulge = 0.0
        self.layers = 1
        self.layer_gap = 0.1
        self.layer_turn = math.radians(36.0)
        self.alternate_twist = False
        self.stretch = 1.0
        self.outline_segments = 24
        self.rings = 4
        for k, v in kw.items():
            setattr(self, k, v)

    @classmethod
    def from_props(cls, props):
        return cls(**{f: getattr(props, f) for f in cls.FIELDS})

    # derived values -------------------------------------------------------
    @property
    def shell(self):
        return self.body == 'SHELL'

    @property
    def effective_window(self):
        if self.windows_on == 'NONE':
            return 0.0
        w = max(0.0, min(1.0, self.window_size))
        if self.shell:
            w = min(w, SHELL_MAX_WINDOW)
        return 0.0 if w < NO_WINDOW else w

    @property
    def has_windows(self):
        return self.effective_window > 0.0

    @property
    def window_clamped(self):
        return self.shell and self.windows_on != 'NONE' and self.window_size > SHELL_MAX_WINDOW

    def sites(self):
        return 'FACES' if self.windows_on == 'NONE' else self.windows_on

    def half_segments(self, n):
        return max(1, int(round(self.outline_segments / (2.0 * n))))


def layer_scales(p):
    """List of (outer, inner) radius scales per layer; inner == outer for sheets."""
    out = []
    outer = 1.0
    for _ in range(max(1, int(p.layers))):
        if outer <= 0.05:
            break
        inner = outer * p.inner_radius if p.shell else outer
        out.append((outer, inner))
        outer = inner - p.layer_gap
    return out


def estimate_vertices(p):
    """Upper bound of the vertex count before welding (exact formula, no build)."""
    sites = p.sites()
    n = bases.cell_valence(p.base, sites)
    count = bases.site_count(p.base, sites)
    N = 2 * n * p.half_segments(n)
    R = max(1, int(p.rings))
    if p.has_windows:
        per = (R + 1) * N
        if p.shell:
            per = 2 * per + (R - 1) * N
    else:
        per = 1 + R * N
        if p.shell:
            per *= 2
    return per * count * len(layer_scales(p))


def expected_genus(p):
    """Sum of genera expected for a closed shell result (None for open sheets)."""
    layers = len(layer_scales(p))
    if not p.shell:
        return None if p.has_windows else 0
    if not p.has_windows:
        return 0
    return layers * (bases.site_count(p.base, p.sites()) - 1)


def expected_components(p):
    layers = len(layer_scales(p))
    if p.shell and not p.has_windows:
        return 2 * layers
    return layers


# ---------------------------------------------------------------------------
def _slerp_samples(a, b, m):
    """m points from a (included) towards b (excluded) along the great circle."""
    dot = float(np.clip(np.dot(a, b), -1.0, 1.0))
    om = math.acos(dot)
    t = np.arange(m) / m
    if om < 1e-12:
        return np.repeat(a[None], m, axis=0)
    s = math.sin(om)
    return (np.sin((1.0 - t) * om)[:, None] * a + np.sin(t * om)[:, None] * b) / s


def _rot_z(angle):
    c, s = math.cos(angle), math.sin(angle)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


class _Collector:
    def __init__(self):
        self.verts = []
        self.count = 0
        self.quads = []
        self.tris = []

    def add(self, pts):
        pts = np.asarray(pts, dtype=float).reshape(-1, 3)
        base = self.count
        self.verts.append(pts)
        self.count += len(pts)
        return base


def _grid_quads(idx):
    """Quads between consecutive rows of an index grid (rows, N), wrapping in N."""
    a = idx[:-1]
    b = idx[1:]
    a1 = np.roll(a, -1, axis=1)
    b1 = np.roll(b, -1, axis=1)
    return np.stack([a, b, b1, a1], axis=-1).reshape(-1, 4)


def _build_cell(col, cell, p, normals, h, scale_out, scale_in, twist, rot):
    n = cell.n
    c = cell.c
    ring = cell.ring
    e1 = ring[0] - np.dot(ring[0], c) * c
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(c, e1)

    m = p.half_segments(n)
    boundary = np.concatenate([_slerp_samples(ring[j], ring[(j + 1) % (2 * n)], m) for j in range(2 * n)])
    N = len(boundary)
    g = boundary / (boundary @ c)[:, None] - c
    theta = np.arctan2(g @ e2, g @ e1)
    gb = ring[1] / np.dot(ring[1], c) - c
    a = float(np.linalg.norm(gb))

    R = max(1, int(p.rings))
    win = p.effective_window

    def to_dirs(ang, rho):
        d = c + (rho * np.cos(ang))[..., None] * e1 + (rho * np.sin(ang))[..., None] * e2
        return d / np.linalg.norm(d, axis=-1, keepdims=True)

    def radius(dirs, u):
        r = bases.radial(dirs.reshape(-1, 3), normals, h, p.inflate).reshape(dirs.shape[:-1])
        if p.windows_on == 'NONE' and p.facet_depth != 0.0:
            r = r * (1.0 + FACET_DEPTH_SCALE * p.facet_depth * (1.0 - u))
        return r

    if win > 0.0:
        cap = SHELL_MAX_WINDOW if p.shell else 1.0
        swirl = SWIRL_MAX * max(-1.0, min(1.0, twist / TWIST_FULL))
        # Twist turns only the window outline: the rows of quads stay radial,
        # so they cannot shear and fold over on thin ribs.
        rw = window_radius(theta - twist, n, a, win, p.roundness, p.star, swirl)
        cr = cell_radius(theta, n, a)
        rw = np.minimum(rw, cap * cr)
        f0 = rw / cr
        us = np.arange(R + 1) / R
        dirs = np.empty((R + 1, N, 3))
        for j, u in enumerate(us):
            if j == R:
                dirs[j] = boundary
                continue
            dirs[j] = to_dirs(theta, (f0 + (1.0 - f0) * u) * cr)
        rad = radius(dirs, us[:, None])
        surf = dirs * rad[..., None]
        outer = (surf * scale_out) @ rot.T
        base_o = col.add(outer)
        idx_o = base_o + np.arange((R + 1) * N).reshape(R + 1, N)
        col.quads.append(_grid_quads(idx_o))
        if not p.shell:
            return
        inner = (surf * scale_in) @ rot.T
        base_i = col.add(inner)
        idx_i = base_i + np.arange((R + 1) * N).reshape(R + 1, N)
        col.quads.append(_grid_quads(idx_i)[:, ::-1])
        # tunnel walls between the two window outlines
        po = surf[0] * scale_out
        pi_ = surf[0] * scale_in
        rows = [idx_o[0]]
        if R > 1:
            hdir = po - (po @ c)[:, None] * c
            hdir /= np.maximum(np.linalg.norm(hdir, axis=1, keepdims=True), 1e-12)
            thick = np.linalg.norm(po - pi_, axis=1)
            rad_o = np.linalg.norm(po, axis=1)
            rho_w = rw
            width_mat = (cr - rho_w) * rad_o / (1.0 + rho_w ** 2)
            width_hole = rho_w * rad_o / (1.0 + rho_w ** 2)
            limit = np.where(p.wall_bulge >= 0.0, 0.45 * width_mat, 0.45 * width_hole)
            mag = abs(p.wall_bulge) * np.minimum(0.5 * thick, limit)
            sign = 1.0 if p.wall_bulge >= 0.0 else -1.0
            mids = []
            for k in range(1, R):
                v = k / R
                pts = (1.0 - v) * po + v * pi_ + (sign * mag * math.sin(math.pi * v))[:, None] * hdir
                mids.append(pts)
            base_w = col.add(np.concatenate(mids) @ rot.T)
            for k in range(R - 1):
                rows.append(base_w + k * N + np.arange(N))
        rows.append(idx_i[0])
        rows = np.array(rows)
        a_ = rows[:-1]
        b_ = rows[1:]
        col.quads.append(np.stack([a_, np.roll(a_, -1, axis=1), np.roll(b_, -1, axis=1), b_], axis=-1).reshape(-1, 4))
        return

    # no window: fan around the centre
    us = np.arange(1, R + 1) / R
    dirs = np.empty((R, N, 3))
    for j, u in enumerate(us):
        if j == R - 1:
            dirs[j] = boundary
            continue
        dirs[j] = to_dirs(theta, u * cell_radius(theta, n, a))
    rad = radius(dirs, us[:, None])
    surf = dirs * rad[..., None]
    rc = radius(c[None, :], np.zeros(1))[0]
    centre = c * rc
    for scale, flip in ((scale_out, False), (scale_in, True)) if p.shell else ((scale_out, False),):
        cidx = col.add((centre * scale) @ rot.T)
        base = col.add((surf * scale) @ rot.T)
        idx = base + np.arange(R * N).reshape(R, N)
        tri = np.stack([np.full(N, cidx), idx[0], np.roll(idx[0], -1)], axis=-1)
        q = _grid_quads(idx) if R > 1 else np.zeros((0, 4), dtype=np.int64)
        if flip:
            tri = tri[:, ::-1]
            q = q[:, ::-1]
        col.tris.append(tri)
        if len(q):
            col.quads.append(q)


class Result:
    def __init__(self):
        self.verts = np.zeros((0, 3))
        self.loops = np.zeros(0, dtype=np.int64)
        self.starts = np.zeros(0, dtype=np.int64)
        self.sizes = np.zeros(0, dtype=np.int64)


def _weld_and_clean(col):
    V = np.concatenate(col.verts) if col.verts else np.zeros((0, 3))
    key = np.round(V * WELD_SCALE).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1)
    newV = V[first]
    quads = inv[np.concatenate(col.quads)] if col.quads else np.zeros((0, 4), dtype=np.int64)
    tris = inv[np.concatenate(col.tris)] if col.tris else np.zeros((0, 3), dtype=np.int64)

    # quads that lost one corner become triangles, worse ones are dropped
    if len(quads):
        e = np.stack([quads[:, 0] == quads[:, 1], quads[:, 1] == quads[:, 2],
                      quads[:, 2] == quads[:, 3], quads[:, 3] == quads[:, 0]], axis=1)
        diag = (quads[:, 0] == quads[:, 2]) | (quads[:, 1] == quads[:, 3])
        nd = e.sum(axis=1)
        keep_q = (nd == 0) & ~diag
        one = (nd == 1) & ~diag
        extra = []
        for k in range(4):
            sel = one & e[:, k]
            if np.any(sel):
                q = quads[sel]
                order = [i for i in range(4) if i != (k + 1) % 4]
                extra.append(q[:, order])
        if extra:
            tris = np.concatenate([tris] + extra) if len(tris) else np.concatenate(extra)
        quads = quads[keep_q]
    if len(tris):
        ok = (tris[:, 0] != tris[:, 1]) & (tris[:, 1] != tris[:, 2]) & (tris[:, 2] != tris[:, 0])
        tris = tris[ok]

    # vertices no longer used by any face are removed
    used = np.zeros(len(newV), dtype=bool)
    if len(quads):
        used[quads.ravel()] = True
    if len(tris):
        used[tris.ravel()] = True
    remap = np.cumsum(used) - 1
    newV = newV[used]
    quads = remap[quads] if len(quads) else quads
    tris = remap[tris] if len(tris) else tris

    res = Result()
    res.verts = newV
    res.loops = np.concatenate([quads.ravel(), tris.ravel()]).astype(np.int64)
    res.sizes = np.concatenate([np.full(len(quads), 4), np.full(len(tris), 3)]).astype(np.int64)
    res.starts = (np.cumsum(res.sizes) - res.sizes).astype(np.int64)
    return res


class Job:
    """Incremental build: iterate steps() to completion, then read .result."""

    def __init__(self, params):
        self.p = params
        self.result = None
        self.layers = layer_scales(params)
        self.cells = bases.cells(params.base, params.sites())
        self.normals, self.h = bases.face_planes(params.base)
        self.total = len(self.layers) * len(self.cells) + 2

    def steps(self, batch=8):
        p = self.p
        col = _Collector()
        done = 0
        for li, (s_out, s_in) in enumerate(self.layers):
            twist = p.twist * ((-1) ** li if p.alternate_twist else 1)
            rot = _rot_z(li * p.layer_turn)
            for ci, cell in enumerate(self.cells):
                _build_cell(col, cell, p, self.normals, self.h, s_out, s_in, twist, rot)
                done += 1
                if done % batch == 0:
                    yield done / self.total
        res = _weld_and_clean(col)
        yield (done + 1) / self.total
        v = res.verts * p.size
        v[:, 2] *= p.stretch
        res.verts = v
        self.result = res
        yield 1.0

    def run(self):
        for _ in self.steps(batch=10 ** 9):
            pass
        return self.result


def build(params):
    return Job(params).run()


# ---------------------------------------------------------------------------
def mesh_stats(res):
    """Counts and topology figures computed from the polygon arrays."""
    nV = len(res.verts)
    nF = len(res.sizes)
    if nF == 0:
        return dict(verts=nV, faces=0, edges=0, chi=nV, boundary=0, nonmanifold=0)
    nxt = np.arange(len(res.loops)) + 1
    ends = res.starts + res.sizes
    nxt[ends - 1] = res.starts
    a = res.loops
    b = res.loops[nxt]
    e = np.sort(np.stack([a, b], axis=1), axis=1)
    _, counts = np.unique(e, axis=0, return_counts=True)
    nE = len(counts)
    return dict(verts=nV, faces=nF, edges=nE, chi=nV - nE + nF,
                boundary=int((counts == 1).sum()), nonmanifold=int((counts > 2).sum()))


def _fibonacci(n):
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * i / n)
    th = math.pi * (1 + 5 ** 0.5) * i
    return np.stack([np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)], axis=1)


def layer_overlaps(p):
    """Pairs (i, i+1) of consecutive layers whose surfaces may interpenetrate.

    Compared along many directions before Stretch: Stretch scales every layer
    in the same way, so it cannot create or remove an overlap.
    """
    layers = layer_scales(p)
    if len(layers) < 2:
        return []
    normals, h = bases.face_planes(p.base)
    V, _ = bases.base_solid(p.base)
    dirs = _fibonacci(3000)
    out = []
    depth = p.facet_depth if p.windows_on == 'NONE' else 0.0
    grow = max(1.0, 1.0 + FACET_DEPTH_SCALE * depth)
    shrink = min(1.0, 1.0 + FACET_DEPTH_SCALE * depth)
    for i in range(len(layers) - 1):
        r_in = _rot_z(i * p.layer_turn)
        r_out = _rot_z((i + 1) * p.layer_turn)
        sample = np.concatenate([dirs, V @ r_out.T, normals @ r_in.T, V @ r_in.T, normals @ r_out.T])
        env_in = layers[i][1] * shrink * bases.radial(sample @ r_in, normals, h, p.inflate)
        env_out = layers[i + 1][0] * grow * bases.radial(sample @ r_out, normals, h, p.inflate)
        if np.any(env_out > env_in - 1e-9):
            out.append((i, i + 1))
    return out
