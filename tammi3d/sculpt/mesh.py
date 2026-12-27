"""Ring lofts, curved sweeps, illustration shading and inverted-hull contours.

Positions stay in image coordinates until serialization. Each surface carries
its own normals, authored color, skin binding and optional expression targets.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation

from numpy import cos, sin, pi


def norm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def unit(v):
    return np.clip(v, 0, 1)


def smooth(v):
    u = unit(v)
    return u*u*(3-2*u)


def sample(rows, t):
    rows = np.asarray(rows, float)
    return PchipInterpolator(rows[:, 0], rows[:, 1:])(np.clip(t, rows[0, 0], rows[-1, 0]))


def spow(x, p):
    return np.sign(x) * np.abs(np.where(np.abs(x) < 1e-13, 0., x))**p


def polar(y, center, radii, power, n):
    angle = np.arange(n)*2*pi/n
    x = center[:, 0, None] + radii[:, 0, None] * spow(sin(angle), power)
    z = center[:, 1, None] + radii[:, 1, None] * spow(cos(angle), power)
    return np.stack([x, np.broadcast_to(y[:, None], x.shape), z], axis=2)


def loft(rows, power=1., n=40):
    rows = np.asarray(rows, dtype=float)
    steps = max(2, int(min(9, 25/len(rows))))
    y = np.r_[np.linspace(rows[:-1, 0], rows[1:, 0], steps, endpoint=False).T.ravel(), rows[-1, 0]]
    # End caps include an inner ring to retain crisp shading at garment hems.
    sections = sample(rows, y)
    p = polar(y, sections[:, :2], sections[:, 2:], power, n)
    c = p[[0, -1]].mean(axis=1, keepdims=True)
    ends = c + (p[[0, -1]] - c)*.997
    return np.concatenate([ends[:1], p, ends[1:]])


def oval(dims, power=1., n=28):
    y = np.linspace(-pi/2+.003, pi/2-.003, n//2+1)
    r = spow(cos(y), power)
    return polar(spow(sin(y), power), np.zeros((len(y), 2)), np.column_stack([r, r]), power, n)*dims[3:] + dims[:3]


def tube(rows, ratio=1., n=12):
    rows = np.asarray(rows, dtype=float)
    dt = np.linalg.norm(np.diff(rows[:, :3], axis=0), axis=1)
    if np.min(dt) < .00001:
        raise ValueError("pipe needs distinct neighboring positions")
    times = np.r_[0., np.cumsum(dt)]
    steps = min(6, max(2, int(28/len(rows))))
    q = np.r_[np.linspace(times[:-1], times[1:], steps, endpoint=False).T.ravel(), times[-1]]
    curve = PchipInterpolator(times, rows)(q)
    center, radius = curve[:, :3], curve[:, 3, None, None]
    tangent = norm(np.gradient(center, axis=0))
    side = np.empty_like(tangent)
    previous = np.array([0, 0, 1.])
    for j, direction in enumerate(tangent):
        v = np.cross(direction, previous)
        if np.linalg.norm(v) < 1e-6:
            v = np.cross(direction, np.eye(3)[np.argmin(np.abs(direction))])
        side[j] = norm(v)
        previous = np.cross(side[j], direction)
    up = norm(np.cross(side, tangent))
    a = np.arange(n)[:, None]*2*pi/n
    return center[:, None] + radius*(side[:, None]*sin(a) + ratio*up[:, None]*cos(a))


def topology(p):
    # Clockwise around y-down. The GLB conversion flips y and thus winding.
    i = np.arange(p.shape[0]*p.shape[1]).reshape(p.shape[:-1])
    j = np.roll(i, -1, axis=1)
    triangles = [np.stack([i[:-1], i[1:], j[1:]], axis=-1).reshape(-1, 3),
                 np.stack([i[:-1], j[1:], j[:-1]], axis=-1).reshape(-1, 3)]
    for row in (i[0], i[-1, ::-1]):
        triangles.append(np.stack([np.full(len(row)-2, row[0]), row[1:-1], row[2:]], axis=-1))
    return np.concatenate(triangles)


def outward(p):
    horizontal = np.roll(p, -1, axis=1) - np.roll(p, 1, axis=1)
    return norm(np.cross(horizontal, np.gradient(p, axis=0)))


def lighting(base, normals, p):
    # Key above the left shoulder, softer fill from the rear. The rear light
    # separates overlapping layers even with the camera directly behind them.
    k = normals @ [-.43, -.61, .66]
    fill = normals @ [.38, -.58, -.72]
    band = smooth((np.maximum(k, .82*fill)+.034)*5.1)
    lit = .766 + .124*band + .106*unit(k) + .074*unit(fill)
    rim = unit(.48 - np.abs(normals[..., 2])) * unit(.34+normals[..., 0])
    sheen = .048*unit(k)**9 + .034*unit(fill)**9 + .038*rim
    shaded = np.asarray(base) * lit[..., None]
    # Shift the hue under the brim and cuffs, keeping the hand-picked ink dark.
    shaded = shaded * (1 + (1-band)[...,None]*np.array([.035,-.025,.064]))
    return np.clip(shaded + (np.array([255, 236, 202]) - shaded)*sheen[..., None], 0, 255)



class Scene:
    def __init__(self, colors):
        self.colors = colors
        self.joints = {}
        self.meshes = []
        self.vertices = 0

    def joint(self, name, parent, point):
        self.joints[name] = (parent, np.array(point, float))

    def add(self, name, p, bone, color, *, outline=1.2, shade=True, morph=None, rotate=None, mirror=False):
        if rotate is not None:
            center = (p.min((0, 1)) + p.max((0, 1))) * .5
            p = (p-center) @ Rotation.from_euler("xyz", rotate, degrees=True).as_matrix().T + center
        if mirror:
            p = p[:, ::-1]*[-1., 1., 1.]
        normals = outward(p)
        v = p.reshape(-1, 3)
        if not np.isfinite(v).all() or np.abs(v).max() > 6000:
            raise ValueError("shape exceeds coordinate limits")
        base = self.colors[color] if isinstance(color, str) else color
        c = lighting(base, normals, p) if shade else np.broadcast_to(base, p.shape)
        indices = topology(p)
        keys = {k: (target - p).reshape(-1, 3) for k, target in (morph or {}).items()}
        bind = {bone: np.ones(len(v))} if isinstance(bone, str) else {
            k: np.broadcast_to(w, p.shape[:2]).ravel() for k, w in bone.items()
        }
        self.vertices += len(v) * (2 if outline else 1)
        if self.vertices > 900_000:
            raise ValueError("vertex limit exceeded, simplify or remove repeated details")
        self.meshes.append((name, v, indices, normals.reshape(-1, 3), c.reshape(-1, 3), bind, keys, False))
        if outline:
            offset = p + normals*outline
            contours = {k: (target + outward(target)*outline - offset).reshape(-1, 3)
                        for k, target in (morph or {}).items()}
            self.meshes.append((name+" ink", offset.reshape(-1, 3), indices[:, ::-1],
                                -normals.reshape(-1, 3), np.broadcast_to(self.colors["ink"], v.shape),
                                bind, contours, True))
