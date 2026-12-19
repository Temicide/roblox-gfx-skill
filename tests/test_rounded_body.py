"""Run with blender -b --factory-startup --python-exit-code 1 -P tests/test_rounded_body.py."""
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/roblox-gfx/scripts"))
from build_scene import rounded_body


def check_box(width, radius, cell):
    bpy.ops.mesh.primitive_cube_add(size=1)
    obj = bpy.context.object
    for v in obj.data.vertices:
        v.co.x *= width
        v.co.z *= 2
    obj.data.update()
    mat = bpy.data.materials.new("Test atlas")
    mat.use_nodes = True
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.new("Atlas", width=512, height=256)
    obj.data.materials.append(mat)

    rounded_body(obj, cell=cell)
    mesh = obj.data
    loops = [[] for _ in mesh.vertices]
    for loop in mesh.loops:
        loops[loop.vertex_index].append(loop.index)
    # Measure where each flat face ends, independently of the reported radius.
    half = (width / 2, 0.5, 1)
    for axis, extent in enumerate(half):
        for sign in (-1, 1):
            face = [v for v in mesh.vertices if abs(v.co[axis] - sign * extent) < 1e-5]
            assert face
            for other in range(3):
                if other != axis:
                    inset = half[other] - max(abs(v.co[other]) for v in face)
                    assert abs(inset - radius) < 1e-5, (width, cell, axis, other, inset)
            for v in face:
                assert all(sign * mesh.corner_normals[i].vector[axis] > 0.9999
                           for i in loops[v.index])

    assert all(p.use_smooth for p in mesh.polygons)
    for loop in mesh.uv_layers.active.data:
        for u, size in zip(loop.uv, tex.image.size):
            assert 1.5 / size <= u <= 1 - 1.5 / size


for cell in (0.125, 0.08):
    check_box(2, 0.18, cell)
    check_box(1, 0.15, cell)
print("Rounded torso and limb checks passed")
