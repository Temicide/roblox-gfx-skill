# Roblox GFX for Blender

Turn a Roblox username and a pose reference into a transparent character render.
This [agent skill](https://skills.sh) exports the avatar from Roblox Studio, binds it to
an R6 rig in Blender, and prepares a preview you can adjust before the final render.

## Six looks on one pose

![The same R6 avatar in matte, cartoony, shiny, semi-realistic, realistic and toon styles](docs/looks.png)

Each preset sets the materials, lighting, shadows and finishing effects. The first five
use Cycles. Toon uses Eevee. The gallery adds a blue-gray background so you can compare
the edges and shadows. The PNGs you get from Blender have transparent backgrounds.

## Install and set up

```bash
npx skills add Temicide/roblox-gfx-skill
```

Choose your agent when prompted. For a global Claude Code install, run
`npx skills add Temicide/roblox-gfx-skill -g -a claude-code`.

You’ll need these tools for the full workflow.

- **Blender 5.x**. The examples were rendered with Blender 5.3.1. Install the Blender MCP add-on for live review in an open scene.
- **Roblox Studio** with its MCP server for avatar creation and OBJ export.
- **[Aeresei R6 IK + FK Blender Rig v2.5](https://devforum.roblox.com/t/r6-ik-fk-blender-rig-v25/3586405)**. Download the free rig separately.
- **Python 3** for the export watcher. A GPU speeds up rendering.

Copy [LOCAL.example.md](skills/roblox-gfx/LOCAL.example.md) to `LOCAL.md` in the installed
skill folder. Fill in the Blender executable, rig file and output directory. You can
also set `GFX_RIG` and `GFX_OUTPUT` to override the rig and output paths.

## Make a render

Attach your pose reference and ask your agent something like this.

> Make a transparent GFX of my Roblox avatar using this pose. My username is ExamplePlayer.
> Use the matte look with red rim lighting and show me a preview first.

1. **Save the Studio export.** When Export Selection opens, save the OBJ. Keep its MTL and texture files together.
2. **Review the pose.** Blender binds the six R6 body parts, attaches accessories and fits the camera. Check the face, hand positions and silhouette in the preview.
3. **Adjust the lighting.** Pick a look from the gallery or override its lights with `studio-warm`, `poster-red-rim`, `poster-blue-rim`, `strip-gloss`, `hdri-soft`, `hdri-outdoor` or `toon-key`.
4. **Approve the final.** The skill renders `final.png` at 3000 pixels on the long side and checks for transparent corners, cropped geometry and unbound accessories.

## Reproduce the gallery pose in Blender

The pointing arm looks short when it aims straight at the lens. The
[gallery adjustments](docs/point-cheats.json) turn it partway toward the picture plane
and enlarge it by 10%. The second camera shows how the same pose looks from 75° away.

![The pointing pose from the render camera and a camera rotated 75 degrees](docs/witness.png)

From the repository root, start with an existing R6 Studio export in
`$GFX_OUTPUT/Roblox/export/` containing `gfx_Roblox.obj`, its MTL and the referenced textures.
Use a fresh output folder for this example because `build` writes `scene.blend`.
Set the paths below to match your machine and make sure `blender` is on your PATH.

```bash
export GFX_RIG="$HOME/rigs/Aeresei_R6_IKFK_v2.5.blend"
export GFX_OUTPUT="$HOME/roblox-gfx"

blender -b --factory-startup --disable-autoexec --python-exit-code 1 \
  --python skills/roblox-gfx/scripts/gfx_cli.py -- \
  build Roblox pose point look matte cheat docs/point-cheats.json preview witness save
```

Open `$GFX_OUTPUT/Roblox/` for the saved scene, transparent preview, background
composite and two-camera comparison. Replace `matte` with `cartoony`, `shiny`,
`semi-realistic`, `realistic` or `toon` to try another gallery look.

## Fix inset rectangles on older R6 renders

![Plain torso and arms under identical red rim lighting, with the old inset outline on the left and smooth edges on the right](docs/rounding.png)

The old mesh grid limited how far Blender could round each edge. Under rim lighting,
that left a second rectangle inside each face. The builder now reserves 0.18 studs
on the torso and 0.15 on the limbs before cutting the grid. It maps the original
clothing back onto the rounded surfaces.

**Existing scenes keep their old geometry.** Copy the original export folder into a
new output directory under the same username, rebuild there and reapply your pose
and lights. Keep the original scene for any manual edits. If a line remains, try a
plain material on a copy to see whether the border is painted into the shirt.

## More details

- [Skill guide](skills/roblox-gfx/SKILL.md) covers pose JSON, camera adjustments, shot audits and live review.
- [Research notes](docs/research.md) explain the lighting and posing techniques.

The skill supports one avatar per render with rigid R6 limbs. Group shots and
background scenes are outside the current workflow.

## License

[MIT](LICENSE). Aeresei distributes the rig separately under its own terms.
This project is independent of Roblox Corporation. Only render avatars you have permission to use.
