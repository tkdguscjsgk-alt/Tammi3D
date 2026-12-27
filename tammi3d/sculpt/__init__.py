"""Safe, bounded Tammi 3D recipe interpreter. No model-authored Python."""
from pathlib import Path
import re

import numpy as np

from .guide import GUIDE
from .mesh import Scene, loft, oval, tube
from .glb import write

__all__ = ["GUIDE", "build"]

COLORS = dict(skin="f6bb8e", hair="5b352b", iris="60381b", top="17776c", trim="e59e43",
              pants="374259", shoe="62382d", sole="362723", ink="241924",
              glove="skin", sleeve="top")
BASE = dict(head=[205, 152, 158, 143], torso=[365, 610, 116, 92, 77],
            arm=[108, 398, 174, 512, 224, 622, 43], leg=[64, 731, 907, 48],
            eyes=[222, 52, 23, 30], hair=True, ears=True, face=True, storybook=False,
            sleeve=.8, boots=.3)


def number(x, lower=-2000, upper=2000):
    if type(x) not in (int, float) or not lower <= x <= upper:
        raise ValueError(f"expected a number between {lower} and {upper}")
    return float(x)


def vector(data, size):
    if not isinstance(data, list) or len(data) != size:
        raise ValueError(f"expected a row of {size} numbers")
    return [number(x) for x in data]


def flag(value):
    if type(value) is not bool:
        raise ValueError("expected true or false")
    return value


def color(value, palette):
    if not isinstance(value, str) or len(value) > 64:
        raise ValueError("invalid color")
    if value in palette:
        return palette[value]
    if re.fullmatch("#?[0-9a-fA-F]{6}", value):
        return np.array(list(bytes.fromhex(value.lstrip("#"))), dtype=float)
    raise ValueError(f"unknown color '{value}', expected palette key or six hex digits")


def parse_palette(values, image):
    if not isinstance(values, dict) or len(values) > 128:
        raise ValueError("expected a palette object with up to 128 entries")
    raw = {**COLORS, **values}
    palette = {}
    for k, entry in raw.items():
        if not isinstance(k, str) or len(k) > 64:
            raise ValueError("invalid palette key")
        seen = {k}
        v = entry
        while isinstance(v, str) and v in raw:
            if v in seen:
                raise ValueError(f"cyclic color alias at {k}")
            seen.add(v)
            v = raw[v]
        # A swatch samples an interior patch of the source, never a whole decal.
        if isinstance(v, list):
            from PIL import Image
            u, t = vector(v, 2)
            if not (0 <= u <= 1 and 0 <= t <= 1):
                raise ValueError("swatch coordinates must lie inside 0..1")
            with Image.open(image) as im:
                if im.width*im.height > 24_000_000:
                    raise ValueError("image exceeds 24MP")
                x, y = round(u*(im.width-1)), round(t*(im.height-1))
                area = im.crop((max(x-2, 0), max(y-2, 0), min(x+3, im.width), min(y+3, im.height)))
                palette[k] = np.median(np.asarray(area.convert("RGB")), axis=(0, 1))
        else:
            palette[k] = color(v, {})
    return palette


def body_values(source):
    if not isinstance(source, dict):
        raise ValueError("body must be an object")
    body = {}
    for k, ref in BASE.items():
        data = source.get(k, ref)
        if isinstance(ref, list):
            body[k] = vector(data, len(ref))
            if min(body[k]) <= .01:
                raise ValueError(f"body.{k} values must be positive")
        elif isinstance(ref, bool):
            body[k] = flag(data)
        else:
            body[k] = number(data, 0, 1)
    cy, rx, ry, rz = body["head"]
    neck, hips, sw, waist, depth = body["torso"]
    sx, sy, ex, ey, wx, wy, cuff = body["arm"]
    lx, knee, ankle, lr = body["leg"]
    eye_y, eye_x, ew, eh = body["eyes"]
    if not (cy+ry*.28 < neck < hips-40 < knee-50 < ankle-60 and ankle < 993):
        raise ValueError("neckY, hipY, kneeY and ankleY must progress below the head to the floor")
    if not (sy+6 < ey < wy-6) or max(cuff, lr) > 235:
        raise ValueError("arm shoulder, elbow and wrist must progress downward with suitable radii")
    if body["face"] and not (-.55*ry <= eye_y-cy <= .63*ry and eye_x < .88*rx):
        raise ValueError("eye centers must be inside the head")
    return body


def mirrored(bone):
    if bone.startswith("left"):
        return "right"+bone[4:]
    if bone.startswith("right"):
        return "left"+bone[5:]
    return bone


def detail(scene, spec):
    if not isinstance(spec, list) or len(spec) not in (4, 5):
        raise ValueError("part is [shape,bone,color,geometry,optional options]")
    kind, bone, paint, data = spec[:4]
    opt = spec[4] if len(spec) == 5 else {}
    if not isinstance(opt, dict):
        raise ValueError("part options must be an object")
    if not isinstance(bone, str) or bone not in scene.joints:
        raise ValueError("unknown bone, use e.g. head, chest, hips, leftHand")
    col = color(paint, scene.colors)
    name = opt.get("name", kind)
    if not isinstance(name, str) or not 1 <= len(name) <= 80 or any(ord(c) < 32 for c in name):
        raise ValueError("part name must be short printable text")
    power = number(opt.get("power", 1), .2, 2)
    if kind == "oval":
        dims = vector(data, 6)
        if min(dims[3:]) <= 0:
            raise ValueError("oval radii must be positive")
        p = oval(dims, power)
    elif kind in ("pipe", "loft"):
        if not isinstance(data, list) or not 2 <= len(data) <= 64:
            raise ValueError("expected 2..64 shape sections")
        rows = np.array([vector(row, 4 if kind == "pipe" else 5) for row in data])
        rows[:, 3:] = np.maximum(rows[:, 3:], .025)
        if kind == "pipe":
            p = tube(rows, number(opt.get("ratio", 1), .04, 5))
        else:
            if np.min(np.diff(rows[:, 0])) <= .00001:
                raise ValueError("loft rows need strictly increasing Y")
            p = loft(rows, power)
    else:
        raise ValueError("part type must be loft, oval or pipe")
    style = dict(rotate=vector(opt.get("rotate", [0, 0, 0]), 3),
                 outline=number(opt.get("outline", .8 if kind == "pipe" else 1.35), 0, 4),
                 shade=flag(opt.get("shade", True)))
    scene.add(name, p, bone, col, **style)
    if flag(opt.get("mirror", False)):
        scene.add(name+" twin", p, mirrored(bone), col, mirror=True, **style)


def build(recipe: dict, image: Path, out: Path):
    """Build a rigged GLB from one recipe. Output paths are chosen by the caller."""
    from .body import character
    from .motion import motion
    if not isinstance(recipe, dict):
        raise ValueError("expected recipe object")
    parts = recipe.get("parts")
    if not isinstance(parts, list) or not 1 <= len(parts) <= 360:
        raise ValueError("provide 1..360 original parts")
    if not recipe.get("body"):
        raise ValueError("provide a body object with measured proportions")
    scene = Scene(parse_palette(recipe.get("palette", {}), image))
    body = body_values(recipe["body"])
    character(scene, body)
    for i, part in enumerate(parts):
        try:
            detail(scene, part)
        except (TypeError, KeyError, IndexError, ValueError, OverflowError) as e:
            raise ValueError(f"parts[{i}] {e}") from e
    write(scene, out, motion(scene))
