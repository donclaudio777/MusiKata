"""Chladni-like figures on a round plate, and sand settling on their still lines (draft for mockups)."""
import numpy as np

TAU = np.linspace(0, np.pi, 257)


def jn(n, x):
    """Bessel J_n(x) by its integral form; x any shape."""
    x = np.asarray(x, float)
    v = np.cos(n * TAU - x[..., None] * np.sin(TAU))
    return np.trapezoid(v, TAU, axis=-1) / np.pi


def zeros(n, count):
    xs = np.arange(0.05, 60, 0.01)
    j = jn(n, xs)
    idx = np.nonzero(np.sign(j[:-1]) != np.sign(j[1:]))[0]
    return xs[idx][:count] if n else xs[idx][:count]


def mode(n, m, r, t, phase=0.0, free=0.96):
    """One mode: J_n(k r) cos(n t + phase), k a little under the m-th zero so the rim moves (a free plate)."""
    k = zeros(n, m)[m - 1] * free
    rs = np.linspace(0, 1, 2001)
    return np.interp(r, rs, jn(n, k * rs)) * np.cos(n * t + phase)


GRID = 241


def field(parts, grid=None):
    """A figure, `parts` [(n, m, weight, phase)], on a GRID x GRID square over [-1, 1]^2."""
    g = np.linspace(-1, 1, grid or GRID)
    X, Y = np.meshgrid(g, g)
    r = np.hypot(X, Y)
    t = np.arctan2(X, -Y)   # from the top, clockwise
    z = sum(w * mode(n, m, np.minimum(r, 1.0), t, ph) for n, m, w, ph in parts)
    return z / np.abs(z[r <= 1]).max()


def open_field(parts, ax, ay, cols, rows):
    """A figure with no rim: the round plate's modes carried on past r = 1 out to a box
    [-ax, ax] x [-ay, ay] (plate units), the outer rings evened up (Bessel waves fade as 1/sqrt(r)),
    so the figure keeps rippling out to the window's edges."""
    X, Y = np.meshgrid(np.linspace(-ax, ax, cols), np.linspace(-ay, ay, rows))
    r = np.hypot(X, Y)
    t = np.arctan2(X, -Y)
    rs = np.linspace(0, float(r.max()) + 0.01, 4001)
    z = 0
    for n, m, w, ph in parts:
        k = zeros(n, m)[m - 1] * 0.96
        z = z + w * np.interp(r, rs, jn(n, k * rs)) * np.cos(n * t + ph)
    z = z * np.sqrt(np.maximum(r, 0.6))
    return z / np.abs(z).max()


def square_field(n, m):
    g = np.linspace(-1, 1, GRID)
    X, Y = np.meshgrid((g + 1) / 2, (g + 1) / 2)
    return np.cos(n * np.pi * X) * np.cos(m * np.pi * Y) - np.cos(m * np.pi * X) * np.cos(n * np.pi * Y)


def scatter(count, rng, square=False):
    if square:
        return rng.uniform(-1, 1, (count, 2))
    a = rng.uniform(0, 2 * np.pi, count); r = np.sqrt(rng.uniform(0, 1, count)) * 0.99
    return np.c_[r * np.sin(a), -r * np.cos(a)]


def settle(pts, z, steps, rng, rate=0.008, jitter=0.012, floor=0.8, loose=0.15, square=False, box=None):
    """Sand on a shaking plate: each grain slides down the plate's motion (z squared) toward the
    still lines and hops at random, harder where the plate moves more; a share of `loose` grains
    hop three times as hard, so the lines stay sandy, with strays across the plate. `box` (ax, ay):
    z spans [-ax, ax] x [-ay, ay] and the grains stay in it; otherwise z spans [-1, 1]^2."""
    pts = pts.copy()
    kick = np.where(np.random.default_rng(11).random(len(pts)) < loose, 3.0, 1.0)
    rows, cols = z.shape
    ax, ay = box or (1.0, 1.0)
    e = z * z
    gy, gx = np.gradient(e, 2 * ay / (rows - 1), 2 * ax / (cols - 1))
    for s in range(steps):
        ci = np.clip(((pts[:, 0] + ax) / (2 * ax) * (cols - 1)).round().astype(int), 0, cols - 1)
        ri = np.clip(((pts[:, 1] + ay) / (2 * ay) * (rows - 1)).round().astype(int), 0, rows - 1)
        a = np.abs(z[ri, ci])
        g = np.c_[gx[ri, ci], gy[ri, ci]]
        n = np.hypot(g[:, 0], g[:, 1])[:, None] + 1e-6
        pts += -rate * g / np.maximum(n, 1.0) * 0.5 - 0.004 * g / n * (a[:, None] > 0.02)
        pts += rng.normal(0, 1, pts.shape) * (jitter * kick * (floor + a))[:, None]
        if box:
            pts[:, 0] = np.clip(pts[:, 0], -ax, ax); pts[:, 1] = np.clip(pts[:, 1], -ay, ay)
        elif square:
            pts = np.clip(pts, -0.995, 0.995)
        else:
            r = np.hypot(pts[:, 0], pts[:, 1])
            out = r > 0.99
            pts[out] *= (0.99 / r[out])[:, None]
    return pts
