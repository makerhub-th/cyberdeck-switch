"""Print-pose STLs from out/asm -> print/stl/<plate>.stl + print/parts.json.
  python print_parts.py
Plates (Qidi Q2 270 x 270): holder (with both legs printed in place) · tray · test_rail (bar + 3 groove blocks)."""
import json, os
import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "out", "asm"); O = os.path.join(HERE, "print", "stl"); os.makedirs(O, exist_ok=True)
G = json.load(open(os.path.join(HERE, "out", "geom.json")))


def load(n):
    m = trimesh.load(os.path.join(A, n + ".stl"))
    m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices()
    bodies = [b for b in m.split(only_watertight=False) if abs(b.volume) > 0.5]
    m = trimesh.util.concatenate(bodies) if len(bodies) > 1 else bodies[0]
    m.merge_vertices(); m.fix_normals()
    return m


def drop(m, dz):
    m = m.copy(); m.apply_translation([0, 0, -dz]); return m


PLATES = {
    "holder": ([("holder", G["Z_H"]), ("leg_L", G["Z_H"]), ("leg_R", G["Z_H"])], "underside down; legs print in place (0.4 gaps, cone hinge)"),
    "tray": ([("tray", 0.0)], "floor down"),
    "test_rail": ([("test_bar", G["Z_BAR"] - 4.0), ("test_c02", G["Z_H"]), ("test_c03", G["Z_H"]), ("test_c04", G["Z_H"])],
                  "bar floor down, groove blocks underside down; slide the bar through each block"),
}
info = {}
for plate, (items, how) in PLATES.items():
    ms = []
    x = 0.0
    for n, dz in items:
        m = drop(load(n), dz)
        if plate == "test_rail":                       # lay out side by side
            m.apply_translation([x - m.bounds[0][0], -m.bounds[0][1], 0]); x = m.bounds[1][0] + 6.0
        ms.append(m)
        info[n] = dict(plate=plate, size=[round(float(v), 1) for v in m.extents], watertight=bool(m.is_watertight),
                       vol_cm3=round(abs(m.volume) / 1000, 2), z_min=round(float(m.bounds[0][2]), 3))
    pm = trimesh.util.concatenate(ms)
    pm.apply_translation([-pm.bounds[0][0], -pm.bounds[0][1], -pm.bounds[0][2]])
    pm.export(os.path.join(O, plate + ".stl"))
    sz = pm.extents
    print(f"{plate:10s} {sz[0]:.1f} x {sz[1]:.1f} x {sz[2]:.1f}", "FITS" if max(sz[:2]) < 266 else "TOO BIG", how)
json.dump(dict(parts=info, plates={p: [n for n, _ in v[0]] for p, v in PLATES.items()},
               how={p: v[1] for p, v in PLATES.items()}), open(os.path.join(HERE, "print", "parts.json"), "w"), indent=1)
print(json.dumps(info, indent=0))
