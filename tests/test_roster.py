"""Blender integration test. Set GFX_RIG and GFX_OUTPUT, then pass two exported usernames after --."""

import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import shutil

import bpy

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "skills/roblox-gfx/scripts")
)
import gfx_common
import looks
import render
import roster


def check_glow():
    sc = bpy.context.scene
    before = json.loads(sc["gfx_post"])
    before.pop("bloom", None)
    for level, expected in (
        ("off", 0),
        ("medium", 0.23),
        ("strong", 0.33),
        (0.07, 0.07),
        ("subtle", 0.13),
    ):
        assert looks.glow(level) == expected
        post = json.loads(sc["gfx_post"])
        assert post.pop("bloom", {}).get("strength", 0) == expected and post == before
        nodes = [n for n in sc.compositing_node_group.nodes if n.type == "GLARE"]
        assert len(nodes) == int(bool(expected))
        if nodes:
            assert abs(nodes[0].inputs["Strength"].default_value - expected) < 1e-5
    for invalid in (-1, 2, "invalid"):
        try:
            looks.glow(invalid)
        except ValueError:
            continue
        raise AssertionError(invalid)


def run():
    users = sys.argv[sys.argv.index("--") + 1 :]
    assert len(users) == 2
    source = Path(gfx_common.gfx_root())
    with TemporaryDirectory() as tmp:
        os.environ["GFX_OUTPUT"] = tmp
        for user in users:
            shutil.copytree(source / user / "export", Path(tmp) / user / "export")
        spec = {
            "name": "Example",
            "faceless": True,
            "glow": "subtle",
            "players": [
                {
                    "username": users[0],
                    "pose": "confident",
                    "faceless": {"reverse": True, "skin": [0.3, 0.4, 0.5]},
                },
                {"username": users[1], "faceless": False},
            ],
        }
        path = Path(tmp) / "team.json"
        path.write_text(json.dumps(spec))
        scene = roster.build(path)["scene"]
        try:
            roster.build(path)
        except FileExistsError:
            pass
        else:
            raise AssertionError("Existing roster would be overwritten")
        bpy.ops.wm.open_mainfile(filepath=scene)
        sc = bpy.context.scene
        assert not bpy.data.libraries
        heads = [o for o in sc.objects if o.get("gfx_part") == "Head"]
        assert len(heads) == 2
        (blank,) = [
            o for o in heads if o.active_material.name.startswith("GFX_Faceless")
        ]
        assert not any(
            n.type == "TEX_IMAGE" for n in blank.active_material.node_tree.nodes
        )
        assert abs(blank.active_material.diffuse_color[0] - 0.3) < 1e-5
        assert len([o for o in sc.objects if "gfx_part" in o]) == 12
        assert not render.unbound_accessories()
        for obj in sc.objects:
            if obj.type == "MESH":
                for slot in obj.material_slots:
                    for node in slot.material.node_tree.nodes:
                        if node.type == "TEX_IMAGE":
                            assert node.image.packed_file
        check_glow()
        roster.check()
        blank.scale.x *= 1.1
        try:
            roster.check()
        except ValueError:
            pass
        else:
            raise AssertionError("Scale change was missed")
        print("Roster checks passed")


run()
