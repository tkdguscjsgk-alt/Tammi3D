"""Write a self-contained, single-skin glTF with no external resources."""
import json
import struct
from pathlib import Path

import numpy as np

SCALE = .00148


def to_world(xyz):
    return (np.asarray(xyz)*[1, -1, 1] + [0, 1000, 0]) * SCALE


def write(scene, path, clip):
    data = bytearray()
    nodes, roots, meshes, views, accessors = [], [], [], [], []
    doc = {
        "asset": {"version": "2.0", "generator": "Tammi 3D"},
        "extensionsUsed": ["KHR_materials_unlit"],
        "scene": 0, "scenes": [{"nodes": roots}],
        "nodes": nodes, "meshes": meshes, "accessors": accessors, "bufferViews": views,
        "materials": [
            {"name": "Illustrated surface" if i == 0 else "Ink silhouette",
             "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": .92},
             "doubleSided": i == 0, "extensions": {"KHR_materials_unlit": {}}}
            for i in range(2)
        ]
    }

    def attribute(raw, kind="VEC3", dtype="<f4", target=34962, bounds=False, normalized=False):
        a = np.ascontiguousarray(raw, dtype=dtype)
        if not np.isfinite(a).all():
            raise ValueError("non-finite geometry")
        view = dict(buffer=0, byteOffset=len(data), byteLength=a.nbytes)
        if target:
            view["target"] = target
        views.append(view)
        data.extend(a.tobytes())
        data.extend(b"\0" * (-len(data) % 4))
        meta = dict(bufferView=len(views)-1, type=kind, count=len(a),
                    componentType={"<f4": 5126, "u1": 5121, "<u2": 5123, "<u4": 5125}[dtype])
        if normalized:
            meta["normalized"] = True
        if bounds:
            meta["min"] = a.reshape(len(a), -1).min(0).tolist()
            meta["max"] = a.reshape(len(a), -1).max(0).tolist()
        accessors.append(meta)
        return len(accessors)-1

    index = {key: i for i, key in enumerate(scene.joints)}
    joints = {k: to_world(v) for k, (_, v) in scene.joints.items()}
    for key, (parent, _) in scene.joints.items():
        node = dict(name=key, translation=(joints[key] - joints.get(parent, 0)).tolist())
        if parent:
            nodes[index[parent]].setdefault("children", []).append(index[key])
        else:
            roots.append(index[key])
        nodes.append(node)
    bind = np.tile(np.eye(4), (len(joints), 1, 1))
    bind[:, 3, :3] = -np.array(list(joints.values()))
    doc["skins"] = [dict(name="Tammi 3D rig", inverseBindMatrices=attribute(bind, "MAT4", target=None),
                          joints=list(index.values()), skeleton=index["root"])]
    targets = {}
    for i, (tag, points, faces, normals, colors, weights, morphs, ink) in enumerate(scene.meshes):
        n = len(points)
        ids = np.zeros((n, 4), np.uint8)
        factors = np.zeros((n, 4), float)
        for j, (key, arr) in enumerate(weights.items()):
            if j > 3:
                raise ValueError("at most four joint influences per vertex")
            ids[:, j] = index[key]
            factors[:, j] = arr
        if np.any(factors < 0) or not np.allclose(factors.sum(1), 1):
            raise ValueError("invalid joint weights")
        ids[factors == 0] = 0
        c = np.clip(colors / 255., 0, 1)
        rgb = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055)**2.4)
        rgba = np.column_stack([np.rint(rgb*65535), np.full(n, 65535)])
        normal = normals * [1, -1, 1]
        normal[np.linalg.norm(normal, axis=1) < .98] = [0., 0., 1.]
        attrs = dict(POSITION=attribute(to_world(points), bounds=True), NORMAL=attribute(normal),
                     COLOR_0=attribute(rgba, "VEC4", "<u2", normalized=True),
                     JOINTS_0=attribute(ids, "VEC4", "u1"),
                     WEIGHTS_0=attribute(factors, "VEC4"))
        idx = attribute(faces.ravel(), "SCALAR", "<u2" if n < 65535 else "<u4", 34963)
        primitive = dict(attributes=attrs, indices=idx, material=int(ink))
        name = f"{tag} {i+1:03}"
        record = dict(name=name, primitives=[primitive])
        if morphs:
            primitive["targets"] = [
                dict(POSITION=attribute(delta*[SCALE, -SCALE, SCALE], bounds=True))
                for delta in morphs.values()
            ]
            record["weights"] = [0.]*len(morphs)
            record["extras"] = {"targetNames": list(morphs)}
            targets[len(nodes)] = list(morphs)
        roots.append(len(nodes))
        nodes.append(dict(name=name, mesh=len(meshes), skin=0))
        meshes.append(record)

    if clip:
        time, rotations, expressions = clip
        key = attribute(time, "SCALAR", target=None, bounds=True)
        animation = dict(name="Hello", channels=[], samplers=[])

        def channel(node_id, kind, samples, form):
            sampler = dict(input=key, output=attribute(samples, form, target=None), interpolation="LINEAR")
            destination = dict(node=node_id, path=kind)
            animation["channels"].append(dict(sampler=len(animation["samplers"]), target=destination))
            animation["samplers"].append(sampler)

        for joint, q in rotations.items():
            channel(index[joint], "rotation", q, "VEC4")
        for node_id, labels in targets.items():
            values = np.column_stack([expressions.get(k, np.zeros_like(time)) for k in labels])
            channel(node_id, "weights", values.ravel(), "SCALAR")
        doc["animations"] = [animation]

    doc["buffers"] = [{"byteLength": len(data)}]
    header = json.dumps(doc, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
    header += b" " * (-len(header) % 4)
    total = len(header) + len(data) + 28
    with Path(path).open("wb") as f:
        f.write(struct.pack("<4sIII4s", b"glTF", 2, total, len(header), b"JSON"))
        f.write(header)
        f.write(struct.pack("<I4s", len(data), b"BIN\0"))
        f.write(data)
